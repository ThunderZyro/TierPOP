from __future__ import annotations

import base64
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

OLD_SOURCE_SHA = "314934eb86bf16d7f0fd86da5c9f358ff7ee8fe192c8da9c68e052eca9416ac7"
NEW_VERSION = "0.5.0"

def require_replace(source: str, old: str, new: str, label: str, expected: int = 1) -> str:
    count = source.count(old)
    if count != expected:
        raise RuntimeError(f"{label}: expected {expected} occurrence(s), found {count}")
    return source.replace(old, new)

def patch_main(app: Path):
    path = app / "main.py"
    source = path.read_text(encoding="utf-8")
    source = require_replace(source, 'APP_VERSION = "0.4.4"', f'APP_VERSION = "{NEW_VERSION}"', "app version")

    import_anchor = ")\n\nfrom PySide6.QtCore import"
    import_block = (
        ")\n\nfrom tierpop_features import (\n"
        "    ImageLibraryDialog,\n"
        "    DesignStudioDialog,\n"
        "    custom_stylesheet,\n"
        "    load_design_config,\n"
        "    normalize_design_config,\n"
        ")\n\nfrom PySide6.QtCore import"
    )
    source = require_replace(source, import_anchor, import_block, "feature module import")

    source = require_replace(
        source,
        '        self.settings = QSettings("TierPOP", "TierPOP")\n',
        '        self.settings = QSettings("TierPOP", "TierPOP")\n'
        '        self._design_config = load_design_config(self.settings)\n',
        "design settings initialization",
    )

    source = require_replace(
        source,
        "        app = QApplication.instance()\n"
        "        if app:\n"
        "            app.setStyleSheet(APP_STYLE_LIGHT if theme == \"light\" else APP_STYLE)\n",
        "        app = QApplication.instance()\n"
        "        if app:\n"
        "            base_stylesheet = APP_STYLE_LIGHT if theme == \"light\" else APP_STYLE\n"
        "            app.setStyleSheet(custom_stylesheet(base_stylesheet, theme, self._design_config))\n",
        "custom theme stylesheet",
    )

    toolbar_anchor = (
        '        add_images.clicked.connect(self.add_images)\n'
        '        tool_layout.addWidget(add_images)\n'
        '        add_text = QPushButton("＋  Add text item")'
    )
    toolbar_new = (
        '        add_images.clicked.connect(self.add_images)\n'
        '        tool_layout.addWidget(add_images)\n'
        '        image_library_button = QPushButton("Image library")\n'
        '        image_library_button.clicked.connect(lambda checked=False: self.open_image_library())\n'
        '        tool_layout.addWidget(image_library_button)\n'
        '        design_button = QPushButton("Design studio")\n'
        '        design_button.clicked.connect(lambda checked=False: self.open_design_studio())\n'
        '        tool_layout.addWidget(design_button)\n'
        '        add_text = QPushButton("＋  Add text item")'
    )
    source = require_replace(source, toolbar_anchor, toolbar_new, "image and design toolbar")

    menu_anchor = (
        '        templates_menu.addAction(open_template_action)\n\n'
        '        layouts_menu = self.menuBar().addMenu("Quick layouts")'
    )
    menu_new = (
        '        templates_menu.addAction(open_template_action)\n\n'
        '        images_menu = self.menuBar().addMenu("Images")\n'
        '        image_library_action = QAction("Open image library…", self)\n'
        '        image_library_action.triggered.connect(lambda checked=False: self.open_image_library())\n'
        '        images_menu.addAction(image_library_action)\n'
        '        google_action = QAction("Search Google Images…", self)\n'
        '        google_action.triggered.connect(lambda checked=False: self.open_image_library())\n'
        '        images_menu.addAction(google_action)\n'
        '        design_menu = self.menuBar().addMenu("Design")\n'
        '        design_action = QAction("Open Design Studio…", self)\n'
        '        design_action.triggered.connect(lambda checked=False: self.open_design_studio())\n'
        '        design_menu.addAction(design_action)\n\n'
        '        layouts_menu = self.menuBar().addMenu("Quick layouts")'
    )
    source = require_replace(source, menu_anchor, menu_new, "Images and Design menus")

    capture_anchor = (
        '            "current_project": self.current_project,\n'
        '        }\n'
    )
    capture_new = (
        '            "current_project": self.current_project,\n'
        '            "design": json.loads(json.dumps(self._design_config)),\n'
        '        }\n'
    )
    source = require_replace(source, capture_anchor, capture_new, "undo design state")

    restore_anchor = (
        '            self.current_project = state.get("current_project", self.current_project)\n'
        '            self.selected_item_ids.clear()\n'
    )
    restore_new = (
        '            self.current_project = state.get("current_project", self.current_project)\n'
        '            self._design_config = normalize_design_config(state.get("design", self._design_config))\n'
        '            self.settings.setValue("design/config", json.dumps(self._design_config))\n'
        '            self.set_theme(self._current_theme, persist=False)\n'
        '            self.selected_item_ids.clear()\n'
    )
    source = require_replace(source, restore_anchor, restore_new, "undo restores design config")

    payload_anchor = (
        '            "tiers": self.tiers,\n'
        '            "items": [],\n'
    )
    payload_new = (
        '            "tiers": self.tiers,\n'
        '            "items": [],\n'
        '            "design": json.loads(json.dumps(self._design_config)),\n'
    )
    source = require_replace(source, payload_anchor, payload_new, "project stores design config")

    load_anchor = (
        '                payload = json.loads(archive.read("project.json").decode("utf-8"))\n'
        '                raw_tiers, raw_items = validate_project_payload(payload)\n'
    )
    load_new = (
        '                payload = json.loads(archive.read("project.json").decode("utf-8"))\n'
        '                loaded_design = normalize_design_config(payload.get("design", self._design_config))\n'
        '                raw_tiers, raw_items = validate_project_payload(payload)\n'
    )
    source = require_replace(source, load_anchor, load_new, "project design load")

    load_apply_anchor = (
        '                self.items = new_items\n'
        '                self.tiers = new_tiers\n'
        '                self.selected_item_ids.clear()\n'
    )
    load_apply_new = (
        '                self.items = new_items\n'
        '                self.tiers = new_tiers\n'
        '                self._design_config = loaded_design\n'
        '                self.settings.setValue("design/config", json.dumps(self._design_config))\n'
        '                self.selected_item_ids.clear()\n'
    )
    source = require_replace(source, load_apply_anchor, load_apply_new, "project design apply")

    after_load_anchor = (
        '            self._update_window_title()\n'
        '            self.undo_stack.clear()\n'
    )
    after_load_new = (
        '            self._update_window_title()\n'
        '            self.set_theme(self._current_theme, persist=False)\n'
        '            self.undo_stack.clear()\n'
    )
    source = require_replace(source, after_load_anchor, after_load_new, "apply loaded design")

    image_reader_anchor = (
        '            reader.setAutoTransform(True)\n'
        '            source_size = reader.size()\n'
        '            if source_size.isValid():\n'
        '                reader.setScaledSize(source_size.scaled(self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio))\n'
    )
    image_reader_new = (
        '            reader.setAutoTransform(True)\n'
        '            fit_mode = (\n'
        '                Qt.AspectRatioMode.KeepAspectRatioByExpanding\n'
        '                if self.main_window._design_config.get("image_fit") == "Cover"\n'
        '                else Qt.AspectRatioMode.KeepAspectRatio\n'
        '            )\n'
        '            source_size = reader.size()\n'
        '            if source_size.isValid():\n'
        '                reader.setScaledSize(source_size.scaled(self.preview.size(), fit_mode))\n'
    )
    source = require_replace(source, image_reader_anchor, image_reader_new, "tile image-fit decode")
    source = require_replace(
        source,
        '                        Qt.AspectRatioMode.KeepAspectRatio,\n'
        '                        Qt.TransformationMode.SmoothTransformation,\n',
        '                        fit_mode,\n'
        '                        Qt.TransformationMode.SmoothTransformation,\n',
        "tile image-fit scaling",
    )

    old_palette = '''        palette = {
            "dark": {
                "background": "#11131a", "row": "#1b1e29", "tile": "#252a37",
                "tile_border": "#3a4155", "text": "#e8e9f2", "muted": "#7f879b",
                "accent": "#a78bfa",
            },
            "light": {
                "background": "#f1f2f8", "row": "#ffffff", "tile": "#f6f7fb",
                "tile_border": "#d2d7e5", "text": "#2d3145", "muted": "#73798d",
                "accent": "#7047d8",
            },
        }[theme]
'''
    new_palette = '''        palette = dict(self._design_config.get("palettes", {}).get(theme, {}))
        palette.setdefault("background", "#11131a" if theme == "dark" else "#f1f2f8")
        palette.setdefault("row", "#1b1e29" if theme == "dark" else "#ffffff")
        palette.setdefault("tile", "#252a37" if theme == "dark" else "#f6f7fb")
        palette.setdefault("text", "#e8e9f2" if theme == "dark" else "#2d3145")
        palette.setdefault("muted", "#7f879b" if theme == "dark" else "#73798d")
        palette.setdefault("accent", "#a78bfa" if theme == "dark" else "#7047d8")
        palette["tile_border"] = palette.get("border", "#3a4155" if theme == "dark" else "#d2d7e5")
        heading_font = self._design_config.get("heading_font", "Source Serif 4")
        body_font = self._design_config.get("font_family", "Figtree")
'''
    source = require_replace(source, old_palette, new_palette, "export color palette")

    source = require_replace(source, 'QFont("Segoe UI", scaled(27), QFont.Weight.Black)', 'QFont(heading_font, scaled(27), QFont.Weight.Black)', "export watermark font")
    source = require_replace(
        source,
        '        painter.setPen(QColor(palette["text"]))\n        painter.setFont(QFont("Segoe UI", scaled(22), QFont.Weight.Bold))\n        title_width =',
        '        painter.setPen(QColor(palette["text"]))\n        painter.setFont(QFont(heading_font, scaled(22), QFont.Weight.Bold))\n        title_width =',
        "export title font",
    )
    source = require_replace(
        source,
        '                    painter.setPen(QColor(palette["accent"]))\n                    painter.setFont(QFont("Segoe UI", scaled(22), QFont.Weight.Bold))\n',
        '                    painter.setPen(QColor(palette["accent"]))\n                    painter.setFont(QFont(body_font, scaled(22), QFont.Weight.Bold))\n',
        "export text placeholder font",
    )
    source = require_replace(source, 'QFont("Segoe UI", scaled(9))', 'QFont(body_font, scaled(9))', "export watermark detail font")
    source = require_replace(source, 'QFont("Segoe UI", scaled(20 if len(tier["label"]) > 5 else 24), QFont.Weight.Black)', 'QFont(body_font, scaled(20 if len(tier["label"]) > 5 else 24), QFont.Weight.Black)', "export tier label font")
    source = require_replace(source, 'QFont("Segoe UI", scaled(13), QFont.Weight.Bold)', 'QFont(body_font, scaled(13), QFont.Weight.Bold)', "export image placeholder font")

    source = require_replace(source, 'QFont("Segoe UI", scaled(8))', 'QFont(body_font, scaled(8))', "export tile caption font")
    source = require_replace(
        source,
        '                painter.drawRoundedRect(x, ty, tile_w, tile_h, scaled(7), scaled(7))\n',
        '                tile_radius = scaled(self._design_config.get("image_radius", 8))\n'
        '                painter.drawRoundedRect(x, ty, tile_w, tile_h, tile_radius, tile_radius)\n',
        "export tile radius",
    )

    cover_anchor = (
        '                    source_size = reader.size()\n'
        '                    if source_size.isValid():\n'
        '                        reader.setScaledSize(source_size.scaled(\n'
        '                            QSize(image_rect[2], image_rect[3]),\n'
        '                            Qt.AspectRatioMode.KeepAspectRatio,\n'
        '                        ))\n'
        '                    image = reader.read()\n'
        '                    if not image.isNull():\n'
        '                        scaled_image = image.scaled(\n'
        '                            QSize(image_rect[2], image_rect[3]),\n'
        '                            Qt.AspectRatioMode.KeepAspectRatio,\n'
        '                            Qt.TransformationMode.SmoothTransformation,\n'
        '                        )\n'
        '                        painter.drawImage(\n'
        '                            x + (tile_w - scaled_image.width()) // 2,\n'
        '                            ty + image_top + (image_height - scaled_image.height()) // 2,\n'
        '                            scaled_image,\n'
        '                        )\n'
    )
    cover_new = (
        '                    source_size = reader.size()\n'
        '                    image_fit = self._design_config.get("image_fit", "Contain")\n'
        '                    fit_mode = Qt.AspectRatioMode.KeepAspectRatioByExpanding if image_fit == "Cover" else Qt.AspectRatioMode.KeepAspectRatio\n'
        '                    if source_size.isValid():\n'
        '                        reader.setScaledSize(source_size.scaled(QSize(image_rect[2], image_rect[3]), fit_mode))\n'
        '                    image = reader.read()\n'
        '                    if not image.isNull():\n'
        '                        scaled_image = image.scaled(\n'
        '                            QSize(image_rect[2], image_rect[3]),\n'
        '                            fit_mode,\n'
        '                            Qt.TransformationMode.SmoothTransformation,\n'
        '                        )\n'
        '                        painter.save()\n'
        '                        painter.setClipRect(x + image_top, ty + image_top, image_rect[2], image_rect[3])\n'
        '                        painter.drawImage(\n'
        '                            x + (tile_w - scaled_image.width()) // 2,\n'
        '                            ty + image_top + (image_height - scaled_image.height()) // 2,\n'
        '                            scaled_image,\n'
        '                        )\n'
        '                        painter.restore()\n'
    )
    source = require_replace(source, cover_anchor, cover_new, "export Contain/Cover image fitting")

    methods = '''

    def open_image_library(self):
        dialog = ImageLibraryDialog(self)
        dialog.importRequested.connect(
            lambda paths: self.add_image_paths(paths, "unranked")
        )
        dialog.exec()

    def open_design_studio(self):
        dialog = DesignStudioDialog(self._design_config, self._current_theme, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._design_config = normalize_design_config(dialog.result_config())
            self.settings.setValue("design/config", json.dumps(self._design_config))
            self.set_theme(self._current_theme, persist=False)
            self._refresh_all_tiles()
            self._mark_dirty()
            self.statusBar().showMessage("Your custom design has been applied and saved.", 4000)

'''
    source = require_replace(source, "\n\ndef main():", methods + "\n\ndef main():", "new design and image methods")
    path.write_text(source, encoding="utf-8")

