"""Profil Ellie (1044, Incantation, Arc Synthesis) untuk NTE Lab — diukur sebagai support untuk Nitsa.

Nilai Ellie = kontribusinya ke damage tim: damage Ellie sendiri + Marionette DMG (Puppet Theater) + kenaikan damage
Nitsa dari buff Ellie (Limelight/A1, Flower Box Theater). Nitsa memakai build standar profil nitsa.py (e8=Q# T1, A0).
Rasio skill dari stats.json, nilai buff dari DT_EriEffectFigure. Waktu aksi = asumsi.
"""
import copy
from types import SimpleNamespace

from .. import arcs as A
from .. import gamedata as G
from ..engine import Effect, Hit, Stats, simulate
from . import nitsa

SLUG = "ellie"
SIGNATURE = "flower-box-theater"
TEAM = {"boss": True}
# Total stat dari cassette (main + sub + set), di luar stat dasar karakter dan Arc. Asumsi build heal/HP.
PANEL = {"hp_pct": 0.60, "hp_flat": 1500, "cr": 0.0, "cd": 0.0, "heal_bonus": 0.20, "dmg": {}}
SUBSTATS = {"HP +1%": ("hp_pct", 0.01), "HP +100": ("hp_flat", 100), "CRIT Rate +1%": ("cr", 0.01),
            "CRIT DMG +2%": ("cd", 0.02), "DMG +1%": ("dmg_all", 0.01)}
ASSUMPTIONS = [
    "Tim: Nitsa (build standar profil Nitsa, e8=Q# T1, A0) + Ellie. Nilai = kontribusi Ellie ke damage tim per rotasi Nitsa "
    "(~29 detik): damage Ellie + Marionette DMG + kenaikan damage Nitsa dari buff Ellie.",
    "Saat Nitsa keluar medan: Ellie masuk lewat Support (Stage Direction) → Entr'acte → Ultimate, lalu Nitsa masuk lagi "
    "dan memakai Ultimate. Rotasi berulang, jadi Limelight (25 dtk) dan Puppet Theater (20 dtk) ikut menutupi awal rotasi berikutnya.",
    "Cheers saat Ultimate: tingkat 40–79 (Entr'acte +40), atau 120 penuh dengan A3 (+5/dtk di luar medan).",
    "Marionette DMG = damage Redirect + Ultimate tim tiap 1 detik × rasio, dibatasi 1000% Base ATK Ellie (char + Arc) per "
    "penghitungan, tanpa pengali lain. Satu target (boss).",
    "Cassette Ellie: HP +60%, HP +1500, Healing Bonus +20% (asumsi build HP/heal). CRIT dasar 5%/50%.",
    "Musuh: boss Abyss terbaru. Mental RES = Psyche RES.",
]
NOTES = [
    "Heal dihitung terpisah (tidak masuk damage). Cycle Intensity dari Limelight/Flower Box tidak dihitung (Nitsa tidak bergantung Esper Cycle).",
    "A5: Ultimate langsung setelah Entr'acte (Ultimate kedua) tidak dihitung, hanya DMG Ultimate +30%.",
    "A6 (tanda Spotlight berpindah saat target mati) tidak berpengaruh pada satu boss.",
    "Ensemble Theater (summon DMG +25%) tidak berpengaruh: Nitsa tidak punya summon.",
    "Level skill di atas 10 (bonus Awakening) diperkirakan dari laju kenaikan Lv9→Lv10.",
]
GROUPS = ("basic", "redirect", "ultimate", "support")

F = lambda name, lv=10: G.figure("Eri", name, lv)  # noqa: E731


def _r(group, label, lv):
    if lv <= 10:
        return G.ratio(SLUG, group, label, lv)
    a, b = G.ratio(SLUG, group, label, 10), G.ratio(SLUG, group, label, 9)
    return [x * (x / y) ** (lv - 10) if y else x for x, y in zip(a, b)]


def _expand(group, label, lv):
    """Rasio sesuai format game ({0}%*3+{1}% → [a, a, a, b])."""
    fmt = next(x["f"] for x in G.esper(SLUG)["rows"](group) if label in x["l"])
    vals, out = _r(group, label, lv), []
    for i, part in enumerate(fmt.replace(" Max HP", "").split("+")):
        n = int(part.split("*")[1]) if "*" in part else 1
        out += [vals[i]] * n
    return out


