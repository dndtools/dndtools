# -*- coding: utf-8 -*-
"""Assemble traducao-pt.json from _pt_dump field files."""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DUMP = BASE / "_pt_dump"
RACES = [
    ("Diabolus", "Diabolus", "00_diabolus"),
    ("Diopsid", "Diopsid", "01_diopsid"),
    ("Dvati", "Dvati", "02_dvati"),
    ("Lupin", "Lupin", "03_lupin"),
    ("Tibbit", "Tibbit", "04_tibbit"),
]


def main() -> None:
    rows = []
    for name, name_pt, prefix in RACES:
        rows.append(
            {
                "name": name,
                "name_pt": name_pt,
                "description": (DUMP / f"{prefix}_description.txt").read_text(encoding="utf-8").strip() + "\n"
                if False
                else (DUMP / f"{prefix}_description.txt").read_text(encoding="utf-8").rstrip() + "\n",
                "racial_traits": (DUMP / f"{prefix}_racial_traits.txt").read_text(encoding="utf-8").rstrip() + "\n",
                "combat": "",
            }
        )
        # normalize: strip trailing newline consistency with other books (no forced trailing \n on empty combat)
        rows[-1]["description"] = (DUMP / f"{prefix}_description.txt").read_text(encoding="utf-8").rstrip("\n")
        rows[-1]["racial_traits"] = (DUMP / f"{prefix}_racial_traits.txt").read_text(encoding="utf-8").rstrip("\n")
    out = {"rulebook": "Dragon Compendium", "rows": rows}
    path = BASE / "traducao-pt.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path} rows={len(rows)}")
    for r in rows:
        print(
            f"  {r['name']}: desc={len(r['description'])} traits={len(r['racial_traits'])}"
        )


if __name__ == "__main__":
    main()