def patch_smoke_test(app: Path):
    path = app / "smoke_test.py"
    source = path.read_text(encoding="utf-8")
    source = require_replace(
        source,
        "from PySide6.QtWidgets import QApplication",
        "from PySide6.QtWidgets import QApplication, QDialogButtonBox",
        "headless smoke-test widget imports",
    )
    source = require_replace(
        source,
        "from main import DEFAULT_TIERS, ExportOptionsDialog, TierPOPWindow",
        "from main import DEFAULT_TIERS, ExportOptionsDialog, TierPOPWindow\n"
        "from tierpop_features import ImageLibraryDialog, DesignStudioDialog, MINECRAFT_ENTITIES",
        "feature UI smoke-test imports",
    )
    source = require_replace(
        source,
        "        window = TierPOPWindow()\n",
        "        window = TierPOPWindow()\n"
        "        # Exercise the paginated game/image catalogue and both editable color themes.\n"
        "        image_library = ImageLibraryDialog(window)\n"
        "        catalog_names = {entry[\"name\"] for entry in image_library.catalog}\n"
        "        assert len(image_library.catalog) >= 90, \"Image catalogue is missing starter templates\"\n"
        "        assert {\"Steve\", \"Herobrine\", \"Entity 303\", \"Null\", \"Wither Skeleton Skull\"} <= catalog_names\n"
        "        image_library.category.setCurrentText(\"Minecraft entities\")\n"
        "        assert len(image_library.filtered) == len(MINECRAFT_ENTITIES)\n"
        "        image_library.next_button.click()\n"
        "        assert \"Page 2\" in image_library.page_label.text(), \"Image library pagination failed\"\n"
        "        image_library.close()\n"
        "        design_dialog = DesignStudioDialog(window._design_config, \"dark\", window)\n"
        "        design_dialog.palette_mode.setCurrentText(\"Light\")\n"
        "        design_dialog.palette[\"accent\"] = \"#123456\"\n"
        "        design_dialog.palette_mode.setCurrentText(\"Dark\")\n"
        "        design_result = design_dialog.result_config()\n"
        "        assert design_result[\"palettes\"][\"light\"][\"accent\"] == \"#123456\", \"Light palette edits were lost\"\n"
        "        apply_button = design_dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Apply)\n"
        "        apply_button.click()\n"
        "        assert design_dialog.result() == 1, \"Design Studio Apply button did not accept the changes\"\n",
        "image library and design studio GUI smoke coverage",
    )
    source = require_replace(
        source,
        "        reset_action.trigger()\n",
        "        original_reset_board = window.reset_board\n"
        "        window.reset_board = lambda: original_reset_board(confirmed=True)\n"
        "        try:\n"
        "            reset_action.trigger()\n"
        "        finally:\n"
        "            window.reset_board = original_reset_board\n",
        "headless reset action",
    )
    path.write_text(source, encoding="utf-8")
