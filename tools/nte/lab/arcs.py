"""Pustaka efek Arc. Nilai dibaca dari arcs.json (values[tier-1]) sesuai urutan {0}, {1}, ... di teks efek.

Kosakata kejadian yang dipakai profil Esper:
  start (masuk pertarungan, t=0), redirect, support, ultimate (aksi pemakai),
  ally_redirect, ally_support, ally_ultimate (aksi rekan), swap_in, swap_out,
  hit:<jenis/tag> (otomatis dari mesin: hit:mental, hit:psyche, hit:basic, ...).
Tag hit: basic, redirect, ultimate, support, offfield (hit saat pemakai di luar medan), arc.

arc_effects(slug, tier, team) -> (efek, catatan, extra_hits(cycle_len, t0) -> list[Hit]).
"""
from . import gamedata
from .engine import Effect, Hit

SUB = {"ATK %": "atk_pct", "CRIT Rate": "cr", "CRIT DMG": "cd", "HP %": "hp_pct"}


def arc_base(slug, lv=80):
    a = gamedata.arc(slug)
    return a["atk"](lv), a["sub"], a["sub_value"](lv)


def apply_sub(s, sub, val):
    """Sub-stat Arc ke Stats. Stat yang tidak memengaruhi damage berbasis ATK diabaikan."""
    f = SUB.get(sub)
    if f:
        setattr(s, f, getattr(s, f) + val)


def _add(field, v, tag=None, only=None, exclude=None):
    """Pembuat fungsi apply. tag: kunci dict (dmg/res_ignore). only/exclude: syarat tag hit."""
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


def _none(cycle_len, t0):
    return []


def arc_effects(slug, tier, team):
    a = gamedata.arc(slug)
    v = a["values"](tier)
    f = MODELS.get(slug)
    if not f:
        note = "efek belum dimodelkan, hanya stat dasar" if a["has_effect"] else "tidak ada teks efek di data, hanya stat dasar"
        return [], [f"{a['name']}: {note}"], _none
    return f(v, team)


def _e8q(v, team):
    return [Effect("always", _add("cr", v[0])),
            Effect("always", _add("dmg", v[1], "mental")),
            Effect("always", _add("dmg", v[2], "psyche")),
            Effect("hit:mental", _add("cd", v[3]), duration=25, name="e8=Q# CRIT DMG")], [], _none


def _marching(v, team):
    stacks = min(3, team.get("ally_redirect_support", 0))
    notes = [f"Marching Beyond Time: Wastetime {stacks} stack dari aksi rekan (asumsi tim)"]
    effs = [Effect("always", _add("atk_pct", v[0])),
            Effect("always", _add("cd", v[1] + v[2] * stacks, only="ultimate"))]
    if stacks >= 3:
        effs.append(Effect("ultimate", _add("def_ignore", v[3]), duration=v[4], name="Marching DEF Ignore"))
    return effs, notes, _none


def _keeper(v, team, interval=1.0):
    effs = [Effect("always", _add("atk_pct", v[0]))]
    if team.get("boss", True):
        effs.append(Effect("always", _add("dmg", v[1], "all")))

    def whisker(cycle_len, t0):
        # 30 detik aktif per cooldown 60 detik: rata-rata separuh waktu, disebar sepanjang siklus
        n = int(cycle_len / interval)
        return [Hit(t0 + i * interval, v[2] * 0.5, "psyche", ("arc",), "Officer Whisker") for i in range(n)]
    return effs, [f"Hethereau's Keeper: Officer Whisker 1 hit tiap {interval:g} detik (asumsi), aktif 50% waktu"], whisker


def _fluff(v, team):
    return [Effect("ultimate", _add("atk_pct", v[0]), duration=v[1], name="Popping Candy")], [], _none


