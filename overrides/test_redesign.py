import os
import unittest

from tierpop_redesign import (
    ALLOWED_GALLERY_HOSTS, MINECRAFT_ICON_URLS, PALWORLD_ICON_URLS,
    PALWORLD_PALS, DARK_PALETTES, normalize_scale, _collection_data,
    _tp_valid_image_payload, GalleryThumbnailReceiver, GalleryThumbnailLoader, QDrag,
)
from urllib.parse import urlparse


class RedesignDataTests(unittest.TestCase):
    def test_palworld_pack_has_useful_unique_entries(self):
        names = [name for name, _description in PALWORLD_PALS]
        self.assertEqual(len(names), 288)
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("Lamball", names)
        self.assertIn("Jetragon", names)

    def test_zoom_scale_is_clamped(self):
        self.assertEqual(normalize_scale(0.1), 0.65)
        self.assertEqual(normalize_scale(2.0), 1.60)
        self.assertEqual(normalize_scale("not a number"), 1.0)

    def test_zoom_scale_accepts_normal_values(self):
        self.assertEqual(normalize_scale(1.25), 1.25)
        self.assertEqual(normalize_scale("0.85"), 0.85)

    def test_palworld_art_map_covers_every_starter_pal(self):
        names = {name for name, _description in PALWORLD_PALS}
        self.assertEqual(names, set(PALWORLD_ICON_URLS))
        self.assertEqual(len(PALWORLD_ICON_URLS), 288)
        for url in PALWORLD_ICON_URLS.values():
            parsed = urlparse(url)
            self.assertEqual(parsed.scheme, "https")
            self.assertEqual(parsed.hostname, "cdn.paldb.cc")

    def test_minecraft_renders_use_approved_host(self):
        self.assertGreaterEqual(len(MINECRAFT_ICON_URLS), 10)
        for url in MINECRAFT_ICON_URLS.values():
            parsed = urlparse(url)
            self.assertEqual(parsed.scheme, "https")
            self.assertEqual(parsed.hostname, "mc-api.bisai.dev")

    def test_gallery_hosts_are_narrowly_allowlisted(self):
        self.assertEqual(ALLOWED_GALLERY_HOSTS, {"cdn.paldb.cc", "mc-api.bisai.dev"})

    def test_new_design_presets_are_registered_for_dark_and_light(self):
        expected = {
            "Dracula", "Catppuccin Mocha", "Nord", "Cyberpunk",
            "Ocean", "Forest", "Rose Pine",
        }
        self.assertTrue(expected.issubset(DARK_PALETTES))
        from tierpop_features import LIGHT_PALETTES
        self.assertTrue(expected.issubset(LIGHT_PALETTES))

    def test_gallery_rejects_non_image_error_pages(self):
        self.assertFalse(_tp_valid_image_payload(b"<html>Access denied</html>"))
        self.assertFalse(_tp_valid_image_payload(b""))
        self.assertFalse(_tp_valid_image_payload(b"not an image"))

    def test_minecraft_thumbnail_map_only_contains_supported_mob_ids(self):
        self.assertIn("Creeper", MINECRAFT_ICON_URLS)
        self.assertIn("Ender Dragon", MINECRAFT_ICON_URLS)
        self.assertNotIn("Steve", MINECRAFT_ICON_URLS)
        self.assertNotIn("Wither Skeleton Skull", MINECRAFT_ICON_URLS)



class RedesignWindowIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        import main as main_module
        import tierpop_redesign

        cls.app = QApplication.instance() or QApplication([])
        tierpop_redesign.install(vars(main_module))
        cls.window = main_module.TierPOPWindow()
        cls.main_module = main_module
        cls.redesign = tierpop_redesign

    @classmethod
    def tearDownClass(cls):
        # The gallery runs in a child QThread. Stop it before Qt destroys the
        # window and its child objects, even when a test leaves a fetch active.
        cls.window._tp_closing_after_gallery = True
        worker = getattr(cls.window, "_tp_thumbnail_worker", None)
        thread = getattr(cls.window, "_tp_thumbnail_thread", None)
        if worker is not None:
            worker.cancel()
        if thread is not None and thread.isRunning():
            thread.requestInterruption()
            thread.quit()
            if not thread.wait(8000):
                raise RuntimeError("Gallery thumbnail thread did not stop during test cleanup")
        cls.app.processEvents()
        cls.window.close()
        cls.app.processEvents()

    def test_all_primary_pages_are_present(self):
        self.assertEqual(
            set(self.window._tp_pages),
            {"home", "board", "design", "library", "collection", "guide", "emojis"},
        )

    def test_manual_updater_is_visible_in_the_redesigned_app(self):
        self.assertTrue(hasattr(self.window, "update_manager"))
        self.assertTrue(hasattr(self.window, "_tp_update_button"))
        self.assertIn("Check for updates", self.window._tp_update_button.text())
        self.assertTrue(hasattr(self.window, "_tp_home_update_button"))
        self.assertIn("Check for updates", self.window._tp_home_update_button.text())
        self.assertFalse(self.window._tp_home_update_button.isHidden())
        self.assertFalse(self.window.menuBar().isVisible())

    def test_emoji_studio_is_registered_in_app_navigation(self):
        self.assertIn("emojis", self.window._tp_pages)
        self.assertIn("emojis", self.window._tp_nav_buttons)
        self.assertIsNotNone(self.window._tp_emoji_grid)

    def test_design_and_library_open_inside_the_main_window(self):
        self.window.open_design_studio()
        self.assertEqual(self.window._tp_active_page, "design")
        self.assertIs(self.window._tp_stack.currentWidget(), self.window._tp_pages["design"])

        self.window.open_image_library()
        self.assertEqual(self.window._tp_active_page, "library")
        self.assertIs(self.window._tp_stack.currentWidget(), self.window._tp_pages["library"])

        self.redesign._set_page(self.window, "collection", animate=False)
        self.assertTrue(self.window._tp_nav_buttons["library"].isChecked())

    def test_character_packs_are_available_to_the_landing_page(self):
        minecraft_title, _game, minecraft = _collection_data("minecraft")
        palworld_title, _game, pals = _collection_data("palworld")
        self.assertEqual(minecraft_title, "Minecraft Characters POP")
        self.assertEqual(palworld_title, "Palworld Pals POP")
        self.assertGreaterEqual(len(minecraft), 50)
        self.assertEqual(len(pals), 288)
        self.assertEqual(len(PALWORLD_PALS), 288)

    def test_continuous_zoom_updates_tile_dimensions(self):
        original = (self.window.tile_width, self.window.tile_height)
        self.redesign._tp_set_tile_scale(self.window, 1.25, persist=False)
        self.assertGreater(self.window.tile_width, original[0])
        self.assertGreater(self.window.tile_height, original[1])
        self.redesign._tp_set_tile_scale(self.window, 1.0, persist=False)


    def test_drag_handler_has_its_qt_drag_dependency(self):
        self.assertTrue(callable(QDrag))

    def test_theme_switches_are_idempotent_and_light_pages_have_light_colors(self):
        self.window.set_theme("light", persist=False)
        light = self.app.styleSheet()
        self.assertIn("#f1f2f3", light)
        self.assertEqual(light.count("QFrame#tpSidebar {"), 1)

        self.window.set_theme("light", persist=False)
        self.assertEqual(self.app.styleSheet(), light)

        self.window.set_theme("dark", persist=False)
        dark = self.app.styleSheet()
        self.assertIn("#17191d", dark)
        self.assertEqual(dark.count("QFrame#tpSidebar {"), 1)


    def test_gallery_loader_supports_cooperative_cancellation(self):
        from pathlib import Path
        loader = GalleryThumbnailLoader({}, Path.cwd(), generation=9)
        self.assertFalse(loader.cancel_event.is_set())
        loader.cancel()
        self.assertTrue(loader.cancel_event.is_set())

    def test_stale_gallery_progress_is_ignored_after_search_changes(self):
        previous_generation = self.window._tp_collection_generation
        previous_text = self.window._tp_collection_count.text()
        try:
            self.window._tp_collection_generation = 4
            self.window._tp_collection_count.setText("Current search results")
            receiver = GalleryThumbnailReceiver(self.window)
            receiver.progress_updated(1, 10, 3)
            self.assertEqual(
                self.window._tp_collection_count.text(),
                "Current search results",
            )
            receiver.progress_updated(1, 10, 4)
            self.assertIn("Loading artwork", self.window._tp_collection_count.text())
        finally:
            self.window._tp_collection_generation = previous_generation
            self.window._tp_collection_count.setText(previous_text)


if __name__ == "__main__":
    unittest.main()
