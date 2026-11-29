import unittest

from tierpop_redesign import PALWORLD_PALS, normalize_scale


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


if __name__ == "__main__":
    unittest.main()
