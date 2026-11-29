from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

from PySide6.QtCore import QObject, QThread, Signal
from PySide6.QtWidgets import QApplication, QMessageBox

LATEST_RELEASE_API = "https://api.github.com/repos/ThunderZyro/TierPOP/releases/latest"
CONTENT_ASSET_NAME = "TierPOP-Content.zip"
CHECK_INTERVAL_DAYS = 10
CHECK_INTERVAL_SECONDS = CHECK_INTERVAL_DAYS * 86400
MAX_DOWNLOAD_BYTES = 64 * 1024 * 1024
MAX_RELEASE_ASSET_BYTES = MAX_DOWNLOAD_BYTES
GITHUB_REPOSITORY = "ThunderZyro/TierPOP"
MAX_CONTENT_FILES = 100
MAX_CONTENT_BYTES = 32 * 1024 * 1024
ALLOWED_SUFFIXES = {".py", ".json", ".ico", ".png", ".jpg", ".jpeg", ".webp", ".md", ".txt"}
ALLOWED_HOSTS = {
    "api.github.com", "github.com", "release-assets.githubusercontent.com",
    "objects.githubusercontent.com", "github-releases.githubusercontent.com",
}
REQUIRED_FILES = {
    "main.py", "tierpop_core.py", "tierpop_features.py",
    "tierpop_redesign.py", "updater.py",
}
_WORKERS: list["UpdateCheckWorker"] = []


class UpdateError(RuntimeError):
    pass


def _validate_url(url: str) -> str:
    parsed = urlparse(str(url))
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS or parsed.username or parsed.password:
        raise UpdateError("The update server returned an untrusted download address.")
    return str(url)


class _RedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        _validate_url(newurl)
        return super().redirect_request(request, fp, code, message, headers, newurl)


def _open_url(url: str):
    request = urllib.request.Request(
        _validate_url(url),
        headers={"User-Agent": "TierPOP-Updater/0.9.0", "Accept": "application/vnd.github+json, application/octet-stream", "X-GitHub-Api-Version": "2022-11-28"},
    )
    return urllib.request.build_opener(_RedirectHandler()).open(request, timeout=10)


