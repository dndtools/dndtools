# -*- coding: utf-8 -*-
"""Finalize rulebook map with Faerun alias + lookup tables."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
raw = json.loads((ROOT / "rulebook-map.json").read_text(encoding="utf-8"))

# Quest stores the book without circumflex
ALIAS = {
    "Races of Faerûn": "Races of Faerun",
}

# Prefer exact first hit; for Monster Manual keep edition-aware choice from scrape
book_pk = {}
for wanted, hits in raw["hits"].items():
    if not hits:
        continue
    book_pk[wanted] = hits[0]["id"]
    book_pk[hits[0]["name"]] = hits[0]["id"]

# Inject Faerun
book_pk["Races of Faerûn"] = 23
book_pk["Races of Faerun"] = 23

size_pk = {name: pk for pk, name in raw["sizes"]}
type_pk = {name: pk for pk, name in raw["types"]}
# normalize type names
TYPE_ALIAS = {
    "Humanoid": "Humanoid",
    "Monstrous humanoid": "Monstrous humanoid",
    "Monstrous Humanoid": "Monstrous humanoid",
    "Aberration": "Aberration",
    "Construct": "Construct",
    "Dragon": "Dragon",
    "Fey": "Fey",
    "Giant": "Giant",
    "Magical beast": "Magical beast",
    "Outsider": "Outsider",
    "Plant": "Plant",
    "Undead": "Undead",
}

lang_pk = {name: pk for pk, name in raw["langs"]}
speed_land = next(
    (s for s in raw["speed_types"] if s["name"] == "Land" and not s.get("extra")),
    None,
)

out = {
    "book_pk": book_pk,
    "size_pk": size_pk,
    "type_pk": type_pk,
    "type_alias": TYPE_ALIAS,
    "lang_pk": lang_pk,
    "speed_land_pk": speed_land["id"] if speed_land else None,
    "alias": ALIAS,
    "missing_after_alias": [
        b for b in raw.get("missing", []) if ALIAS.get(b, b) not in book_pk and b not in book_pk
    ],
}
(ROOT / "mapa-final.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"books": len(book_pk), "missing": out["missing_after_alias"], "sizes": list(size_pk), "types": list(type_pk)[:15]}, ensure_ascii=False))
