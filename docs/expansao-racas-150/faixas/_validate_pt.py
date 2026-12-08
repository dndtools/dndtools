# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

base = Path(__file__).resolve().parent


def textile_paths(t: str) -> set[str]:
    found = set()
    # forms: "label":/path   _label_"":/path
    for m in re.finditer(r'(?:"":|"):(/[^\s"<>]+)', t or ""):
        p = m.group(1).rstrip(".,);:")
        found.add(p)
    return found


for slug in ["dragon-magic", "races-of-destiny"]:
    folder = base / slug
    en = json.loads((folder / "importar-en.json").read_text(encoding="utf-8"))
    pt = json.loads((folder / "traducao-pt.json").read_text(encoding="utf-8"))
    amostra = folder / "amostra-revisao.md"
    need = [r for r in en["rows"] if r["status"] in ("create", "translate-only")]
    missing_names = [r["name"] for r in need if r["name"] not in {x["name"] for x in pt["rows"]}]

    en_p: set[str] = set()
    pt_p: set[str] = set()
    for r in need:
        en_p |= textile_paths(r.get("description", "")) | textile_paths(
            r.get("racial_traits", "")
        )
    for r in pt["rows"]:
        pt_p |= textile_paths(r.get("description", "")) | textile_paths(
            r.get("racial_traits", "")
        )

    print("===", slug, "===")
    print("needed", len(need), "translated", len(pt["rows"]), "missing names", missing_names)
    print("amostra", amostra.exists(), "bytes", amostra.stat().st_size)
    print("json bytes", (folder / "traducao-pt.json").stat().st_size)
    print("EN textile links", sorted(en_p))
    print("PT textile links", sorted(pt_p))
    print("missing", sorted(en_p - pt_p))
    print()
