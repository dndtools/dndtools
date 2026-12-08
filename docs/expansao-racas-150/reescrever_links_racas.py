# -*- coding: utf-8 -*-
"""Rewrite race Textile feat/spell/race links to canonical Quest URLs. Local only."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAIXAS = ROOT / "faixas"
LINK_RE = re.compile(r'"([^"]+)":(/[^\s"]+)')


def clean_path(path: str) -> tuple[str, str]:
    """Return (cleaned_path, trailing_punct)."""
    m = re.search(r"([,.:;!?)]+)$", path)
    if m:
        return path[: m.start()], m.group(1)
    return path, ""


def build_maps() -> dict[str, str]:
    """Map various path forms / pk -> quest url."""
    inv = json.loads((ROOT / "deps-feats-inventory.json").read_text(encoding="utf-8"))
    feat_en = json.loads((ROOT / "deps-feats" / "importar-en.json").read_text(encoding="utf-8"))
    by_pk = {}
    for r in feat_en["rows"]:
        by_pk[r["pk"]] = r["url"]
    for r in inv["feats"]:
        q = r.get("quest") or {}
        if q.get("id") and q.get("url"):
            by_pk[q["id"]] = q["url"]
        # already-pt feats also in inventory
        if r.get("status") == "already" and q.get("url"):
            by_pk[q["id"]] = q["url"]

    path_map = {}
    for r in inv["feats"]:
        q = r.get("quest") or {}
        url = q.get("url") or by_pk.get(r.get("pk_guess"))
        if not url:
            continue
        raw = r["path"]
        cleaned, _ = clean_path(raw)
        path_map[cleaned] = url
        path_map[raw] = url
        if r.get("pk_guess"):
            path_map[f"pk:feat:{r['pk_guess']}"] = url
    for pk, url in by_pk.items():
        path_map[f"pk:feat:{pk}"] = url
    return path_map


def rewrite_text(text: str, path_map: dict[str, str]) -> tuple[str, int]:
    if not text:
        return text, 0
    n = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal n
        label, path = m.group(1), m.group(2)
        cleaned, punct = clean_path(path)
        url = path_map.get(cleaned) or path_map.get(path)
        if not url and cleaned.startswith("/feats/"):
            mm = re.search(r"--(\d+)/?$", cleaned) or re.search(r"-(\d+)/?$", cleaned)
            if mm:
                url = path_map.get(f"pk:feat:{int(mm.group(1))}")
        if url:
            n += 1
            return f'"{label}":{url}{punct}'
        return m.group(0)

    return LINK_RE.sub(repl, text), n


def main() -> None:
    path_map = build_maps()
    total = 0
    files = 0
    for path in sorted(FAIXAS.glob("*/importar-en.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = 0
        for row in data.get("rows") or []:
            for field in ("description", "racial_traits", "combat"):
                before = row.get(field) or ""
                after, n = rewrite_text(before, path_map)
                if n:
                    row[field] = after
                    changed += n
        if changed:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            files += 1
            total += changed
        # also PT
        pt_path = path.parent / "traducao-pt.json"
        if pt_path.exists():
            pt = json.loads(pt_path.read_text(encoding="utf-8"))
            pt_changed = 0
            for row in pt.get("rows") or []:
                for field in ("description", "racial_traits", "combat"):
                    before = row.get(field) or ""
                    after, n = rewrite_text(before, path_map)
                    if n:
                        row[field] = after
                        pt_changed += n
            if pt_changed:
                pt_path.write_text(json.dumps(pt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                total += pt_changed
    print(json.dumps({"files_touched": files, "links_rewritten": total, "map_size": len(path_map)}))


if __name__ == "__main__":
    main()
