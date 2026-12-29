import unittest

from lab import gamedata, run
from lab.espers import nitsa


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = run.compare(nitsa)

    def test_signature_is_100(self):
        self.assertAlmostEqual(self.res["arcs"]["e8-q@1"], 100.0, 6)
        self.assertGreater(self.res["arcs"]["e8-q@5"], 100.0)

    def test_all_solid_ranked(self):
        got = {k.split("@")[0] for k in self.res["arcs"]}
        self.assertEqual(got, set(gamedata.arcs_of_type("Solid")))

    def test_awakening_positive(self):
        self.assertGreater(self.res["awakening"]["single"]["2"], 0)
        self.assertEqual(sorted(self.res["awakening"]["order"]), [1, 2, 3, 4, 5, 6])

    def test_mental_hits_present(self):
        hits, events, effects, dur, notes = nitsa.build({"basic": 10, "redirect": 10, "ultimate": 10, "support": 10}, set())
        self.assertTrue(any(h.kind == "mental" for h in hits))
        self.assertGreater(dur, 0)

    def test_skill_and_substats(self):
        self.assertEqual(set(self.res["skills"]), {"basic", "redirect", "ultimate", "support"})
        self.assertTrue(all(v > 0 for v in self.res["substats"].values()))


if __name__ == "__main__":
    unittest.main()