def _add(field, v, tag=None, only=None, exclude=None):
    def ap(s, n, h):
        if only and only not in h.tags:
            return
        if exclude and exclude in h.tags:
            return
        if tag is None:
            setattr(s, field, getattr(s, field) + v * n)
        else:
            d = getattr(s, field)
            d[tag] = d.get(tag, 0.0) + v * n
    return ap


def ellie_hits(skill_lv, awk, t_sup, t_e, t_u):
    """Hit Ellie di jendela luar-medan Nitsa: Support (t_sup), Entr'acte (t_e), Ultimate (t_u)."""
    b7 = len(awk) >= 3
    lr, lu, ls = (skill_lv[g] + (1 if b7 and g != "support" else 0) for g in ("redirect", "ultimate", "support"))
    hits = []

    def put(t0, dur, ratios, tags, name):
        for i, r in enumerate(ratios):
            last = ("last",) if i == len(ratios) - 1 else ()
            hits.append(Hit(t0 + dur * (i + 0.5) / len(ratios), r, "incantation", tags + last, name, scale="hp"))
    put(t_sup, 1.0, _expand("support", "Support Skill", ls), ("support",), "Stage Direction")
    put(t_e, 1.5, _expand("redirect", "Skill DMG", lr), ("redirect",), "Entr'acte")
    put(t_u, 3.0, _expand("ultimate", "Ultimate DMG", lu), ("ultimate",), "Dance of the Puppeteer")
    events = [(t_sup, "support"), (t_e, "redirect"), (t_u, "ultimate")]
    return hits, events


def ellie_stats(arc_slug, extra=None):
    e = G.esper(SLUG)
    atk, sub, val = A.arc_base(arc_slug, 80)
    p = PANEL
    s = Stats(base_atk=e["atk"](80) + atk, base_hp=e["hp"](80), hp_pct=p["hp_pct"], hp_flat=p["hp_flat"],
              cr=e["crit"] + p["cr"], cd=e["critDmg"] + p["cd"], heal_bonus=p["heal_bonus"], dmg=dict(p["dmg"]))
    A.apply_sub(s, sub, val)
    if extra:
        field, v = extra
        if field == "dmg_all":
            s.dmg["all"] = s.dmg.get("all", 0.0) + v
        else:
            setattr(s, field, getattr(s, field) + v)
    return s


def panel(arc_slug):
    s = ellie_stats(arc_slug)
    for e in A.arc_effects(arc_slug, 1, TEAM)[0]:
        if e.trigger == "always":
            e.apply(s, 1, Hit(0, 0))
    return {"Max HP": round(s.hp()), "Base ATK": round(s.base_atk), "CRIT Rate": round(s.cr * 100, 1), "CRIT DMG": round(s.cd * 100, 1)}


def _nitsa_run(extra_events=(), extra_effects=()):
    from .. import run
    lv = {g: 10 for g in GROUPS}
    hits, events, effs, L, _ = nitsa.build(lv, set())
    aeffs, _, ax = A.arc_effects(nitsa.SIGNATURE, 1, nitsa.TEAM)
    hits = hits + ax(L, 0.0)
    base = run.base_stats(nitsa, nitsa.SIGNATURE)
    r = simulate(hits, events + list(extra_events), effs + aeffs + list(extra_effects), base, G.enemy_boss_abyss(), duration=L)
    return r, events, L


