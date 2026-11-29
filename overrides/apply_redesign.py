from __future__ import annotations

"""Apply the maintained UI and updateable-content overlays to TierPOP source."""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "source" / "TierPOP"
OVERRIDES = ROOT / "overrides"


def main() -> None:
    if not APP.is_dir():
        raise SystemExit(f"Reconstructed TierPOP source was not found: {APP}")

    # The executable contains a stable launcher/runtime; changing app code is
    # handled by the external Content folder and its small release asset.
    for filename in ("tierpop_redesign.py", "updater.py", "launcher.py"):
        shutil.copy2(OVERRIDES / filename, APP / filename)

    for filename in ("test_redesign.py", "test_content_updater.py"):
        target = APP / "tests" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OVERRIDES / filename, target)

    main_file = APP / "main.py"
    source = main_file.read_text(encoding="utf-8")
    source = source.replace('APP_VERSION = "0.5.1"', 'APP_VERSION = "0.9.0"', 1)

    old_resource_path = '''def resource_path(relative_path: str) -> Path:
    """Resolve bundled assets in source runs and PyInstaller one-file builds."""
    bundle_root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return bundle_root / relative_path
'''
    new_resource_path = '''def resource_path(relative_path: str) -> Path:
    """Resolve assets beside the updateable application content."""
    return Path(__file__).resolve().parent / relative_path
'''
    if old_resource_path in source:
        source = source.replace(old_resource_path, new_resource_path, 1)
    elif new_resource_path not in source:
        raise SystemExit("Could not find TierPOP's resource_path() helper.")

    needle = "def main():\n    app = QApplication(sys.argv)\n"
    replacement = (
        "def main():\n"
        "    app = QApplication(sys.argv)\n"
        "    # Load the in-app home, collection, design, and guide experience.\n"
        "    import tierpop_redesign\n"
        "    tierpop_redesign.install(globals())\n"
    )
    if "tierpop_redesign.install(globals())" not in source:
        if needle not in source:
            raise SystemExit("Could not find TierPOP main() insertion point.")
        source = source.replace(needle, replacement, 1)

    main_file.write_text(source, encoding="utf-8")

    release_note = """## v0.9.0 features

### Smaller, content-only updates
- Kept TierPOP.exe as a stable launcher and moved app modules into a separate Content folder
- Future updates download and verify TierPOP-Content.zip instead of replacing the executable
- Existing v0.8.0 installations receive the new launcher through their current updater's final full-app download; first launch seeds Content/ from the embedded recovery archive
- Update installation stages the files, swaps only Content/, and restores the previous folder if the swap fails

### Existing tools retained
- Home, POP Library, collections, editor, project format, and exports
- Design Studio, Emoji Studio, seven additional color presets, and visible update controls
- Gallery image validation, retry support, local caching, and drag-and-drop editing

"""
    readme = APP / "README.md"
    readme_text = readme.read_text(encoding="utf-8")
    if "## v0.9.0 features" not in readme_text:
        readme.write_text(release_note + readme_text, encoding="utf-8")

    changelog = APP / "CHANGELOG.md"
    changelog_text = changelog.read_text(encoding="utf-8")
    if "## 0.9.0" not in changelog_text:
        changelog.write_text(
            "## 0.9.0 - Content-only updater\n\n"
            "- Split the stable launcher from updateable TierPOP app content.\n"
            "- Download and verify TierPOP-Content.zip for normal updates.\n"
            "- Replace only the Content folder after the app exits.\n"
            "- Include a seed-content migration for existing standalone installs. The v0.8.0 updater delivers the new launcher as its final full-app update; later updates are content-only.\n\n"
            + changelog_text,
            encoding="utf-8",
        )

    print("Applied TierPOP v0.9.0 content-only updater overlays.")


if __name__ == "__main__":
    main()
