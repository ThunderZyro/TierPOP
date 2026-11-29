import tempfile
import unittest
import zipfile
from pathlib import Path

from updater_content import CONTENT_ASSET_NAME, UpdateError, extract_content_archive, find_content_asset


class ContentAssetTests(unittest.TestCase):
    def test_content_asset_requires_digest_and_github_https_url(self):
        release = {"assets": [{
            "name": CONTENT_ASSET_NAME,
            "browser_download_url": "https://github.com/ThunderZyro/TierPOP/releases/download/v0.9.0/TierPOP-Content.zip",
            "digest": "sha256:" + "a" * 64,
            "size": 2048,
        }]}
        self.assertEqual(find_content_asset(release)["name"], CONTENT_ASSET_NAME)
        release["assets"][0]["digest"] = None
        with self.assertRaises(UpdateError):
            find_content_asset(release)


class ContentExtractionTests(unittest.TestCase):
    def _write_archive(self, path, files):
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, data in files.items():
                archive.writestr(name, data)

    def test_valid_bundle_updates_content_without_touching_executable(self):
        files = {
            "main.py": "print('app')",
            "tierpop_core.py": "CORE = True",
            "tierpop_features.py": "FEATURES = True",
            "tierpop_redesign.py": "REDESIGN = True",
            "updater_content.py": "UPDATER = True",
            "assets/tierpop.ico": "icon",
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive, destination = root / CONTENT_ASSET_NAME, root / "Content"
            executable = root / "TierPOP.exe"
            executable.write_bytes(b"stable executable")
            self._write_archive(archive, files)
            extract_content_archive(archive, destination)
            self.assertEqual((destination / "main.py").read_text(), "print('app')")
            self.assertEqual(executable.read_bytes(), b"stable executable")

    def test_path_traversal_is_rejected(self):
        files = {
            "main.py": "x", "tierpop_core.py": "x", "tierpop_features.py": "x",
            "tierpop_redesign.py": "x", "updater_content.py": "x", "../outside.py": "bad",
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "bad.zip"
            self._write_archive(archive, files)
            with self.assertRaises(UpdateError):
                extract_content_archive(archive, root / "Content")
            self.assertFalse((root.parent / "outside.py").exists())

    def test_incomplete_or_executable_payloads_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cases = (
                ("missing.zip", {"main.py": "x"}),
                ("exe.zip", {
                    "main.py": "x", "tierpop_core.py": "x", "tierpop_features.py": "x",
                    "tierpop_redesign.py": "x", "updater_content.py": "x", "payload.exe": "bad",
                }),
            )
            for name, files in cases:
                archive = root / name
                self._write_archive(archive, files)
                with self.subTest(name=name), self.assertRaises(UpdateError):
                    extract_content_archive(archive, root / (name + "-out"))


if __name__ == "__main__":
    unittest.main()
