from __future__ import annotations

import base64
import hashlib
import shutil
import zipfile
from pathlib import Path

OLD_SOURCE_SHA = "ba3c83aa72235e25fd8bf5631b967d291b995526bf892b1446c37e35a61c3158"
NEW_VERSION = "0.5.1"

def replace_once(source: str, old: str, new: str, label: str):
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one source anchor, found {count}")
    return source.replace(old, new, 1)

def patch_main(app: Path):
    path = app / "main.py"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, 'APP_VERSION = "0.5.0"', f'APP_VERSION = "{NEW_VERSION}"', "app version")
    source = replace_once(
        source,
        ")\n\nfrom PySide6.QtCore import",
        ")\n\nfrom updater import UpdateManager\n\nfrom PySide6.QtCore import",
        "updater module import",
    )
    source = replace_once(
        source,
        "        self._suspend_dirty = False\n        self._update_window_title()\n",
        "        self._suspend_dirty = False\n"
        "        self._update_window_title()\n"
        "        self.update_manager = UpdateManager(self, self.settings, APP_VERSION, self._autosave_path.parent)\n"
        "        QTimer.singleShot(2500, self.update_manager.check_if_due)\n",
        "initialize scheduled updater",
    )
    source = replace_once(
        source,
        "\n    def set_theme(self, theme: str, persist: bool = True):",
        "\n        help_menu = self.menuBar().addMenu(\"Help\")\n"
        "        update_action = QAction(\"Check for updates…\", self)\n"
        "        update_action.triggered.connect(lambda checked=False: self.update_manager.check_now())\n"
        "        help_menu.addAction(update_action)\n"
        "\n    def set_theme(self, theme: str, persist: bool = True):",
        "add Help > Check for updates",
    )
    source = replace_once(
        source,
        "\n    def open_image_library(self):",
        "\n    def closeEvent(self, event):\n"
        "        manager = getattr(self, \"update_manager\", None)\n"
        "        if manager is not None:\n"
        "            manager.shutdown()\n"
        "        super().closeEvent(event)\n"
        "\n    def open_image_library(self):",
        "stop update worker when closing",
    )
    path.write_text(source, encoding="utf-8")

def patch_smoke(app: Path):
    path = app / "smoke_test.py"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '        window = TierPOPWindow()\n',
        '        window = TierPOPWindow()\n'
        '        assert hasattr(window, "update_manager"), "TierPOP updater was not initialized"\n'
        '        help_menus = [action.menu() for action in window.menuBar().actions() if action.menu() and action.text().replace("&", "") == "Help"]\n'
        '        assert any(action.text().startswith("Check for updates") for menu in help_menus for action in menu.actions()), "Manual update check menu item is missing"\n',
        "updater GUI smoke assertions",
    )
    path.write_text(source, encoding="utf-8")

def add_updater_tests(app: Path):
    tests = app / "tests" / "test_updater.py"
    tests.write_text('''import hashlib
import tempfile
import unittest
from pathlib import Path

from updater import (
    ALLOWED_HTTPS_HOSTS,
    CHECK_INTERVAL_DAYS,
    UpdateError,
    find_platform_asset,
    parse_release_version,
    platform_asset_name,
    validate_github_https_url,
    verify_sha256,
    version_is_newer,
)

class ReleaseVersionTests(unittest.TestCase):
    def test_release_tag_with_desktop_suffix(self):
        self.assertEqual(parse_release_version("v0.5.1-desktop.1"), (0, 5, 1))

    def test_release_tag_without_prefix(self):
        self.assertEqual(parse_release_version("1.2.3"), (1, 2, 3))

    def test_invalid_release_tag_is_rejected(self):
        with self.assertRaises(UpdateError):
            parse_release_version("latest")

    def test_only_a_higher_semantic_version_is_newer(self):
        self.assertTrue(version_is_newer("0.5.1", "0.5.0"))
        self.assertFalse(version_is_newer("0.5.0", "0.5.0"))
        self.assertFalse(version_is_newer("0.5.0", "0.5.1"))

    def test_checks_are_spaced_ten_days_apart(self):
        self.assertEqual(CHECK_INTERVAL_DAYS, 10)

class PlatformAssetTests(unittest.TestCase):
    def test_asset_name_for_each_desktop_platform(self):
        self.assertEqual(platform_asset_name("win32", "AMD64"), "TierPOP-Windows-x64.exe")
        self.assertEqual(platform_asset_name("linux", "x86_64"), "TierPOP-Linux-x86_64.tar.gz")
        self.assertEqual(platform_asset_name("darwin", "arm64"), "TierPOP-macOS-AppleSilicon.zip")
        self.assertEqual(platform_asset_name("darwin", "x86_64"), "TierPOP-macOS-Intel.zip")

    def test_update_urls_are_limited_to_github_https_hosts(self):
        for host in ALLOWED_HTTPS_HOSTS:
            self.assertTrue(validate_github_https_url(f"https://{host}/release/file"))
        with self.assertRaises(UpdateError):
            validate_github_https_url("http://github.com/file")
        with self.assertRaises(UpdateError):
            validate_github_https_url("https://example.com/file")

    def test_release_asset_requires_digest_and_known_download_host(self):
        release = {
            "assets": [{
                "name": "TierPOP-Windows-x64.exe",
                "browser_download_url": "https://github.com/ThunderZyro/TierPOP/releases/download/v0.5.1/TierPOP.exe",
                "digest": "sha256:" + "a" * 64,
                "size": 1234,
            }]
        }
        asset = find_platform_asset(release, "TierPOP-Windows-x64.exe")
        self.assertEqual(asset["sha256"], "a" * 64)
        release["assets"][0]["digest"] = None
        with self.assertRaises(UpdateError):
            find_platform_asset(release, "TierPOP-Windows-x64.exe")

class DownloadVerificationTests(unittest.TestCase):
    def test_sha256_verification(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "asset.bin"
            data = b"TierPOP verified update"
            path.write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            self.assertTrue(verify_sha256(path, digest))
            self.assertTrue(verify_sha256(path, "sha256:" + digest))
            self.assertFalse(verify_sha256(path, "0" * 64))

if __name__ == "__main__":
    unittest.main()
''', encoding="utf-8")