def team_dps(arc_slug="", tier=1, skill_lv=None, awk=(), extra=None):
    arc_slug = arc_slug or SIGNATURE
    skill_lv = skill_lv or {g: 10 for g in GROUPS}
    awk = set(awk)
    b7, b8 = len(awk) >= 3, len(awk) >= 6
    enemy = G.enemy_boss_abyss()
    notes = list(NOTES)

    alone, nev, L = _nitsa_run()
    t_out = next(t for t, n in nev if n == "swap_out")
    t_sup, t_e = t_out + 0.3, t_out + 1.3
    t_u = t_e + 1.5

    # Ellie sendiri
    eh, eev = ellie_hits(skill_lv, awk, t_sup, t_e, t_u)
    es = ellie_stats(arc_slug, extra)
    aeffs, anotes, ax = A.arc_effects(arc_slug, tier, TEAM)
    effs = list(aeffs)
    if 5 in awk:
        effs.append(Effect("always", _add("dmg", F("Buff_Player_Eri044_Awaken5_Q_DamageUp"), "all", only="ultimate")))
    if b8:
        effs.append(Effect("always", _add("cd", F("Buff_Player_Eri044_LevelExtra2_CritDamagebase_UltraSkill"), only="last")))
    er = simulate(eh + ax(L, 0.0), [(0.0, "start")] + eev, effs, es, enemy, duration=L)
    hp_s = copy.deepcopy(es)
    for e in aeffs:
        if e.trigger == "always":
            e.apply(hp_s, 1, Hit(0, 0))
    ellie_hp = hp_s.hp()

    # Buff Ellie ke Nitsa (berulang: salinan kejadian satu rotasi sebelumnya ikut menutupi awal rotasi)
    team_ev, team_eff = [], []
    for t in (t_u, t_u - L):
        team_ev += [(t, "limelight"), (t, "heal")]
    for t in (t_e, t_e - L):
        team_ev.append((t, "heal"))
    if 1 in awk:
        team_eff.append(Effect("limelight", _add("dmg", F("Buff_Player_Eri044_Awaken1_Spotlight_DamageUp"), "all",
                                                   exclude=None if b8 else "offfield"),
                               duration=F("Buff_Player_Eri044_Q_Spotlight_Duration"), name="A1 Limelight"))
    teffs, tnotes = A.arc_team_effects(arc_slug, tier, ellie_hp)
    team_eff += teffs
    withe, _, _ = _nitsa_run(team_ev, team_eff)

    # Marionette DMG (Puppet Theater): tiap 1 detik selama 20 detik setelah Ultimate Ellie
    tier_i = 3 if 3 in awk else 1                   # Cheers 120 dengan A3, 40–79 tanpa A3
    rates = [F("EllieLogic_Audience_SpreadRate_Awaken", i + 1) for i in range(4)] if 4 in awk else \
        [F(f"Ellie_Q_SpreadDamageRatio_Tier{i + 1}_Show") for i in range(4)]
    rate = rates[tier_i]
    cap = F("EllieLogic_Audience_SpreadCapRatio_Awaken" if b7 else "EllieLogic_Audience_SpreadCapRatio") * es.base_atk
    dur = F("Buff_Player_Eri044_Audience_Duration")
    rec = [(h.t, d) for h, d in withe.hits + er.hits
           if b7 or {"redirect", "ultimate"} & set(h.tags)]
    ticks = []
    for k in range(1, int(dur) + 1):
        s_end = t_u + k
        tot = 0.0
        for t, d in rec:
            for tt in (t, t + L):          # hit rotasi berikutnya yang jatuh di jendela
                if s_end - 1 < tt <= s_end:
                    tot += d
        ticks.append(min(tot * rate, cap))
    mario = sum(ticks)

    buff = withe.total - alone.total
    contrib = er.total + mario + buff
    heal_ratio = F("Buff_Player_Eri044_E_RecoverHPInstant") + F(f"Ellie_Q_TeamHeal_Tier{tier_i + 1}_Show")
    hb = es.heal_bonus + (F("Buff_Ellie044_Level2_HealUp") if 2 in awk else 0.0)
    notes.append(f"Cheers tingkat {['0–39', '40–79', '80–119', '120'][tier_i]}: Marionette Ratio {rate * 100:g}%, "
                 f"batas {cap:,.0f} per penghitungan.")
    return SimpleNamespace(
        dps=contrib / L, total=contrib, duration=L, contrib_total=contrib,
        team_total=withe.total + er.total + mario, nitsa_alone=alone.total,
        parts={"ellie": er.total, "marionette": mario, "buff": buff},
        marionette_ticks=ticks, heal_per_cycle=heal_ratio * ellie_hp * (1 + hb), ellie_hp=ellie_hp,
        by_name={**{k: v for k, v in er.by_name.items()}, "Marionette (Puppet Theater)": mario, "Buff ke Nitsa": buff},
        notes=notes + anotes + tnotes)
