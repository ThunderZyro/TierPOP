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
    source = source.replace('APP_VERSION = "0.5.1"', 'APP_VERSION = "0.6.0"', 1)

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

    version_note = """## v0.6.0 features

### A proper app, not one lonely screen
- New home screen with Minecraft Characters POP, Palworld Pals POP, and Game Characters POP collections
- In-app navigation for Home, Editor, Design Studio, POP Library, and the Quick Guide
- Character collections with search, Add to board, and Find artwork actions
- All 288 Palworld Pals plus Minecraft mob thumbnails, loaded on demand in the background and cached locally
- Artwork sources are credited in the app: PalDB.gg and Skin Render; only the cards on screen are fetched
- Embedded Design Studio; no separate modal window

### Better ranking tools
- Animated drag previews and drop transitions
- Tile-size slider plus Ctrl + mouse-wheel zoom
- Visible guide with beginner steps, tips, and shortcuts
- Refreshed dark interface, navigation, collection cards, and page transitions

"""

    readme_file = APP / "README.md"
    readme_text = readme_file.read_text(encoding="utf-8")
    if "## v0.6.0 features" not in readme_text:
        readme_file.write_text(version_note + readme_text, encoding="utf-8")

    changelog_file = APP / "CHANGELOG.md"
    changelog_text = changelog_file.read_text(encoding="utf-8")
    if "v0.6.0" not in changelog_text:
        changelog_file.write_text(
            "## 0.6.0 - In-app redesign\n\n"
            "- Rebuilt the app around a home screen, in-app pages, character collections, and a built-in guide.\n"
            "- Added animated drag-and-drop, continuous tile zoom, and an embedded Design Studio.\n\n"
            + changelog_text,
            encoding="utf-8",
        )

    print("Applied TierPOP v0.6.0 UI overlay.")
    print("Added: Home, POP collections, embedded Design Studio, Guide, animated drag, Ctrl+wheel zoom.")


if __name__ == "__main__":
    main()

