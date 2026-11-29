from __future__ import annotations

"""Apply the maintained UI overlay to the reconstructed TierPOP source tree."""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "source" / "TierPOP"
OVERRIDES = ROOT / "overrides"


def main() -> None:
    if not APP.is_dir():
        raise SystemExit(f"Reconstructed TierPOP source was not found: {APP}")

    shutil.copy2(OVERRIDES / "tierpop_redesign.py", APP / "tierpop_redesign.py")
    test_target = APP / "tests" / "test_redesign.py"
    test_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OVERRIDES / "test_redesign.py", test_target)

    main_file = APP / "main.py"
    source = main_file.read_text(encoding="utf-8")
    source = source.replace('APP_VERSION = "0.5.1"', 'APP_VERSION = "0.8.0"', 1)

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

    version_note = """## v0.8.0 features

### A more considered desktop interface
- Rebuilt Home and POP Library around compact, useful collection rows and clear actions
- Reworked navigation, spacing, typography, controls, and collection browsing
- Added matching light and dark interface styles for the redesigned pages
- Removed ornamental shadows, oversized hero cards, and decorative copy in favor of a quieter desktop layout
- Kept the existing editor, project format, and ranking workflow intact

### Reliability fixes
- Fixed the missing Qt drag dependency so tile dragging can start correctly
- Prevented theme changes from stacking duplicate application stylesheets
- Made Light mode apply to the redesigned pages instead of leaving them dark
- Added collection-generation checks so stale gallery workers cannot overwrite the current search results
- Kept failed-image retry controls hidden until an image actually fails

### Existing tools retained
- Visible manual update checks and scheduled update checks
- Emoji Studio and seven additional color presets
- Gallery image validation, retry support, and local caching
- Continuous tile sizing, drag feedback, and animated drop transitions

"""
    readme_file = APP / "README.md"
    readme_text = readme_file.read_text(encoding="utf-8")
    if "## v0.8.0 features" not in readme_text:
        readme_file.write_text(version_note + readme_text, encoding="utf-8")

    changelog_file = APP / "CHANGELOG.md"
    changelog_text = changelog_file.read_text(encoding="utf-8")
    if "v0.8.0" not in changelog_text:
        changelog_file.write_text(
            "## 0.8.0 - Desktop UI rebuild and reliability fixes\n\n"
            "- Rebuilt Home, POP Library and collection browsing around a more compact desktop layout.\n"
            "- Added consistent Light and Dark styling and prevented duplicate global stylesheets.\n"
            "- Fixed the tile-drag import and ignored stale gallery results after searches change.\n"
            "\n"
            + changelog_text,
            encoding="utf-8",
        )

    print("Applied TierPOP v0.8.0 desktop UI and reliability overlay.")
    print("Added: desktop UI rebuild, theme consistency, safer gallery updates, drag fix, updater controls and Emoji Studio.")


if __name__ == "__main__":
    main()