def patch_docs(app: Path):
    readme_path = app / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    feature_block = """## v0.5.0 features

### Image library and search
- Paginated Image Library with Minecraft entities and game-character starter catalogues
- Search Steve, Alex, Herobrine, Entity 303, Null, Warden, Wither, Creeper, skulls, and dozens more by name
- Google Images buttons build searches with Game Name + Character + character PNG queries and open them in your browser
- Import downloaded images into the current board; imported files are copied into TierPOP's private working area
- A custom game/character search builder for any title or character
- Existing PNG, JPG, JPEG, WebP, BMP, and GIF imports, folder imports, clipboard images, and drag-and-drop remain supported

### Design Studio
- Claude-inspired warm-paper, terracotta, and serif-heading starting theme, plus Midnight, Lavender, Pixel World, and Neon Arcade presets
- Customize app background, panels, tier rows, image tiles, borders, text, secondary text, and accent colors
- Choose installed interface and heading fonts; the default stack uses Figtree and Source Serif 4 when available, with system fallbacks
- Set panel and image corner radii, border thickness, and Contain/Cover image fitting
- Design choices are saved in project and template files and restored with undo/redo
- PNG exports use the active design palette, typography, image fit, and tile finish

"""
    if "## v0.5.0 features" not in readme:
        readme = readme.replace("## v0.4.4 features", feature_block + "## v0.4.4 features", 1)
    readme = readme.replace(
        "The app currently has a **local template library**, not a public online catalogue.",
        "The app includes a local image/template library and opens Google Images searches in your browser. Downloaded images are imported and stored locally; TierPOP does not scrape Google or automatically copy third-party images."
    )
    readme_path.write_text(readme, encoding="utf-8")

    changelog_path = app / "CHANGELOG.md"
    changelog = changelog_path.read_text(encoding="utf-8")
    if "## 0.5.0" not in changelog:
        block = """## 0.5.0

- Added a paginated Image Library with Minecraft entity and popular game-character catalogues.
- Added Google Images search links with a custom game and character query builder.
- Added a Design Studio with editable palettes, typefaces, image fitting, borders, and corner radii.
- Saved design configuration inside project and template files and included it in undo/redo.
- Applied custom design settings to the live interface and PNG exports.

"""
        pos = changelog.find("\n## ")
        if pos >= 0:
            changelog = changelog[:pos + 1] + block + changelog[pos + 1:]
        else:
            changelog = changelog.rstrip() + "\n\n" + block
    changelog_path.write_text(changelog, encoding="utf-8")

