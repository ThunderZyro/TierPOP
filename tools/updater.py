from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import QObject, QThread, Signal
from PySide6.QtWidgets import QApplication, QMessageBox

GITHUB_REPOSITORY = "ThunderZyro/TierPOP"
LATEST_RELEASE_API = "https://api.github.com/repos/ThunderZyro/TierPOP/releases/latest"
CHECK_INTERVAL_DAYS = 10
CHECK_INTERVAL_SECONDS = CHECK_INTERVAL_DAYS * 24 * 60 * 60
NETWORK_TIMEOUT_SECONDS = 8
MAX_RELEASE_ASSET_BYTES = 512 * 1024 * 1024
ALLOWED_HTTPS_HOSTS = frozenset({
    "api.github.com",
    "github.com",
    "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
    "github-releases.githubusercontent.com",
})
_USER_AGENT = "TierPOP-Updater/0.5.1"
_DETACHED_WORKERS: list["UpdateCheckWorker"] = []


class UpdateError(RuntimeError):
    """A release response or downloaded update could not be trusted or installed."""


def parse_release_version(tag_name: str) -> tuple[int, int, int]:
    """Read 0.5.1 from release tags such as v0.5.1-desktop.1."""
    match = re.match(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$", str(tag_name).strip())
    if not match:
        raise UpdateError(f"Unsupported release version tag: {tag_name!r}")
    return tuple(int(part) for part in match.groups())


def version_is_newer(candidate: str, current: str) -> bool:
    return parse_release_version(candidate) > parse_release_version(current)


def platform_asset_name(system: str | None = None, machine: str | None = None) -> str:
    """Choose only one of the four assets published by the TierPOP release workflow."""
    system = system or sys.platform
    machine = (machine or platform.machine()).casefold()
    if system == "win32":
        return "TierPOP-Windows-x64.exe"
    if system == "darwin":
        return "TierPOP-macOS-AppleSilicon.zip" if machine in {"arm64", "aarch64"} else "TierPOP-macOS-Intel.zip"
    if system.startswith("linux"):
        return "TierPOP-Linux-x86_64.tar.gz"
    raise UpdateError(f"Automatic updates are not supported on {system!r}.")


def validate_github_https_url(url: str) -> str:
    parsed = urlparse(str(url))
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HTTPS_HOSTS:
        raise UpdateError("The update server returned an untrusted download address.")
    if parsed.username or parsed.password:
        raise UpdateError("Credentials are not allowed in update URLs.")
    return str(url)


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject redirects away from GitHub's release API and asset hosts."""

    def redirect_request(self, request, fp, code, message, headers, newurl):
        validate_github_https_url(newurl)
        return super().redirect_request(request, fp, code, message, headers, newurl)


def _open_github_url(url: str):
    validate_github_https_url(url)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": _USER_AGENT,
            "Accept": "application/vnd.github+json, application/octet-stream",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    opener = urllib.request.build_opener(_SafeRedirectHandler())
    return opener.open(request, timeout=NETWORK_TIMEOUT_SECONDS)


def fetch_latest_release() -> dict:
    try:
        with _open_github_url(LATEST_RELEASE_API) as response:
            raw = response.read(2 * 1024 * 1024 + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise UpdateError(f"Could not contact GitHub Releases: {exc}") from exc
    if len(raw) > 2 * 1024 * 1024:
        raise UpdateError("The GitHub release response was unexpectedly large.")
    try:
        release = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise UpdateError("GitHub returned an invalid release response.") from exc
    official_prefix = "https://github.com/ThunderZyro/TierPOP/releases/"
    if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
        raise UpdateError("GitHub did not return a published stable release.")
    if not str(release.get("html_url") or "").startswith(official_prefix):
        raise UpdateError("The update response did not belong to the official TierPOP repository.")
    return release


def find_platform_asset(release: dict, asset_name: str) -> dict:
    for asset in release.get("assets", []):
        if isinstance(asset, dict) and asset.get("name") == asset_name:
            digest = str(asset.get("digest") or "")
            if not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
                raise UpdateError("GitHub did not provide a SHA-256 digest for this update.")
            url = validate_github_https_url(asset.get("browser_download_url", ""))
            size = int(asset.get("size") or 0)
            if size <= 0 or size > MAX_RELEASE_ASSET_BYTES:
                raise UpdateError("The update package size is outside the allowed limit.")
            return {
                "name": asset_name,
                "url": url,
                "sha256": digest.split(":", 1)[1].lower(),
                "size": size,
            }
    raise UpdateError(f"No {asset_name} package is attached to the latest TierPOP release.")


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_sha256(path: str | Path, expected: str) -> bool:
    expected = str(expected).lower().removeprefix("sha256:")
    return bool(re.fullmatch(r"[0-9a-f]{64}", expected)) and sha256_file(path) == expected


def download_release_asset(asset: dict, destination_dir: str | Path, progress=None) -> Path:
    destination = Path(destination_dir)
    destination.mkdir(parents=True, exist_ok=True)
    final_path = destination / asset["name"]
    partial_path = destination / (asset["name"] + ".part")
    total_expected = int(asset["size"])
    digest = hashlib.sha256()
    downloaded = 0
    try:
        with _open_github_url(asset["url"]) as response, partial_path.open("wb") as output:
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > MAX_RELEASE_ASSET_BYTES:
                raise UpdateError("The update download exceeds the size limit.")
            while True:
                if QThread.currentThread().isInterruptionRequested():
                    raise UpdateError("The update download was cancelled.")
                block = response.read(256 * 1024)
                if not block:
                    break
                downloaded += len(block)
                if downloaded > MAX_RELEASE_ASSET_BYTES or downloaded > total_expected:
                    raise UpdateError("The update download was larger than GitHub advertised.")
                output.write(block)
                digest.update(block)
                if progress:
                    progress(downloaded, total_expected)
        if downloaded != total_expected:
            raise UpdateError("The update download was incomplete.")
        if digest.hexdigest() != asset["sha256"]:
            raise UpdateError("The downloaded update failed its SHA-256 check.")
        os.replace(partial_path, final_path)
        return final_path
    except Exception as exc:
        try:
            partial_path.unlink(missing_ok=True)
        except OSError:
            pass
        if isinstance(exc, UpdateError):
            raise
        raise UpdateError(f"Could not download the update: {exc}") from exc


class UpdateCheckWorker(QThread):
    progress_text = Signal(str)
    result_ready = Signal(object)

    def __init__(self, current_version: str, download_dir: Path, parent=None):
        super().__init__(parent)
        self.current_version = current_version
        self.download_dir = download_dir

    def run(self):
        try:
            self.progress_text.emit("Checking the latest TierPOP release…")
            release = fetch_latest_release()
            tag_name = str(release.get("tag_name") or "")
            version = ".".join(str(part) for part in parse_release_version(tag_name))
            if not version_is_newer(version, self.current_version):
                self.result_ready.emit({"status": "current", "version": version})
                return
            asset_name = platform_asset_name()
            asset = find_platform_asset(release, asset_name)
            self.progress_text.emit(f"TierPOP {version} is available. Downloading {asset_name}…")
            path = download_release_asset(
                asset,
                self.download_dir,
                progress=lambda done, total: self.progress_text.emit(
                    f"Downloading update… {done * 100 // max(1, total)}%"
                ),
            )
            self.result_ready.emit({
                "status": "downloaded",
                "version": version,
                "path": str(path),
                "digest": asset["sha256"],
                "asset": asset_name,
            })
        except Exception as exc:
            self.result_ready.emit({"status": "error", "error": str(exc)})


def _clear_pending(settings) -> None:
    for key in ("updates/pending_path", "updates/pending_digest", "updates/pending_version", "updates/pending_asset"):
        settings.remove(key)


class UpdateManager(QObject):
    """Ten-day scheduled updater with verified downloads and restart-after-exit installation."""

    def __init__(self, window, settings, current_version: str, app_data_dir: str | Path):
        super().__init__(window)
        self.window = window
        self.settings = settings
        self.current_version = current_version
        self.download_dir = Path(app_data_dir) / "updates"
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.worker: UpdateCheckWorker | None = None
        self._automatic_check = False

    def check_if_due(self):
        pending = self._load_pending()
        if pending:
            self._offer_restart(pending)
            return
        try:
            last_check = float(self.settings.value("updates/last_check_epoch", 0) or 0)
        except (TypeError, ValueError):
            last_check = 0
        if time.time() - last_check >= CHECK_INTERVAL_SECONDS:
            self.check_now(automatic=True)

    def check_now(self, automatic: bool = False):
        if self.worker and self.worker.isRunning():
            if not automatic:
                QMessageBox.information(self.window, "TierPOP updater", "An update check is already running.")
            return
        self._automatic_check = automatic
        self.settings.setValue("updates/last_check_epoch", int(time.time()))
        self._show_status("Checking for TierPOP updates…")
        self.worker = UpdateCheckWorker(self.current_version, self.download_dir, self)
        self.worker.progress_text.connect(self._show_status)
        self.worker.result_ready.connect(self._handle_result)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def _show_status(self, message: str):
        try:
            self.window.statusBar().showMessage(message, 8000)
        except RuntimeError:
            pass

    def _worker_finished(self):
        worker = self.sender()
        if worker is self.worker:
            self.worker = None
        if worker:
            worker.deleteLater()

    def _handle_result(self, result: dict):
        status = result.get("status")
        if status == "current":
            self._show_status(f"TierPOP is up to date ({self.current_version}).")
            if not self._automatic_check:
                QMessageBox.information(self.window, "No updates available", f"You're already using the latest version of TierPOP ({self.current_version}).")
            return
        if status == "downloaded":
            self.settings.setValue("updates/pending_path", result["path"])
            self.settings.setValue("updates/pending_digest", result["digest"])
            self.settings.setValue("updates/pending_version", result["version"])
            self.settings.setValue("updates/pending_asset", result["asset"])
            self._offer_restart(result)
            return
        self._show_status("TierPOP update check failed.")
        if not self._automatic_check:
            QMessageBox.warning(self.window, "Update check failed", result.get("error", "An unknown update error occurred."))

    def _load_pending(self) -> dict | None:
        path = Path(str(self.settings.value("updates/pending_path", "")))
        digest = str(self.settings.value("updates/pending_digest", ""))
        version = str(self.settings.value("updates/pending_version", ""))
        asset = str(self.settings.value("updates/pending_asset", ""))
        if not path.is_file() or not digest or not version or not asset:
            _clear_pending(self.settings)
            return None
        try:
            if not verify_sha256(path, digest):
                _clear_pending(self.settings)
                return None
        except OSError:
            _clear_pending(self.settings)
            return None
        return {"path": str(path), "digest": digest, "version": version, "asset": asset}

    def _offer_restart(self, pending: dict):
        version = str(pending.get("version") or "new")
        answer = QMessageBox.question(
            self.window,
            "TierPOP update downloaded",
            f"TierPOP {version} has been downloaded and verified.\n\nRestart TierPOP now to finish installing the update?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.install_and_restart(pending)
        else:
            self._show_status(f"TierPOP {version} is ready. Restart the app to install it.")

    def install_and_restart(self, pending: dict) -> bool:
        if not getattr(sys, "frozen", False):
            QMessageBox.information(self.window, "Updater preview", "Automatic installation is available in the packaged desktop app.")
            return False
        archive = Path(pending["path"])
        if not archive.is_file() or not verify_sha256(archive, pending["digest"]):
            _clear_pending(self.settings)
            QMessageBox.warning(self.window, "Update verification failed", "The downloaded update is missing or has changed. Check for updates again.")
            return False
        try:
            if sys.platform == "win32":
                self._install_windows(archive)
            elif sys.platform == "darwin":
                self._install_macos(archive)
            elif sys.platform.startswith("linux"):
                self._install_linux(archive)
            else:
                raise UpdateError(f"Automatic installation is not supported on {sys.platform!r}.")
        except Exception as exc:
            QMessageBox.warning(self.window, "Could not install update", str(exc))
            return False
        _clear_pending(self.settings)
        QMessageBox.information(self.window, "Restarting TierPOP", "TierPOP will now close. The updater will install the verified download and reopen the app.")
        QApplication.quit()
        return True

    def _install_windows(self, archive: Path):
        target = Path(sys.executable).resolve()
        if not target.is_file() or not os.access(target.parent, os.W_OK):
            raise UpdateError("TierPOP's installation folder is not writable. Move TierPOP to a folder you can edit, then try again.")
        staged = self.download_dir / "TierPOP-update.exe"
        shutil.copy2(archive, staged)
        script = self.download_dir / "install-update.ps1"
        quote = lambda value: "'" + str(value).replace("'", "''") + "'"
        script.write_text(
            "$ErrorActionPreference = 'Stop'\n"
            f"$targetPid = {os.getpid()}\n"
            f"$target = {quote(target)}\n"
            f"$staged = {quote(staged)}\n"
            "while (Get-Process -Id $targetPid -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 500 }\n"
            "try {\n"
            "  $replacement = $target + '.new'\n"
            "  Copy-Item -LiteralPath $staged -Destination $replacement -Force\n"
            "  Move-Item -LiteralPath $replacement -Destination $target -Force\n"
            "  Start-Process -FilePath $target\n"
            "} catch {\n"
            "  Add-Type -AssemblyName PresentationFramework\n"
            "  [System.Windows.MessageBox]::Show(('TierPOP update failed: ' + $_.Exception.Message), 'TierPOP updater') | Out-Null\n"
            "}\n"
            "Remove-Item -LiteralPath $staged -Force -ErrorAction SilentlyContinue\n"
            "Remove-Item -LiteralPath $MyInvocation.MyCommand.Path -Force -ErrorAction SilentlyContinue\n",
            encoding="utf-8",
        )
        powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if not powershell:
            raise UpdateError("Windows PowerShell was not found.")
        flags = getattr(subprocess, "DETACHED_PROCESS", 0x00000008) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200) | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        subprocess.Popen(
            [powershell, "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", str(script)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=flags, close_fds=True,
        )

    def _install_linux(self, archive: Path):
        target = Path(sys.executable).resolve()
        if not target.is_file() or not os.access(target.parent, os.W_OK):
            raise UpdateError("TierPOP's folder is not writable. Move the executable into a folder you can edit, then try again.")
        staged_dir = self.download_dir / "linux-stage"
        staged_dir.mkdir(parents=True, exist_ok=True)
        staged = staged_dir / "TierPOP"
        with tarfile.open(archive, "r:gz") as bundle:
            members = bundle.getmembers()
            match = [member for member in members if member.name == "TierPOP" and member.isfile()]
            if len(match) != 1 or len(members) != 1:
                raise UpdateError("The Linux update archive has an unexpected file layout.")
            stream = bundle.extractfile(match[0])
            if stream is None:
                raise UpdateError("The Linux executable could not be read from the update archive.")
            with stream, staged.open("wb") as output:
                shutil.copyfileobj(stream, output)
        staged.chmod(0o755)
        script = self.download_dir / "install-update.sh"
        script.write_text(
            "#!/bin/sh\nset -eu\n"
            f"target_pid={os.getpid()}\n"
            f"target={shlex.quote(str(target))}\n"
            f"staged={shlex.quote(str(staged))}\n"
            "while kill -0 \"$target_pid\" 2>/dev/null; do sleep 1; done\n"
            "replacement=\"$target.tierpop-new\"\n"
            "cp -- \"$staged\" \"$replacement\"\nchmod +x \"$replacement\"\nmv -f -- \"$replacement\" \"$target\"\n"
            "\"$target\" >/dev/null 2>&1 &\n"
            f"rm -f -- {shlex.quote(str(archive))} \"$staged\" \"$0\"\n",
            encoding="utf-8",
        )
        script.chmod(0o700)
        subprocess.Popen(
            ["/bin/sh", str(script)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True, close_fds=True,
        )

    def _install_macos(self, archive: Path):
        executable = Path(sys.executable).resolve()
        bundle = next((parent for parent in executable.parents if parent.name.endswith(".app")), None)
        if bundle is None or not bundle.is_dir():
            raise UpdateError("Could not locate TierPOP.app. Move the complete app bundle to Applications and try again.")
        if not os.access(bundle.parent, os.W_OK):
            raise UpdateError("The folder containing TierPOP.app is not writable. Move the app into Applications or another folder you can edit.")
        stage_root = self.download_dir / "macos-stage"
        stage_root.mkdir(parents=True, exist_ok=True)
        staged_bundle = stage_root / "TierPOP.app"
        if staged_bundle.exists():
            shutil.rmtree(staged_bundle)
        ditto = shutil.which("ditto")
        if not ditto:
            raise UpdateError("The macOS archive utility 'ditto' was not found.")
        subprocess.run([ditto, "-x", "-k", str(archive), str(stage_root)], check=True, capture_output=True, timeout=90)
        staged_executable = staged_bundle / "Contents" / "MacOS" / "TierPOP"
        if not staged_executable.is_file():
            raise UpdateError("The downloaded macOS package does not contain TierPOP.app.")
        script = self.download_dir / "install-update-macos.sh"
        script.write_text(
            "#!/bin/sh\nset -eu\n"
            f"target_pid={os.getpid()}\n"
            f"target={shlex.quote(str(bundle))}\n"
            f"staged={shlex.quote(str(staged_bundle))}\n"
            "backup=\"$target.tierpop-old\"\n"
            "while kill -0 \"$target_pid\" 2>/dev/null; do sleep 1; done\n"
            "rm -rf -- \"$backup\"\nmv -- \"$target\" \"$backup\"\n"
            "if ! mv -- \"$staged\" \"$target\"; then mv -- \"$backup\" \"$target\"; exit 1; fi\n"
            "open \"$target\"\nrm -rf -- \"$backup\"\n"
            f"rm -f -- {shlex.quote(str(archive))} \"$0\"\n",
            encoding="utf-8",
        )
        script.chmod(0o700)
        subprocess.Popen(
            ["/bin/sh", str(script)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True, close_fds=True,
        )

    def shutdown(self):
        worker = self.worker
        if worker and worker.isRunning():
            worker.requestInterruption()
            worker.wait(9500)
            if worker.isRunning():
                worker.setParent(None)
                _DETACHED_WORKERS.append(worker)
