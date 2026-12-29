"""Profil Nitsa (1078, Psyche, Arc Solid) untuk NTE Lab.

Rasio skill dari stats.json, nilai buff dari DT_NitsaEffectFigure. Waktu aksi = asumsi (lihat ASSUMPTIONS).
"""
from .. import gamedata as G
from ..engine import Effect, Hit

SLUG = "nitsa"
SIGNATURE = "e8-q"
TEAM = {"ally_redirect_support": 3, "ally_support": 1, "boss": True}
# Total stat dari cassette (main + sub + set), di luar stat dasar karakter dan Arc. Disetel supaya panel memenuhi
# syarat minimal build video di builds_curated (ATK 2000, CRIT Rate 60%); CRIT DMG 170% adalah asumsi.
PANEL = {"atk_pct": 0.75, "atk_flat": 200, "cr": 0.31, "cd": 1.20, "dmg": {"psyche": 0.10, "all": 0.18}}
ASSUMPTIONS = [
    "Satu rotasi dari awal pertarungan, ~29 detik: [Induce Fear → Blockade 1-5] → Hyper-Empathy → Fear Form 1-3 → "
    "Check (3 stack) → Blockade 1-5 → Induce Fear → Hyper-Empathy → Fear Form 1-3 → keluar medan → 3 aksi rekan "
    "memicu Flaw in the Mind ×3 → masuk lewat Support (The Final Piece) → Ultimate.",
    "Durasi aksi (detik, perkiraan): Induce Fear 1,0 · Blockade 1-5 3,5 · Hyper-Empathy 1,5 · Fear Form 1-3 2,4 · "
    "Check 1,6 · aksi rekan 2,0 · The Final Piece 1,0 · Ultimate 3,0.",
    "Scattered Thoughts penuh setelah Induce Fear + Blockade 1-5. Ultimate Energy penuh sekali per rotasi.",
    "Cassette: Devil's Blood: Curse 4 keping (Psyche DMG +10%, DMG +18%), total sub/main: ATK +75%, ATK +200, "
    "CRIT Rate +31%, CRIT DMG +120% (panel dengan e8=Q#: ATK ~1900, CRIT 60%/170%, mengikuti syarat minimal build video).",
    "Tim: rekan melakukan 3 Redirect/Support saat Nitsa di luar medan (1 di antaranya Support). Buff dari rekan tidak dihitung.",
    "Musuh: boss Abyss terbaru, satu target. Mental RES = Psyche RES.",
]
NOTES = [
    "Discovered Check (Esper Cycle dari Support) dan Nova dari Double Check bergantung tim, tidak dihitung.",
    "Pasif Nitsa_Passive_PsychicallyAdd/PsycheAdd (per 20 satuan +1,5%/+2%) belum diketahui pemicunya, tidak dihitung.",
    "Level skill di atas 10 (bonus Awakening) diperkirakan dari laju kenaikan Lv9→Lv10.",
    "Nilai sub-stat dihitung per satuan tetap (CRIT Rate +1%, CRIT DMG +2%, ATK +1%, ATK +10, DMG +1%).",
]

F = lambda name, lv=10: G.figure("Nitsa", name, lv)  # noqa: E731


def _r(group, label, lv):
    if lv <= 10:
        return G.ratio(SLUG, group, label, lv)
    a, b = G.ratio(SLUG, group, label, 10), G.ratio(SLUG, group, label, 9)
    return [x * (x / y) ** (lv - 10) if y else x for x, y in zip(a, b)]


def _add(field, v, tag=None, only=None):
    def ap(s, n, h):
        if only and only not in h.tags:
            return
        if tag is None:
            setattr(s, field, getattr(s, field) + v * n)
        else:
            d = getattr(s, field)
            d[tag] = d.get(tag, 0.0) + v * n
    return ap