def _blowup(v, team):
    return [Effect("always", _add("dmg", v[3], "psyche", exclude="offfield")),
            Effect("hit:basic", _add("dmg", v[4], "psyche", exclude="offfield"), duration=999, max_stacks=10,
                   cooldown=0.3, reset_on="swap_out", name="Beat King stack")], \
        ["Blow Up the Crowd: buff ATK untuk karakter aktif saat pemakai di luar medan tidak dihitung (untuk rekan)"], _none


def _echoes(v, team):
    return [Effect("always", _add("atk_pct", v[0])),
            Effect("start", _add("def_ignore", v[1] + v[2]), duration=v[3], name="Voicemail DEF Ignore")], \
        ["Echoes on Hold: DEF Ignore hanya dari awal pertarungan (Follow-up Attack tidak ada di rotasi)",
         "Echoes on Hold: penetrasi RES Cosmos tidak berlaku"], _none


def _atk_only(note=""):
    def f(v, team):
        return [Effect("always", _add("atk_pct", v[0]))], ([note] if note else []), _none
    return f


def _first_step(v, team):
    return [Effect("redirect", _add("atk_pct", v[0]), duration=v[1], cooldown=v[2], name="Noros")], [], _none


# ------------------------------------------------------------------ Synthesis
def _hp_only(i, note=""):
    def f(v, team):
        return [Effect("always", _add("hp_pct", v[i]))], ([note] if note else []), _none
    return f


def _flower_box(v, team):
    return [Effect("always", _add("hp_pct", v[0]))], \
        ["Flower Box Theater: Cycle Intensity untuk target yang disembuhkan tidak dihitung"], _none


def _eternal_waltz(v, team):
    return [Effect("always", _add("hp_pct", v[0])),
            Effect("ultimate", _add("dmg", v[1], "mental"), duration=v[2], name="Eternal Waltz")], [], _none


def _whats_desired(v, team):
    return [Effect("redirect", _add("cd", v[1]), duration=v[2], name="What's Desired"),
            Effect("ultimate", _add("cd", v[1]), duration=v[2], name="What's Desired")], \
        ["What's Desired: bonus Lakshana DMG tidak berlaku"], _none


def _time_will_come(v, team):
    return [Effect("always", _add("atk_pct", v[0])), Effect("always", _add("hp_pct", v[2]))], \
        ["A Time Will Come: tim diasumsikan punya 3 Esper Type berbeda"], _none


def _team_flower_box(v, wearer_hp):
    stacks = min(50, int(wearer_hp // 1000))
    return [Effect("heal", _add("dmg", v[1] * stacks, "all"), duration=20, name=f"Flower Box {stacks} stack")], \
        [f"Flower Box Theater: {stacks} stack (Max HP pemakai {wearer_hp:,.0f}) = Universal DMG +{v[1] * stacks * 100:.1f}% untuk yang disembuhkan"]


TEAM_MODELS = {"flower-box-theater": _team_flower_box}


def arc_team_effects(slug, tier, wearer_hp):
    """Efek Arc yang diberikan ke rekan (karakter aktif). Dikembalikan (efek, catatan)."""
    f = TEAM_MODELS.get(slug)
    if not f:
        return [], []
    return f(gamedata.arc(slug)["values"](tier), wearer_hp)


MODELS = {
    "e8-q": _e8q,
    "marching-beyond-time": _marching,
    "hethereau-s-keeper": _keeper,
    "fluff-of-fearlessness": _fluff,
    "blow-up-the-crowd": _blowup,
    "echoes-on-hold": _echoes,
    "day-off": _atk_only("Day Off: Eclipse (Ultimate Energy dari musuh kalah) tidak dihitung"),
    "the-forgotten": _atk_only("The Forgotten: HP di atas 50% diasumsikan"),
    "first-step-to-success": _first_step,
    "flower-box-theater": _flower_box,
    "eternal-waltz": _eternal_waltz,
    "what-s-desired": _whats_desired,
    "a-time-will-come": _time_will_come,
    "umbrella": _hp_only(0, "Umbrella: penguatan perisai tidak dihitung"),
}
MODELLED = set(MODELS)
