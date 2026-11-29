import unittest

from tierpop_redesign import (\n    ALLOWED_GALLERY_HOSTS, MINECRAFT_ICON_URLS, PALWORLD_ICON_URLS,\n    PALWORLD_PALS, normalize_scale,\n)\nfrom urllib.parse import urlparse


class RedesignDataTests(unittest.TestCase):
    def test_palworld_pack_has_useful_unique_entries(self):
        names = [name for name, _description in PALWORLD_PALS]
        self.assertGreaterEqual(len(names), 40)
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
        for url in PALWORLD_ICON_URLS.values():
            parsed = urlparse(url)
            self.assertEqual(parsed.scheme, "https")
            self.assertEqual(parsed.hostname, "cdn.paldb.cc")

    def test_minecraft_renders_use_approved_host(self):
        self.assertGreaterEqual(len(MINECRAFT_ICON_URLS), 10)
        for url in MINECRAFT_ICON_URLS.values():
            parsed = urlparse(url)
            self.assertEqual(parsed.scheme, "https")
            self.assertEqual(parsed.hostname, "skinrender.dev")

    def test_gallery_hosts_are_narrowly_allowlisted(self):
        self.assertEqual(ALLOWED_GALLERY_HOSTS, {"cdn.paldb.cc", "skinrender.dev"})


if __name__ == "__main__":
    unittest.main()