def patch_docs(app: Path):
    readme_path = app / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    feature = """## v0.5.1 features

### Automatic updates
- Checks the official TierPOP GitHub Release about every 10 days, with a manual check under Help
- Downloads the correct Windows, Linux, Apple Silicon, or Intel Mac package when a newer version is published
- Verifies the download against the SHA-256 digest published by GitHub before offering installation
- Asks whether to restart after the download; choosing later keeps the verified update ready for the next launch
- Uses a separate restart helper to replace the running executable or macOS app bundle only after TierPOP has closed

"""
    if "## v0.5.1 features" not in readme:
        readme = readme.replace("## v0.5.0 features", feature + "## v0.5.0 features", 1)
    readme_path.write_text(readme, encoding="utf-8")

    changelog_path = app / "CHANGELOG.md"
    changelog = changelog_path.read_text(encoding="utf-8")
    if "## 0.5.1" not in changelog:
        entry = """## 0.5.1

- Added a scheduled in-app updater that checks the official GitHub Releases feed every 10 days.
- Added a manual Help > Check for updates action.
- Added platform-specific downloads and SHA-256 verification before installation.
- Added restart helpers for Windows EXE, Linux executable, and macOS app-bundle updates.

"""
        pos = changelog.find("\n## ")
        if pos >= 0:
            changelog = changelog[:pos + 1] + entry + changelog[pos + 1:]
        else:
            changelog = changelog.rstrip() + "\n\n" + entry
    changelog_path.write_text(changelog, encoding="utf-8")

def patch_workflow(repo: Path, new_sha: str):
    path = repo / ".github" / "workflows" / "build-windows.yml"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, OLD_SOURCE_SHA, new_sha, "source bundle checksum")
    source = replace_once(source, 'tag="v0.5.0-desktop.1"', 'tag="v0.5.1-desktop.1"', "release tag")
    source = source.replace(
        'TierPOP v0.5.0 - Fully customizable desktop edition',
        'TierPOP v0.5.1 - Automatic desktop updater',
    )
    source = source.replace(
        "TierPOP v0.5.0 standalone desktop downloads",
        "TierPOP v0.5.1 standalone desktop downloads",
    )
    # Permit exactly the updater's standard-library HTTPS transport.
    audit_anchor = (
        '                          if module in blocked or any(module.startswith(item + ".") for item in blocked):\n'
        '                              findings.append(f"{path}:{node.lineno}: import {module}")'
    )
    audit_replacement = (
        '                          if path.name == "updater.py" and module == "urllib.request":\n'
        '                              continue\n'
        '                          if module in blocked or any(module.startswith(item + ".") for item in blocked):\n'
        '                              findings.append(f"{path}:{node.lineno}: import {module}")'
    )
    source = replace_once(source, audit_anchor, audit_replacement, "allow updater GitHub HTTPS transport")
    path.write_text(source, encoding="utf-8")

def patch_root_readme(repo: Path, source_sha: str, chunk_count: int):
    path = repo / "README.md"
    readme = path.read_text(encoding="utf-8")
    if "## v0.5.1" not in readme:
        section = """## v0.5.1 — Automatic updater

TierPOP now checks the official GitHub release feed every 10 days, downloads the correct package for the current platform, verifies its SHA-256 digest, and offers to restart to install it. Manual checks are available under Help.

"""
        readme = readme.replace("## v0.5.0", section + "## v0.5.0", 1)
    readme = readme.replace("complete v0.5.0 source bundle", "complete v0.5.1 source bundle")
    readme = readme.replace("as 21 Base64 chunks", f"as {chunk_count} Base64 chunks")
    path.write_text(readme, encoding="utf-8")

def main():
    repo = Path.cwd()
    app = repo / "work" / "TierPOP"
    if not (app / "main.py").is_file():
        raise SystemExit("work/TierPOP/main.py was not reconstructed")
    shutil.copy2(repo / "tools" / "updater.py", app / "updater.py")
    patch_main(app)
    patch_smoke(app)
    add_updater_tests(app)
    patch_docs(app)

    archive_path = repo / "TierPOP-source.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(app.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                archive.write(path, Path("TierPOP") / path.relative_to(app))
    data = archive_path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    encoded = base64.b64encode(data).decode("ascii")
    chunks = repo / "source" / "chunks"
    fragments = repo / "source" / "fragments"
    shutil.rmtree(chunks, ignore_errors=True)
    shutil.rmtree(fragments, ignore_errors=True)
    chunks.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(encoded), 5000):
        number = start // 5000
        (chunks / f"part_{number:03d}.b64").write_text(encoded[start:start + 5000], encoding="ascii")
    chunk_count = (len(encoded) + 4999) // 5000
    patch_workflow(repo, digest)
    patch_root_readme(repo, digest, chunk_count)
    print(f"Updated TierPOP source bundle: {len(data)} bytes")
    print(f"Updated source SHA-256: {digest}")
    print(f"Updated Base64 chunks: {chunk_count}")
    print("Added 10-day update checks, manual Help action, digest-verified download and restart installer.")

if __name__ == "__main__":
    main()
