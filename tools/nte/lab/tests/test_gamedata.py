import unittest

from lab import gamedata


class T(unittest.TestCase):
    def test_esper_base(self):
        n = gamedata.esper("nitsa")
        self.assertEqual(n["id"], "1078")
        self.assertEqual(n["atk"](80), 406)
        self.assertEqual(n["element"], "Psyche")

    def test_ratio(self):
        self.assertEqual(gamedata.ratio("nitsa", "ultimate", "Ultimate DMG"), [0.68, 4.08])
        self.assertEqual(gamedata.ratio("nitsa", "ultimate", "Ultimate DMG", 1), [0.34, 2.04])

    def test_figure_level(self):
        self.assertAlmostEqual(gamedata.figure("Nitsa", "Nitsa_Gskill_Ex_Coef", 10), 4.2869, 4)
        self.assertAlmostEqual(gamedata.figure("Nitsa", "Nitsa_Gskill_Ex_Coef", 1), 2.1445, 4)
        self.assertAlmostEqual(gamedata.figure("Nitsa", "Nitsa_GSkill_AtkUp"), 0.075)

    def test_arc_tiers(self):
        a = gamedata.arc("e8-q")
        self.assertEqual(a["type"], "Solid")
        self.assertEqual(a["values"](1), [0.10, 0.16, 0.16, 0.48])
        self.assertEqual(a["values"](5), [0.20, 0.32, 0.32, 0.96])
        self.assertEqual(a["atk"](80), 570)
        self.assertEqual(a["sub"], "CRIT Rate")
        self.assertAlmostEqual(a["sub_value"](80), 0.24)

    def test_enemy(self):
        e = gamedata.enemy_boss_abyss()
        self.assertIn("psyche", e["res"])
        self.assertGreater(e["def"], 0)
        self.assertTrue(e["name"])


if __name__ == "__main__":
    unittest.main()
