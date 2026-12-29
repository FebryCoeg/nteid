import unittest

import dmgformula as F
from lab.engine import Effect, Hit, Stats, simulate

ENEMY = {"def": 1140, "res": {"psyche": 0.2}}  # 1140 = 6*(100+90): sama dengan def_zone(80, 90)


def base():
    return Stats(base_atk=1000, cr=0.05, cd=0.5)


def one(hit, effects=(), events=()):
    return simulate([hit], list(events), list(effects), base(), ENEMY).total


class T(unittest.TestCase):
    def test_single_hit_matches_formula(self):
        want = 1000 * 1.0 * F.crit_mult(0.05, 0.5) * F.def_zone(80, 90) * F.res_zone(0.2)
        self.assertAlmostEqual(one(Hit(0, 1.0, "psyche")), want, 6)

    def test_mental_skips_def(self):
        p, m = one(Hit(0, 1.0, "psyche")), one(Hit(0, 1.0, "mental"))
        self.assertAlmostEqual(m / p, 1 / F.def_zone(80, 90), 6)

    def test_psyche_bonus_not_on_mental(self):
        def bonus(s, n, h):
            s.dmg["psyche"] = s.dmg.get("psyche", 0) + 0.5
        eff = [Effect("always", bonus)]
        self.assertAlmostEqual(one(Hit(0, 1, "psyche"), eff) / one(Hit(0, 1, "psyche")), 1.5, 6)
        self.assertAlmostEqual(one(Hit(0, 1, "mental"), eff) / one(Hit(0, 1, "mental")), 1.0, 6)

    def test_timed_buff_window(self):
        def atk(s, n, h):
            s.atk_pct += 0.25
        eff = [Effect("ultimate", atk, duration=10)]
        r = simulate([Hit(5, 1, "psyche", name="a"), Hit(15, 1, "psyche", name="b")], [(0, "ultimate")], eff, base(), ENEMY)
        plain = one(Hit(0, 1, "psyche"))
        self.assertAlmostEqual(r.by_name["a"] / plain, 1.25, 6)
        self.assertAlmostEqual(r.by_name["b"] / plain, 1.0, 6)

    def test_stack_cap(self):
        def dmg(s, n, h):
            s.dmg["all"] = s.dmg.get("all", 0) + 0.1 * n
        eff = [Effect("tick", dmg, duration=30, max_stacks=3)]
        r = one(Hit(10, 1, "psyche"), eff, [(t, "tick") for t in range(5)])
        self.assertAlmostEqual(r / one(Hit(0, 1, "psyche")), 1.3, 6)

    def test_hit_event_after_own_damage(self):
        def cd(s, n, h):
            s.cd += 0.5
        eff = [Effect("hit:mental", cd, duration=25)]
        r = simulate([Hit(0, 1, "mental", name="a"), Hit(1, 1, "mental", name="b")], [], eff, base(), ENEMY)
        self.assertLess(r.by_name["a"], r.by_name["b"])

    def test_cooldown(self):
        def atk(s, n, h):
            s.atk_pct += 0.1
        eff = [Effect("redirect", atk, duration=30, max_stacks=5, cooldown=20)]
        r = one(Hit(15, 1, "psyche"), eff, [(0, "redirect"), (10, "redirect")])
        self.assertAlmostEqual(r / one(Hit(0, 1, "psyche")), 1.1, 6)

    def test_reset_on(self):
        def dmg(s, n, h):
            s.dmg["all"] = s.dmg.get("all", 0) + 0.1 * n
        eff = [Effect("tick", dmg, duration=99, max_stacks=10, reset_on="swap_out")]
        r = one(Hit(10, 1, "psyche"), eff, [(0, "tick"), (1, "tick"), (5, "swap_out"), (6, "tick")])
        self.assertAlmostEqual(r / one(Hit(0, 1, "psyche")), 1.1, 6)

    def test_hp_scaling(self):
        b = Stats(base_atk=1000, base_hp=20000, hp_pct=0.5, hp_flat=1000, cr=0.05, cd=0.5)
        r = simulate([Hit(0, 0.1, "psyche", scale="hp")], [], [], b, ENEMY).total
        a = simulate([Hit(0, 1.0, "psyche")], [], [], b, ENEMY).total
        self.assertAlmostEqual(r / a, (20000 * 1.5 + 1000) * 0.1 / 1000, 6)


if __name__ == "__main__":
    unittest.main()