def patch_repo_workflow(repo: Path, source_sha: str):
    workflow_path = repo / ".github" / "workflows" / "build-windows.yml"
    workflow = workflow_path.read_text(encoding="utf-8")
    workflow = require_replace(workflow, OLD_SOURCE_SHA, source_sha, "root workflow source checksum")
    workflow = require_replace(
        workflow,
        "for index in range(18):",
        "for index in sorted({int(p.stem.split('_')[-1]) for p in (root / 'chunks').glob('part_*.b64')} | {int(p.name.split('_')[-1]) for p in (root / 'fragments').glob('part_*')}):",
        "dynamic source chunk count",
    )
    workflow = workflow.replace('tag="v0.4.5-desktop.1"', 'tag="v0.5.0-desktop.1"')
    workflow = workflow.replace('tag = "v0.4.4-windows.2"', 'tag = "v0.5.0-desktop.1"')
    workflow = workflow.replace('TierPOP v0.4.5 - Windows, Linux and macOS', 'TierPOP v0.5.0 - Fully customizable desktop edition')
    workflow_path.write_text(workflow, encoding="utf-8")

def patch_root_readme(repo: Path):
    path = repo / "README.md"
    readme = path.read_text(encoding="utf-8")
    if "## v0.5.0" not in readme:
        addition = """## v0.5.0 — Image Library and Design Studio

TierPOP now includes a paginated image catalogue with Minecraft entities and game characters, Google Images search shortcuts, local image importing, and a Design Studio for custom palettes, fonts, image fitting, borders, and rounded corners. Saved projects and templates retain their design settings.

"""
        readme = readme.replace("## Downloads", addition + "## Downloads", 1)
    path.write_text(readme, encoding="utf-8")

