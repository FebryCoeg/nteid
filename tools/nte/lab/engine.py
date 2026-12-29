"""Mesin simulasi berwaktu NTE Lab.

Rotasi = daftar Hit bertanda waktu + daftar kejadian (waktu, nama). Efek dipicu kejadian, punya durasi,
stack, dan cooldown. Damage tiap hit dihitung rata-rata crit dengan rumus di dmgformula.py.
Kejadian pada waktu yang sama diproses sebelum hit; kejadian "hit:<tag>" dipicu setelah damage hit itu.
"""
import copy
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dmgformula as F  # noqa: E402


@dataclass
class Stats:
    base_atk: float = 0.0
    atk_pct: float = 0.0
    atk_flat: float = 0.0
    cr: float = 0.05
    cd: float = 0.5
    dmg: dict = field(default_factory=dict)          # tag -> bonus DMG (tag: all, psyche, mental, basic, ...)
    final: float = 0.0
    def_ignore: float = 0.0
    def_red: float = 0.0
    res_ignore: dict = field(default_factory=dict)   # jenis (psyche/mental) -> pecahan
    res_red: dict = field(default_factory=dict)
    ratio_mult: float = 1.0                          # pengali rasio (mis. "rasio +40%")
    base_hp: float = 0.0
    hp_pct: float = 0.0
    hp_flat: float = 0.0
    heal_bonus: float = 0.0

    def atk(self):
        return self.base_atk * (1 + self.atk_pct) + self.atk_flat

    def hp(self):
        return self.base_hp * (1 + self.hp_pct) + self.hp_flat


@dataclass
class Hit:
    t: float
    ratio: float
    kind: str = "psyche"           # "psyche" atau "mental" (Mental DMG mengabaikan DEF)
    tags: tuple = ()
    name: str = ""
    scale: str = "atk"             # "atk" atau "hp" (rasio berbasis Max HP)


@dataclass
class Effect:
    trigger: str                   # "always" atau nama kejadian
    apply: Callable                # apply(stats, stacks, hit) mengubah salinan Stats
    duration: float = 0.0
    max_stacks: int = 1
    cooldown: float = 0.0
    name: str = ""
    reset_on: str = ""             # kejadian yang menghapus semua stack (mis. "swap_out")


@dataclass
class Result:
    total: float
    duration: float
    by_tag: dict
    by_name: dict
    hits: list

    @property
    def dps(self):
        return self.total / self.duration if self.duration else 0.0


def hit_damage(s, h, enemy, char_lv=80):
    bonus = 1 + sum(v for k, v in s.dmg.items() if k == "all" or k == h.kind or k in h.tags)
    if h.kind == "mental":
        deff = 1.0
    else:
        k = 600 + 6 * char_lv
        deff = k / (enemy["def"] * (1 - s.def_red) * (1 - min(s.def_ignore, 1.0)) + k)
    res = enemy["res"].get(h.kind, enemy["res"].get("psyche", 0.0))
    resz = F.res_zone(res, reduction=s.res_red.get(h.kind, 0.0), ignore=s.res_ignore.get(h.kind, 0.0))
    stat = s.hp() if h.scale == "hp" else s.atk()
    return stat * h.ratio * s.ratio_mult * bonus * F.crit_mult(s.cr, s.cd) * deff * resz * (1 + s.final)


def simulate(hits, events, effects, base, enemy, char_lv=80, duration=None):
    stacks = {}     # index efek -> list waktu habis per stack
    last = {}       # index efek -> waktu picu terakhir

    def fire(name, t):
        for i, e in enumerate(effects):
            if e.reset_on and e.reset_on == name:
                stacks[i] = []
            if e.trigger != name:
                continue
            if i in last and t - last[i] < e.cooldown - 1e-9:
                continue
            last[i] = t
            live = [x for x in stacks.get(i, []) if x > t]
            live.append(t + e.duration)
            if len(live) > e.max_stacks:
                live = [t + e.duration] * e.max_stacks  # stack penuh: durasi disegarkan
            else:
                live = [t + e.duration] * len(live)     # stack baru menyegarkan seluruh grup
            stacks[i] = live

    timeline = sorted([(t, 0, n) for t, n in events] + [(h.t, 1, h) for h in hits], key=lambda x: (x[0], x[1]))
    total, by_tag, by_name, out = 0.0, {}, {}, []
    for t, kind, x in timeline:
        if kind == 0:
            fire(x, t)
            continue
        s = copy.deepcopy(base)
        for i, e in enumerate(effects):
            if e.trigger == "always":
                e.apply(s, 1, x)
            else:
                n = sum(1 for end in stacks.get(i, []) if end > t)
                if n:
                    e.apply(s, n, x)
        d = hit_damage(s, x, enemy, char_lv)
        total += d
        tag = x.tags[0] if x.tags else "lain"
        by_tag[tag] = by_tag.get(tag, 0.0) + d
        by_name[x.name or tag] = by_name.get(x.name or tag, 0.0) + d
        out.append((x, d))
        for tg in (x.kind,) + tuple(x.tags):
            fire("hit:" + tg, t)
    if duration is None:
        duration = max([h.t for h in hits] + [t for t, _ in events] + [0.0])
    return Result(total, duration, by_tag, by_name, out)
