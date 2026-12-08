# -*- coding: utf-8 -*-
"""Build local-only review index for race batches. No production, no git."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAIXAS = ROOT / "faixas"


def main() -> None:
    idx = json.loads((ROOT / "faixas-index.json").read_text(encoding="utf-8"))
    lines = [
        "# Revisão local — 150 raças (new → Quest)",
        "",
        "Nada foi publicado em produção nem no git. Revise as faixas abaixo; só depois autorizar apply.",
        "",
        "## Saneamento EN já aplicado",
        "",
        "- footers Facebook/copyright removidos",
        "- `source_reference` limpo (`Livro, p. N.`)",
        "- Level Adjustment parseado dos traços quando o campo vinha 0",
        "- restos de `span` limpos (ex.: bariaur)",
        "",
        "## Como revisar",
        "",
        "1. Abra `faixas/<slug>/importar-en.json` (EN sanitizado).",
        "2. Quando existir, abra `traducao-pt.json` e `amostra-revisao.md`.",
        "3. Confira Textile (`*`, `_`, listas, `\"rótulo\":/url`), métrico no PT, glossário.",
        "4. Só depois: `python publicar_racas.py apply <slug>` (ainda não rodar).",
        "",
        "## Faixas",
        "",
        "| Livro | Slug | Total | Create | Traduzir | Already | EN | PT | Amostra |",
        "|---|---|---:|---:|---:|---:|---|---|---|",
    ]
    for b in idx["batches"]:
        slug = b["slug"]
        folder = FAIXAS / slug
        en_ok = (folder / "importar-en.json").exists()
        pt_ok = (folder / "traducao-pt.json").exists()
        am_ok = (folder / "amostra-revisao.md").exists()
        pt_n = ""
        if pt_ok:
            pt = json.loads((folder / "traducao-pt.json").read_text(encoding="utf-8"))
            pt_n = str(len(pt.get("rows") or []))
        lines.append(
            f"| {b['book']} | `{slug}` | {b['total']} | {b['create']} | {b['translate_only']} | {b['already']} | "
            f"{'sim' if en_ok else 'não'} | {'sim (' + pt_n + ')' if pt_ok else 'pendente'} | "
            f"{'sim' if am_ok else '—'} |"
        )
    lines.extend(
        [
            "",
            "## Amostras EN rápidas (após saneamento)",
            "",
        ]
    )
    # dump one short EN sample from Faerun
    faerun = json.loads((FAIXAS / "races-of-faerun" / "importar-en.json").read_text(encoding="utf-8"))
    sample = next(r for r in faerun["rows"] if r["name"] == "Aquatic Elf")
    lines.append(f"### {sample['name']} (EN)")
    lines.append("")
    lines.append(f"- source: `{sample['source_reference']}`")
    lines.append(f"- LA: {sample['level_adjustment']}")
    lines.append("")
    lines.append("```textile")
    lines.append((sample["racial_traits"] or "")[:1200])
    lines.append("```")
    lines.append("")
    out = ROOT / "REVISAO-LOCAL.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
