"""NTE Lab: hitung rekomendasi build satu Esper.

Pemakaian (dari akar repo):  PYTHONIOENCODING=utf-8 python tools/nte/lab/run.py nitsa [--json]
Hasil juga disimpan ke tools/nte/lab/out/<esper>.json.
"""
import copy
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __package__ in (None, ""):
    sys.path.insert(0, str(HERE.parent))
    __package__ = "lab"

from lab import arcs as A  # noqa: E402
from lab import gamedata as G  # noqa: E402
from lab.engine import Stats, simulate  # noqa: E402

GROUPS = ("basic", "redirect", "ultimate", "support")
SUBSTATS = {"CRIT Rate +1%": ("cr", 0.01), "CRIT DMG +2%": ("cd", 0.02), "ATK +1%": ("atk_pct", 0.01),
            "ATK +10": ("atk_flat", 10), "DMG +1%": ("dmg_all", 0.01)}


def base_stats(profile, arc_slug, extra=None):
    e = G.esper(profile.SLUG)
    atk, sub, val = A.arc_base(arc_slug, 80)
    p = profile.PANEL
    s = Stats(base_atk=e["atk"](80) + atk, atk_pct=p["atk_pct"], atk_flat=p["atk_flat"],
              cr=e["crit"] + p["cr"], cd=e["critDmg"] + p["cd"], dmg=dict(p["dmg"]))
    A.apply_sub(s, sub, val)
    if extra:
        field, v = extra
        if field == "dmg_all":
            s.dmg["all"] = s.dmg.get("all", 0.0) + v
        else:
            setattr(s, field, getattr(s, field) + v)
    return s


def dps(profile, arc_slug="", tier=1, skill_lv=None, awk=(), extra=None):
    arc_slug = arc_slug or profile.SIGNATURE
    skill_lv = skill_lv or {g: 10 for g in GROUPS}
    hits, events, effs, dur, notes = profile.build(skill_lv, set(awk))
    aeffs, anotes, extra_hits = A.arc_effects(arc_slug, tier, profile.TEAM)
    hits = hits + extra_hits(dur, 0.0)
    enemy = G.enemy_boss_abyss()
    r = simulate(hits, events, effs + aeffs, base_stats(profile, arc_slug, extra), enemy, duration=dur)
    return r, notes + anotes


def compare(profile):
    sig = profile.SIGNATURE
    ref, notes = dps(profile)
    ref_dps = ref.dps
    pct = lambda x: 100.0 * x / ref_dps  # noqa: E731
    out = {"esper": profile.SLUG, "signature": sig, "enemy": G.enemy_boss_abyss(), "assumptions": list(profile.ASSUMPTIONS)}
    allnotes = list(notes)

    arcs = {}
    for slug in G.arcs_of_type(G.esper(profile.SLUG)["arcType"]):
        tiers = (1, 5) if slug == sig else (1,)
        for t in tiers:
            r, n = dps(profile, slug, t)
            arcs[f"{slug}@{t}"] = pct(r.dps)
            allnotes += [x for x in n if x not in allnotes]
    out["arcs"] = dict(sorted(arcs.items(), key=lambda kv: -kv[1]))

    single = {str(a): pct(dps(profile, awk={a})[0].dps) - 100.0 for a in range(1, 7)}
    order, have, steps = [], set(), []
    for _ in range(6):
        cur = dps(profile, awk=have)[0].dps
        best = max((a for a in range(1, 7) if a not in have), key=lambda a: dps(profile, awk=have | {a})[0].dps)
        have = have | {best}
        nxt = dps(profile, awk=have)[0].dps
        order.append(best)
        steps.append({"awakening": best, "gain_pct": 100.0 * (nxt / cur - 1), "total_pct": pct(nxt)})
    out["awakening"] = {"single": single, "order": order, "steps": steps}

    skills = {}
    for g in GROUPS:
        lv = {x: 10 for x in GROUPS}
        lv[g] = 9
        skills[g] = 100.0 * (ref_dps / dps(profile, skill_lv=lv)[0].dps - 1)
    out["skills"] = dict(sorted(skills.items(), key=lambda kv: -kv[1]))

    subs = {k: pct(dps(profile, extra=v)[0].dps) - 100.0 for k, v in SUBSTATS.items()}
    out["substats"] = dict(sorted(subs.items(), key=lambda kv: -kv[1]))

    s = base_stats(profile, sig)
    out["panel"] = {"ATK": round(s.atk()), "CRIT Rate": round(s.cr * 100, 1), "CRIT DMG": round(s.cd * 100, 1)}
    out["reference"] = {"dps": ref_dps, "total": ref.total, "duration": ref.duration,
                        "by_name": {k: round(100 * v / ref.total, 1) for k, v in sorted(ref.by_name.items(), key=lambda kv: -kv[1])}}
    out["notes"] = allnotes
    return out


def report(res):
    name = lambda slug: G.arc(slug)["name"]  # noqa: E731
    L = [f"=== NTE Lab: {res['esper']} (patokan: {name(res['signature'])} T1 = 100%) ===",
         f"Musuh: {res['enemy']['name']} Abyss {res['enemy']['level_key']} · panel: " +
         ", ".join(f"{k} {v}" for k, v in res["panel"].items()), "", "Arc (DPS relatif):"]
    for k, v in res["arcs"].items():
        slug, t = k.split("@")
        L.append(f"  {v:6.1f}%  {name(slug)} T{t}")
    L += ["", "Awakening (dipasang sendiri, kenaikan DPS):"]
    L += [f"  A{a}: +{v:.1f}%" for a, v in res["awakening"]["single"].items()]
    bonus = {3: ", termasuk bonus 3 Awakening", 6: ", termasuk bonus 6 Awakening"}
    L.append("  Urutan terbaik: " + " → ".join(f"A{x['awakening']} (+{x['gain_pct']:.1f}%{bonus.get(i + 1, '')})"
                                               for i, x in enumerate(res["awakening"]["steps"])))
    L += ["", "Naik skill Lv9→10 (kenaikan DPS):"] + [f"  {g}: +{v:.1f}%" for g, v in res["skills"].items()]
    L += ["", "Sub-stat (per satuan):"] + [f"  {k}: +{v:.2f}%" for k, v in res["substats"].items()]
    L += ["", "Porsi damage rotasi patokan:"] + [f"  {k}: {v}%" for k, v in list(res["reference"]["by_name"].items())[:10]]
    L += ["", "Asumsi:"] + [f"  - {x}" for x in res["assumptions"]]
    L += ["", "Catatan:"] + [f"  - {x}" for x in res["notes"]]
    return "\n".join(L)


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    profile = importlib.import_module(f"lab.espers.{argv[0]}")
    res = compare(profile)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"{argv[0]}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1) if "--json" in argv else report(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