def main():
    repo = Path.cwd()
    app = repo / "work" / "TierPOP"
    if not app.is_dir():
        raise SystemExit(f"Extracted TierPOP source folder is missing: {app}")
    patch_main(app)
    patch_smoke_test(app)
    patch_docs(app)

    tests = app / "tests" / "test_features.py"
    tests.write_text('''import unittest

from tierpop_features import (
    MINECRAFT_ENTITIES,
    build_google_images_query,
    google_images_url,
    image_catalog,
    normalize_design_config,
    DEFAULT_DESIGN_CONFIG,
    custom_stylesheet,
)

class ImageCatalogueTests(unittest.TestCase):
    def test_minecraft_starter_entities_include_requested_names(self):
        names = {name for name, _kind in MINECRAFT_ENTITIES}
        self.assertTrue({"Steve", "Alex", "Herobrine", "Entity 303", "Null", "Wither Skeleton Skull"} <= names)

    def test_catalogue_is_large_and_has_game_context(self):
        rows = image_catalog()
        self.assertGreaterEqual(len(rows), 90)
        self.assertTrue(all(row["game"] and row["query"] for row in rows))

    def test_query_uses_game_and_character(self):
        self.assertEqual(build_google_images_query("Minecraft", "Herobrine"), "Minecraft Herobrine")
        self.assertEqual(build_google_images_query("  ", "  Steve  "), "Steve")

    def test_google_images_url_is_image_search(self):
        url = google_images_url("Minecraft Herobrine character PNG")
        self.assertIn("google.com/search?tbm=isch", url)
        self.assertIn("Minecraft", url)

class DesignConfigTests(unittest.TestCase):
    def test_default_design_has_dark_and_light_palettes(self):
        config = normalize_design_config(DEFAULT_DESIGN_CONFIG)
        self.assertIn("dark", config["palettes"])
        self.assertIn("light", config["palettes"])
        self.assertEqual(config["font_family"], "Figtree")
        self.assertEqual(config["heading_font"], "Source Serif 4")

    def test_custom_stylesheet_uses_saved_colors_and_fonts(self):
        config = normalize_design_config(DEFAULT_DESIGN_CONFIG)
        sheet = custom_stylesheet("", "light", config)
        self.assertIn(config["palettes"]["light"]["accent"], sheet)
        self.assertIn("Figtree", sheet)
        self.assertIn("Source Serif 4", config["heading_font"])

if __name__ == "__main__":
    unittest.main()
''', encoding="utf-8")

    archive_path = repo / "TierPOP-source.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(app.rglob("*")):
            if not path.is_file():
                continue
            if "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            archive.write(path, Path("TierPOP") / path.relative_to(app))
    data = archive_path.read_bytes()
    source_sha = hashlib.sha256(data).hexdigest()
    encoded = base64.b64encode(data).decode("ascii")
    chunks_dir = repo / "source" / "chunks"
    fragments_dir = repo / "source" / "fragments"
    shutil.rmtree(chunks_dir, ignore_errors=True)
    shutil.rmtree(fragments_dir, ignore_errors=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(encoded), 5000):
        index = start // 5000
        (chunks_dir / f"part_{index:03d}.b64").write_text(encoded[start:start + 5000], encoding="ascii")
    patch_repo_workflow(repo, source_sha)
    patch_root_readme(repo)
    print(f"TierPOP v{NEW_VERSION} source bundle rebuilt: {len(data)} bytes")
    print(f"New source SHA-256: {source_sha}")
    print(f"Base64 characters: {len(encoded)}; chunks: {(len(encoded) + 4999) // 5000}")
    print("Updated app source, unit tests, README, changelog, build checksum, chunk reconstruction, and release tag.")

if __name__ == "__main__":
    main()
