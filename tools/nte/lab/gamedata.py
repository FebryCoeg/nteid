"""Pemuat data game 1.6.6 untuk NTE Lab: stat Esper/Arc, rasio skill, nilai EffectFigure, dan musuh."""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "nte" / "data"
sys.path.insert(0, str(ROOT / "tools" / "nte"))


@lru_cache(None)
def _json(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def _by_slug(name, slug):
    return next(x for x in _json(name) if x["slug"] == slug)


def esper(slug):
    e = _by_slug("espers", slug)
    st = _json("stats")["espers"][e["id"]]
    return {
        "id": e["id"], "slug": slug, "element": e["element"], "arcType": e["arcType"],
        "atk": lambda lv: st["atk"][lv - 1], "hp": lambda lv: st["hp"][lv - 1], "def_": lambda lv: st["def"][lv - 1],
        "crit": st["crit"], "critDmg": st["critDmg"],
        "rows": lambda group: (st["skills"].get(group) or {}).get("rows") or [],
    }


def ratio(slug, group, label_substr, level=10):
    """Rasio baris pertama yang labelnya memuat label_substr, sebagai pecahan (54% -> 0.54)."""
    for r in esper(slug)["rows"](group):
        if label_substr in r["l"]:
            vals = r["v"][min(level, len(r["v"])) - 1]
            return [round(v / 100, 6) if "%" in r["f"] else v for v in vals]
    raise KeyError(f"{slug}/{group}: tidak ada baris '{label_substr}'")


@lru_cache(None)
def _figures(table):
    import build as B
    return B.table(f"DataTable/Skill/GlobalCharacterData/DT_{table}EffectFigure.json")


def figure(table, name, level=10):
    """Nilai kurva EffectFigure pada level skill (key Time == level); nilai tetap bila kurvanya datar."""
    keys = _figures(table)[name]["Keys"]
    for k in keys:
        if int(k["Time"]) == level:
            return k["Value"]
    return keys[0]["Value"]


def _num(s):
    s = str(s).strip()
    return round(float(s[:-1]) / 100, 6) if s.endswith("%") else float(s)


def arc(slug):
    a = _by_slug("arcs", slug)
    st = _json("stats")["arcs"][slug]
    vals = ((a.get("effect") or {}).get("values")) or []
    return {
        "slug": slug, "name": a["name"], "type": a["type"], "rarity": a["rarity"],
        "atk": lambda lv: st["atk"][lv - 1], "sub": st.get("sub"), "sub_value": lambda lv: st["up"][lv - 1],
        "values": lambda tier: [_num(v) for v in vals[tier - 1]] if vals else [],
        "has_effect": bool(vals),
    }


def arcs_of_type(arc_type):
    return [a["slug"] for a in _json("arcs") if a["type"] == arc_type]


def _abyss_key(k):
    m = re.match(r"(\d+)-(\d+)$", k)
    return (int(m.group(1)), int(m.group(2))) if m else (-1, -1)


def enemy_boss_abyss():
    """Boss Abyss pada musim dan stage tertinggi yang ada di enemies.json."""
    best = None
    for en in _json("enemies"):
        for v in en["variants"]:
            if v.get("kind") != "abyss":
                continue
            for k, s in v["levels"].items():
                key = _abyss_key(k)
                if best is None or key > best[0]:
                    best = (key, en["name"], k, s)
    _, name, k, s = best
    return {"name": name, "level_key": k, "def": s["def"], "res": dict(s["res"]), "hp": s["hp"]}
