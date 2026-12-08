# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent / "faixas"
FOLDERS = [
    "oriental-adventures",
    "player-s-handbook-v-3-5",
    "monster-manual-v-3-5",
    "races-of-stone",
    "dragon-compendium",
    "races-of-the-wild",
    "sandstorm",
]


def main() -> None:
    for slug in FOLDERS:
        en = json.loads((BASE / slug / "importar-en.json").read_text(encoding="utf-8"))
        todo = [r["name"] for r in en["rows"] if r.get("status") in ("create", "translate-only")]
        pt_path = BASE / slug / "traducao-pt.json"
        am_path = BASE / slug / "amostra-revisao.md"
        pt = json.loads(pt_path.read_text(encoding="utf-8"))
        pt_names = [r["name"] for r in pt["rows"]]
        missing = [n for n in todo if n not in pt_names]
        extra = [n for n in pt_names if n not in todo]
        ok_fields = all(
            all(k in r for k in ("name", "name_pt", "description", "racial_traits", "combat"))
            for r in pt["rows"]
        )
        print(
            f"{slug}: EN_todo={len(todo)} PT_rows={len(pt_names)} "
            f"amostra={am_path.exists()} missing={missing} extra={extra} "
            f"fields_ok={ok_fields} rulebook={pt.get('rulebook')!r}"
        )


if __name__ == "__main__":
    main()
