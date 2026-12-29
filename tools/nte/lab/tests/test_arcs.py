import unittest

from lab import arcs, gamedata
from lab.engine import Hit, Stats

TEAM = {"ally_redirect_support": 3, "boss": True}


def stats_after(slug, tier, hit, stacks=1):
    s = Stats(base_atk=1000)
    effs, notes, _ = arcs.arc_effects(slug, tier, TEAM)
    for e in effs:
        if e.trigger == "always":
            e.apply(s, 1, hit)
    return s


class T(unittest.TestCase):
    def test_e8q_values(self):
        s = stats_after("e8-q", 1, Hit(0, 1, "psyche"))
        self.assertAlmostEqual(s.cr, 0.05 + 0.10)
        self.assertAlmostEqual(s.dmg["mental"], 0.16)
        self.assertAlmostEqual(s.dmg["psyche"], 0.16)
        effs, _, _ = arcs.arc_effects("e8-q", 1, TEAM)
        cd = [e for e in effs if e.trigger == "hit:mental"][0]
        self.assertEqual(cd.duration, 25)

    def test_tier5_differs(self):
        f1 = [e for e in arcs.arc_effects("fluff-of-fearlessness", 1, TEAM)[0] if e.trigger == "ultimate"][0]
        f5 = [e for e in arcs.arc_effects("fluff-of-fearlessness", 5, TEAM)[0] if e.trigger == "ultimate"][0]
        a, b = Stats(), Stats()
        f1.apply(a, 1, Hit(0, 1)); f5.apply(b, 1, Hit(0, 1))
        self.assertAlmostEqual(a.atk_pct, 0.25)
        self.assertAlmostEqual(b.atk_pct, 0.45)

    def test_base_stats(self):
        atk, sub, val = arcs.arc_base("e8-q", 80)
        self.assertEqual((atk, sub), (570, "CRIT Rate"))
        s = Stats()
        arcs.apply_sub(s, sub, val)
        self.assertAlmostEqual(s.cr, 0.05 + 0.24)

    def test_all_solid_known(self):
        for slug in gamedata.arcs_of_type("Solid"):
            effs, notes, extra = arcs.arc_effects(slug, 1, TEAM)
            self.assertIsInstance(notes, list)
            self.assertIsInstance(extra(25.0, 0.0), list)
            if slug not in arcs.MODELLED:
                self.assertTrue(notes, slug)

    def test_hp_sub(self):
        s = Stats(base_hp=10000)
        arcs.apply_sub(s, "HP %", 0.3)
        self.assertAlmostEqual(s.hp_pct, 0.3)

    def test_flower_box_team_buff(self):
        effs, notes = arcs.arc_team_effects("flower-box-theater", 1, wearer_hp=21500)
        s = Stats()
        effs[0].apply(s, 1, Hit(0, 1))
        self.assertAlmostEqual(s.dmg["all"], 0.003 * 21)
        self.assertEqual(effs[0].trigger, "heal")
        effs, _ = arcs.arc_team_effects("flower-box-theater", 1, wearer_hp=90000)
        s = Stats(); effs[0].apply(s, 1, Hit(0, 1))
        self.assertAlmostEqual(s.dmg["all"], 0.15)
        self.assertEqual(arcs.arc_team_effects("e8-q", 1, wearer_hp=20000), ([], []))

    def test_all_synthesis_known(self):
        for slug in gamedata.arcs_of_type("Synthesis"):
            effs, notes, extra = arcs.arc_effects(slug, 1, TEAM)
            self.assertIsInstance(extra(25.0, 0.0), list)
            if slug not in arcs.MODELLED:
                self.assertTrue(notes, slug)


if __name__ == "__main__":
    unittest.main()