def parse_version(tag: str) -> tuple[int, int, int]:
    match = re.match(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$", str(tag).strip())
    if not match:
        raise UpdateError(f"Unsupported release version: {tag!r}")
    return tuple(map(int, match.groups()))



ALLOWED_HTTPS_HOSTS = frozenset(ALLOWED_HOSTS)


def parse_release_version(tag_name: str) -> tuple[int, int, int]:
    """Compatibility name used by the existing TierPOP updater tests."""
    return parse_version(tag_name)


def version_is_newer(candidate: str, current: str) -> bool:
    return parse_version(candidate) > parse_version(current)


def platform_asset_name(system: str | None = None, machine: str | None = None) -> str:
    """Legacy helper retained for compatibility; updates use one shared content asset."""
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
    return _validate_url(url)


def find_platform_asset(release: dict, asset_name: str) -> dict:
    """Legacy validation helper; the automatic updater never downloads platform executables."""
    for item in release.get("assets", []):
        if not isinstance(item, dict) or item.get("name") != asset_name:
            continue
        digest = str(item.get("digest") or "")
        if not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
            raise UpdateError("GitHub did not provide a SHA-256 digest for this update.")
        size = int(item.get("size") or 0)
        if size <= 0 or size > MAX_DOWNLOAD_BYTES:
            raise UpdateError("The update package size is outside the allowed limit.")
        return {
            "name": asset_name,
            "url": _validate_url(item.get("browser_download_url", "")),
            "sha256": digest.split(":", 1)[1].lower(),
            "size": size,
        }
    raise UpdateError(f"No {asset_name} package is attached to the latest TierPOP release.")


def fetch_latest_release() -> dict:
    try:
        with _open_url(LATEST_RELEASE_API) as response:
            raw = response.read(2 * 1024 * 1024 + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise UpdateError(f"Could not contact GitHub Releases: {exc}") from exc
    if len(raw) > 2 * 1024 * 1024:
        raise UpdateError("The GitHub release response was unexpectedly large.")
    try:
        release = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise UpdateError("GitHub returned an invalid release response.") from exc
    if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
        raise UpdateError("GitHub did not return a published stable release.")
    if not str(release.get("html_url", "")).startswith("https://github.com/ThunderZyro/TierPOP/releases/"):
        raise UpdateError("The update response did not belong to the official TierPOP repository.")
    return release


def find_content_asset(release: dict) -> dict:
    for item in release.get("assets", []):
        if not isinstance(item, dict) or item.get("name") != CONTENT_ASSET_NAME:
            continue
        digest = str(item.get("digest") or "")
        if not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
            raise UpdateError("GitHub did not provide a SHA-256 digest for the content update.")
        size = int(item.get("size") or 0)
        if size <= 0 or size > MAX_DOWNLOAD_BYTES:
            raise UpdateError("The content update size is outside the allowed limit.")
        return {
            "name": CONTENT_ASSET_NAME,
            "url": _validate_url(item.get("browser_download_url", "")),
            "sha256": digest.split(":", 1)[1].lower(),
            "size": size,
        }
    raise UpdateError(f"No {CONTENT_ASSET_NAME} asset was attached to the latest release.")


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_sha256(path: str | Path, expected: str) -> bool:
    value = str(expected).lower().removeprefix("sha256:")
    return bool(re.fullmatch(r"[0-9a-f]{64}", value)) and sha256_file(path) == value


def download_content(asset: dict, folder: Path, progress=None) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    final = folder / CONTENT_ASSET_NAME
    partial = folder / (CONTENT_ASSET_NAME + ".part")
    total, received = int(asset["size"]), 0
    digest = hashlib.sha256()
    try:
        with _open_url(asset["url"]) as response, partial.open("wb") as output:
            length = response.headers.get("Content-Length")
            if length and int(length) > MAX_DOWNLOAD_BYTES:
                raise UpdateError("The content update exceeds the download limit.")
            while True:
                if QThread.currentThread().isInterruptionRequested():
                    raise UpdateError("The content download was cancelled.")
                block = response.read(256 * 1024)
                if not block:
                    break
                received += len(block)
                if received > total or received > MAX_DOWNLOAD_BYTES:
                    raise UpdateError("The content download was larger than GitHub advertised.")
                output.write(block)
                digest.update(block)
                if progress:
                    progress(received, total)
        if received != total or digest.hexdigest() != asset["sha256"]:
            raise UpdateError("The downloaded content failed its size or SHA-256 check.")
        os.replace(partial, final)
        return final
    except Exception as exc:
        partial.unlink(missing_ok=True)
        if isinstance(exc, UpdateError):
            raise
        raise UpdateError(f"Could not download the content update: {exc}") from exc


def extract_content_archive(archive: Path, destination: Path) -> Path:
    """Extract only approved files, rejecting traversal, links, duplicates and zip bombs."""
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    total = 0
    try:
        with zipfile.ZipFile(archive) as bundle:
            infos = bundle.infolist()
            if not infos or len(infos) > MAX_CONTENT_FILES:
                raise UpdateError("The content update contains an unexpected number of files.")
            for info in infos:
                if info.is_dir():
                    continue
                name = info.filename
                path = PurePosixPath(name)
                if (not name or "\\" in name or path.is_absolute()
                    or any(part in {"", ".", ".."} for part in path.parts)
                    or re.match(r"^[A-Za-z]:", path.parts[0] if path.parts else "")):
                    raise UpdateError("The content update contains an unsafe file path.")
                if name in seen:
                    raise UpdateError("The content update contains duplicate file paths.")
                seen.add(name)
                if Path(name).suffix.lower() not in ALLOWED_SUFFIXES:
                    raise UpdateError(f"The content update contains a disallowed file: {name}")
                if ((info.external_attr >> 16) & 0o170000) == stat.S_IFLNK:
                    raise UpdateError("The content update may not contain symbolic links.")
                total += int(info.file_size)
                if total > MAX_CONTENT_BYTES:
                    raise UpdateError("The extracted content update exceeds the size limit.")
                target = destination.joinpath(*path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(info) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output, length=256 * 1024)
        if not REQUIRED_FILES.issubset(seen):
            missing = ", ".join(sorted(REQUIRED_FILES - seen))
            raise UpdateError(f"The content update is incomplete. Missing: {missing}")
        return destination
    except Exception as exc:
        shutil.rmtree(destination, ignore_errors=True)
        if isinstance(exc, UpdateError):
            raise
        raise UpdateError(f"The content archive could not be opened: {exc}") from exc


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
            version = ".".join(map(str, parse_version(release.get("tag_name", ""))))
            if parse_version(version) <= parse_version(self.current_version):
                self.result_ready.emit({"status": "current", "version": version})
                return
            asset = find_content_asset(release)
            self.progress_text.emit(f"TierPOP {version} is available. Downloading new content only…")
            path = download_content(
                asset, self.download_dir,
                lambda done, total: self.progress_text.emit(f"Downloading content… {done * 100 // max(1, total)}%"),
            )
            self.result_ready.emit({"status": "downloaded", "version": version, "path": str(path), "digest": asset["sha256"], "asset": CONTENT_ASSET_NAME})
        except Exception as exc:
            self.result_ready.emit({"status": "error", "error": str(exc)})


def _clear_pending(settings) -> None:
    for key in ("updates/pending_path", "updates/pending_digest", "updates/pending_version", "updates/pending_asset"):
        settings.remove(key)


class UpdateManager(QObject):
    """Download, verify and swap only the external Content folder."""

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
            last = float(self.settings.value("updates/last_check_epoch", 0) or 0)
        except (TypeError, ValueError):
            last = 0
        if time.time() - last >= CHECK_INTERVAL_SECONDS:
            self.check_now(automatic=True)

    def check_now(self, automatic: bool = False):
        if self.worker and self.worker.isRunning():
            if not automatic:
                QMessageBox.information(self.window, "TierPOP updater", "An update check is already running.")
            return
        self._automatic_check = automatic
        self.settings.setValue("updates/last_check_epoch", int(time.time()))
        self._show_status("Checking for TierPOP content updates…")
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
        if result.get("status") == "current":
            self._show_status(f"TierPOP is up to date ({self.current_version}).")
            if not self._automatic_check:
                QMessageBox.information(self.window, "No updates available", f"You're using the latest TierPOP version ({self.current_version}).")
        elif result.get("status") == "downloaded":
            for key, value in (("path", result["path"]), ("digest", result["digest"]), ("version", result["version"]), ("asset", result["asset"])):
                self.settings.setValue("updates/pending_" + key, value)
            self._offer_restart(result)
        else:
            self._show_status("TierPOP update check failed.")
            if not self._automatic_check:
                QMessageBox.warning(self.window, "Update check failed", result.get("error", "An unknown update error occurred."))

    def _load_pending(self) -> dict | None:
        path = Path(str(self.settings.value("updates/pending_path", "")))
        digest = str(self.settings.value("updates/pending_digest", ""))
        version = str(self.settings.value("updates/pending_version", ""))
        asset = str(self.settings.value("updates/pending_asset", ""))
        if asset != CONTENT_ASSET_NAME or not path.is_file() or not digest or not version:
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
            self.window, "TierPOP content update downloaded",
            f"TierPOP {version} content is downloaded and verified.\n\nRestart to install it?\n\nTierPOP.exe will not be replaced.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.install_and_restart(pending)
        else:
            self._show_status(f"TierPOP {version} content is ready. Restart the app to install it.")

    def install_and_restart(self, pending: dict) -> bool:
        if not getattr(sys, "frozen", False):
            QMessageBox.information(self.window, "Updater preview", "Automatic installation is available in the packaged desktop app.")
            return False
        archive = Path(pending["path"])
        if not archive.is_file() or not verify_sha256(archive, pending["digest"]):
            _clear_pending(self.settings)
            QMessageBox.warning(self.window, "Update verification failed", "The content update is missing or has changed. Check for updates again.")
            return False
        content = Path(__file__).resolve().parent
        staged = content.with_name(content.name + ".tierpop-staging")
        try:
            if not os.access(content.parent, os.W_OK):
                raise UpdateError("TierPOP's installation folder is not writable. Move TierPOP to a folder you can edit, then retry.")
            extract_content_archive(archive, staged)
            if sys.platform == "win32":
                self._install_windows(staged, content)
            elif sys.platform == "darwin":
                self._install_macos(staged, content)
            elif sys.platform.startswith("linux"):
                self._install_linux(staged, content)
            else:
                raise UpdateError(f"Automatic updates are not supported on {sys.platform!r}.")
        except Exception as exc:
            QMessageBox.warning(self.window, "Could not install content update", str(exc))
            return False
        _clear_pending(self.settings)
        QMessageBox.information(self.window, "Restarting TierPOP", "TierPOP will close, replace only the Content folder, keep TierPOP.exe unchanged, and reopen.")
        QApplication.quit()
        return True

    def _install_windows(self, staged: Path, content: Path):
        executable = Path(sys.executable).resolve()
        backup = content.with_name(content.name + ".tierpop-old")
        script = self.download_dir / "install-content-update.ps1"
        quote = lambda value: "'" + str(value).replace("'", "''") + "'"
        script.write_text(
            "$ErrorActionPreference = 'Stop'\n"
            f"$pidToWait = {os.getpid()}\n$target = {quote(content)}\n$staged = {quote(staged)}\n"
            f"$backup = {quote(backup)}\n$executable = {quote(executable)}\n"
            "while (Get-Process -Id $pidToWait -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 500 }\n"
            "if (Test-Path -LiteralPath $backup) { Remove-Item -LiteralPath $backup -Recurse -Force }\n"
            "Move-Item -LiteralPath $target -Destination $backup\n"
            "try { Move-Item -LiteralPath $staged -Destination $target } catch { Move-Item -LiteralPath $backup -Destination $target; throw }\n"
            "Start-Process -FilePath $executable\nRemove-Item -LiteralPath $backup -Recurse -Force -ErrorAction SilentlyContinue\n"
            "Remove-Item -LiteralPath $MyInvocation.MyCommand.Path -Force -ErrorAction SilentlyContinue\n",
            encoding="utf-8",
        )
        powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if not powershell:
            raise UpdateError("Windows PowerShell was not found.")
        flags = getattr(subprocess, "DETACHED_PROCESS", 8) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 512) | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        subprocess.Popen([powershell, "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", str(script)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags, close_fds=True)

    def _install_linux(self, staged: Path, content: Path):
        executable = Path(sys.executable).resolve()
        backup = content.with_name(content.name + ".tierpop-old")
        script = self.download_dir / "install-content-update.sh"
        script.write_text(
            "#!/bin/sh\nset -eu\n"
            f"pid={os.getpid()}\ntarget={shlex.quote(str(content))}\nstaged={shlex.quote(str(staged))}\n"
            f"backup={shlex.quote(str(backup))}\nexecutable={shlex.quote(str(executable))}\n"
            "while kill -0 \"$pid\" 2>/dev/null; do sleep 1; done\n"
            "rm -rf -- \"$backup\"\nmv -- \"$target\" \"$backup\"\n"
            "if ! mv -- \"$staged\" \"$target\"; then mv -- \"$backup\" \"$target\"; exit 1; fi\n"
            "\"$executable\" >/dev/null 2>&1 &\nrm -rf -- \"$backup\"\n",
            encoding="utf-8",
        )
        script.chmod(0o700)
        subprocess.Popen(["/bin/sh", str(script)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True)

    def _install_macos(self, staged: Path, content: Path):
        executable = Path(sys.executable).resolve()
        bundle = next((parent for parent in executable.parents if parent.name.endswith(".app")), None)
        if bundle is None or not bundle.is_dir():
            raise UpdateError("Could not locate TierPOP.app. Move the complete app bundle to Applications and retry.")
        backup = content.with_name(content.name + ".tierpop-old")
        script = self.download_dir / "install-content-update-macos.sh"
        script.write_text(
            "#!/bin/sh\nset -eu\n"
            f"pid={os.getpid()}\ntarget={shlex.quote(str(content))}\nstaged={shlex.quote(str(staged))}\n"
            f"backup={shlex.quote(str(backup))}\nbundle={shlex.quote(str(bundle))}\n"
            "while kill -0 \"$pid\" 2>/dev/null; do sleep 1; done\n"
            "rm -rf -- \"$backup\"\nmv -- \"$target\" \"$backup\"\n"
            "if ! mv -- \"$staged\" \"$target\"; then mv -- \"$backup\" \"$target\"; exit 1; fi\n"
            "open \"$bundle\"\nrm -rf -- \"$backup\"\n",
            encoding="utf-8",
        )
        script.chmod(0o700)
        subprocess.Popen(["/bin/sh", str(script)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True)

    def shutdown(self):
        worker = self.worker
        if worker and worker.isRunning():
            worker.requestInterruption()
            worker.wait(9500)
            if worker.isRunning():
                worker.setParent(None)
                _WORKERS.append(worker)
