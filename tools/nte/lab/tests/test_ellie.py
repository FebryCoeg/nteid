import unittest

from lab import gamedata, run
from lab.espers import ellie


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = run.compare(ellie)

    def test_signature_is_100(self):
        self.assertAlmostEqual(self.res["arcs"]["flower-box-theater@1"], 100.0, 6)

    def test_all_synthesis_ranked(self):
        self.assertEqual({k.split("@")[0] for k in self.res["arcs"]}, set(gamedata.arcs_of_type("Synthesis")))

    def test_contribution_parts_positive(self):
        d = ellie.team_dps("flower-box-theater")
        self.assertGreater(d.parts["ellie"], 0)
        self.assertGreater(d.parts["marionette"], 0)
        self.assertGreater(d.parts["buff"], 0)
        self.assertAlmostEqual(d.contrib_total, d.parts["ellie"] + d.parts["marionette"] + d.parts["buff"], 3)

    def test_marionette_cap(self):
        d = ellie.team_dps("flower-box-theater")
        cap = 10 * (gamedata.esper("ellie")["atk"](80) + gamedata.arc("flower-box-theater")["atk"](80))
        self.assertLessEqual(max(d.marionette_ticks), cap + 1e-6)

    def test_a1_and_a4_help(self):
        a = self.res["awakening"]["single"]
        self.assertGreater(a["1"], 0)
        self.assertGreater(a["4"], 0)
        self.assertAlmostEqual(a["2"], 0.0, 6)  # A2 hanya heal

    def test_hp_scaling_hits(self):
        hits = ellie.ellie_hits({"basic": 10, "redirect": 10, "ultimate": 10, "support": 10}, set(), 0.0, 1.0, 2.5)[0]
        self.assertTrue(hits and all(h.scale == "hp" for h in hits))


if __name__ == "__main__":
    unittest.main()
