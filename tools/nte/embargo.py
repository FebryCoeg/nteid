"""Padanan Python dari nte/embargo-logic.js: menyembunyikan konten leak dari halaman statis dan sitemap
sampai tanggal di nte/data/embargo.json. Setelah tanggalnya lewat, jalankan make_pages.py lagi
(otomatis lewat .github/workflows/nte-embargo.yml)."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

RULES = Path(__file__).resolve().parents[2] / "nte" / "data" / "embargo.json"


def active(now=None):
    now = now or datetime.now(timezone.utc)
    rules = json.loads(RULES.read_text(encoding="utf-8")) if RULES.exists() else []
    on = [r for r in rules if datetime.fromisoformat(r["until"]) > now]
    if not on:
        return None
    return {
        "keys": {str(k) for r in on for k in r.get("keys", [])},
        "names": {n for r in on for n in r.get("names", [])},
        "routes": {"/" + x.strip("/") for r in on for x in r.get("routes", [])},
        "pats": [re.compile(r["idPattern"]) for r in on if r.get("idPattern")],
    }


def hidden(v, E):
    if isinstance(v, str):
        return v in E["keys"]
    if not isinstance(v, dict):
        return False
    if "slug" in v and str(v["slug"]) in E["keys"]:
        return True
    if "id" in v and (str(v["id"]) in E["keys"] or any(p.search(str(v["id"])) for p in E["pats"])):
        return True
    if isinstance(v.get("n"), str) and v["n"] in E["names"]:
        return True
    if isinstance(v.get("char"), str) and v["char"] in E["names"]:
        return True
    if isinstance(v.get("link"), str) and "/" + v["link"].strip("/") in E["routes"]:
        return True
    return False


def scrub(data, E):
    if not E:
        return data
    if isinstance(data, list):
        return [scrub(v, E) for v in data if not hidden(v, E)]
    if isinstance(data, dict):
        return {k: scrub(v, E) for k, v in data.items() if k not in E["keys"]}
    return data