def build(skill_lv, awk):
    """Rotasi standar. skill_lv: {basic, redirect, ultimate, support}; awk: set nomor Awakening 1..6."""
    awk = set(awk)
    b7, b8 = len(awk) >= 3, len(awk) >= 6       # bonus Awakening 3 dan 6
    lb = skill_lv["basic"] + (1 if b7 else 0)
    lr, lu, ls = skill_lv["redirect"], skill_lv["ultimate"] + (1 if b7 else 0), skill_lv["support"]
    lif = lr + (1 if b7 else 0)
    hits, events, notes = [], [(0.0, "start")], list(NOTES)
    st = {"t": 0.0, "rs": 3 if b7 else 0, "rr": 3 if b7 else 0}

    def ev(name, dt=0.0):
        events.append((st["t"] + dt, name))

    def spread(name, parts, kind, tags, dur, tag_extra=()):
        n = len(parts)
        for i, r in enumerate(parts):
            hits.append(Hit(st["t"] + dur * (i + 0.5) / n, r, kind, tuple(tags) + tuple(tag_extra), name))

    def gain(kind, k=1):
        for _ in range(k):
            if st[kind] < 5:
                st[kind] += 1
                ev("gain_stack")

    def blockade():
        rows = [("Hit ke-1", "psyche"), ("Hit ke-2", "psyche"), ("Hit ke-3", "psyche"), ("Mental DMG Hit ke-3", "mental"),
                ("Hit ke-4", "psyche"), ("Mental DMG Hit ke-4", "mental"), ("Hit ke-5", "psyche"), ("Mental DMG Hit ke-5", "mental")]
        t0 = st["t"]
        for i, (lab, kind) in enumerate(rows):
            r = _r("basic", "Rasio " + lab, lb)
            f = G.esper(SLUG)["rows"]("basic")
            fmt = next(x["f"] for x in f if x["l"] == "Rasio " + lab)
            parts = [r[0]] * int(fmt.split("*")[1]) + r[1:] if "*" in fmt else r
            for p in parts:
                hits.append(Hit(t0 + 3.5 * (i + 0.5) / len(rows), p, kind, ("basic",), "Blockade"))
        st["t"] += 3.5

    def induce_fear():
        spread("Induce Fear", _r("redirect", "Induce Fear", lif), "psyche", ("redirect",), 1.0)
        if b8:
            gain("rr")
        st["t"] += 1.0

    def hyper():
        ev("hyper")
        r = _r("redirect", "Rasio Hyper-Empathy", lr)
        spread("Hyper-Empathy", [r[0], r[0]], "psyche", ("redirect",), 1.5)
        spread("Hyper-Empathy", _r("redirect", "Hyper-Empathy Mental", lr), "mental", ("redirect",), 1.5)
        st["t"] += 1.5

    def fear_form():
        f1 = _r("redirect", "Manifest Fear Form 1", lr)
        spread("Fear Form", [f1[0], f1[0], f1[1]] + _r("redirect", "Manifest Fear Form 2", lr), "psyche", ("redirect",), 2.4)
        spread("Fear Form", _r("redirect", "Form 3 Mental", lr), "mental", ("redirect",), 2.4)
        st["t"] += 2.4

    def check(stacks=3):
        ev("check1"); ev("check2"); ev("check3")
        if 1 in awk:
            ev("a1_check")
        c = _r("redirect", "Rasio Check", lr)
        spread("Check", c, "psyche", ("redirect",), 1.6)
        cm = _r("redirect", "Check Mental", lr)
        spread("Check", [cm[0]] * 5 + cm[1:], "mental", ("redirect",), 1.6)
        per = F("Nitsa_Gskill_Ex_Coef", lr) * (1.5 if 3 in awk else 1.0)
        hits.append(Hit(st["t"] + 1.2, per * stacks, "mental", ("redirect",), "Check (Solid Emotion)"))
        if 3 in awk:
            hits.append(Hit(st["t"] + 1.4, F("Nitsa_star3_Onlyone_Qiantai", lr) * stacks, "mental", ("redirect",), "Check (A3)"))
        gain("rr", stacks)
        st["t"] += 1.6

    def flaw():
        r = _r("redirect", "Flaw in the Mind", lr)[0] * (1.5 if 3 in awk else 1.0)
        hits.append(Hit(st["t"], r, "psyche", ("redirect", "offfield"), "Flaw in the Mind"))
        if 3 in awk:
            hits.append(Hit(st["t"] + 0.1, 0.36 * r, "psyche", ("redirect", "offfield"), "Flaw in the Mind (A3)"))
        ev("flaw", 0.05)
        if 1 in awk:
            ev("a1_flaw", 0.05)
        gain("rs")

    # ---------------------------------------------------------------- rotasi
    if 1 not in awk:            # A1: Scattered Thoughts penuh sejak awal
        induce_fear(); blockade()
    hyper(); fear_form(); check()
    blockade(); induce_fear(); hyper(); fear_form()
    ev("swap_out"); st["t"] += 0.3
    for i in range(TEAM["ally_redirect_support"]):
        st["t"] += 2.0
        ev("ally_redirect")
        flaw()
        if b8 and i < TEAM["ally_support"]:
            gain("rs")
    st["t"] += 0.5
    ev("swap_in")
    spread("The Final Piece", _r("support", "Support Skill", ls), "psyche", ("support",), 1.0)
    if b8:
        gain("rr")
    st["t"] += 1.0
    # Ultimate dengan stack yang terkumpul
    rs, rr = st["rs"], st["rr"]
    ev("ultimate")
    u = _r("ultimate", "Ultimate DMG", lu)
    boost = 1.4 if b7 else 1.0
    spread("Ultimate", [x * boost for x in [u[0]] * 6 + u[1:]], "psyche", ("ultimate",), 3.0)
    lvu = min(lu, 13)
    hits.append(Hit(st["t"] + 2.8, F("Nitsa_Ultraskill_Ex_Hun_Coef", lvu) * rs * boost, "psyche", ("ultimate",), "Ultimate (Reshaped Self)"))
    hits.append(Hit(st["t"] + 2.9, F("Nitsa_Ultraskill_Ex_Xingling_Coef", lvu) * rr * boost, "mental", ("ultimate",), "Ultimate (Renewed Resolve)"))
    st["t"] += 3.0
    notes.append(f"Ultimate dengan Reshaped Self {rs} dan Renewed Resolve {rr} stack.")

    # ---------------------------------------------------------------- efek kit dan Awakening
    eff = [
        Effect("hyper", _add("atk_pct", F("Nitsa_Super_AtkUp")), duration=F("Nitsa_Super_AtkUp_Duration"), name="Double Check ATK"),
        Effect("check1", _add("atk_pct", F("Nitsa_GSkill_AtkUp", lr)), duration=F("Nitsa_GSkill_AtkUp_Duration"), name="Check ATK"),
        Effect("check2", _add("cd", F("Nitsa_GSkill_CritDamage", lr)), duration=F("Nitsa_GSkill_CritDamage_Duration"), name="Check CRIT DMG"),
        Effect("check3", _add("dmg", F("Nitsa_GSkill_DamageUpPsychicallyUp", lr), "mental"),
               duration=F("Nitsa_GSkill_DamageUpPsychicallyUp_Duration"), name="Check Mental DMG"),
        Effect("flaw", _add("dmg", F("Nitsa_Hun_PsycheUp", lr), "psyche"), duration=F("Nitsa_Hun_PsycheUp_Duration"),
               max_stacks=3, name="Flaw Psyche DMG"),
        Effect("always", _add("res_ignore", F("Nitsa_UltraSkill_PsycheUp", lu if lu <= 13 else 13) * rs, "psyche", only="ultimate")),
        Effect("always", _add("res_ignore", F("Nitsa_UltraSkill_PsychicallyUp", lu if lu <= 13 else 13) * rr, "mental", only="ultimate")),
    ]
    if 1 in awk:
        eff += [Effect("a1_check", _add("res_red", -F("Nitsa_Star1_ResistPsychically_Down_3"), "mental"),
                       duration=F("Nitsa_Star1Duration"), name="A1 Mental RES"),
                Effect("a1_flaw", _add("res_red", -F("Nitsa_Star1_ResistPsyche_Down"), "psyche"),
                       duration=F("Nitsa_Star1Duration"), max_stacks=3, name="A1 Psyche RES")]
    if 2 in awk:
        eff.append(Effect("always", _add("cr", F("Nitsa_Star2CritUp"))))
    if 4 in awk:
        eff.append(Effect("gain_stack", _add("dmg", F("Nitsa_Star4_DamageUp"), "all"), duration=F("Nitsa_Star4_Duration"),
                          max_stacks=5, name="A4 DMG"))
    if 6 in awk:
        eff.append(Effect("hyper", _add("atk_pct", F("Nitsa_Star6AtkUp")), duration=30, name="A6 ATK"))
    if b8:
        n = min(5, rs + rr)
        eff.append(Effect("ultimate", _add("cd", F("Nitsa_Star6EX_CritDamage") * n), duration=F("Nitsa_Star6EX_Duration"), name="Bonus 6 CRIT DMG"))
    return hits, events, eff, st["t"], notes
