# -*- coding: utf-8 -*-
"""Enrich traducao-pt.json with special/normal and write report. Local only."""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
FAILED = BASE / "failed-en-extra.json"
PT_PATH = BASE / "traducao-pt.json"
MD_PATH = BASE / "traducao-pt-extra-fields.md"


def main() -> None:
    failed = json.loads(FAILED.read_text(encoding="utf-8"))
    pt = json.loads(PT_PATH.read_text(encoding="utf-8"))
    pt_by_pk = {r["pk"]: r for r in pt["rows"]}

    assert len(pt["rows"]) == 49, len(pt["rows"])

    report: list[dict] = []
    for item in failed:
        pk = item["pk"]
        row = pt_by_pk[pk]
        got: list[str] = []
        for key in ("special", "normal"):
            en_val = item["en"].get(key)
            if not en_val or not str(en_val).strip():
                continue
            pt_val = row.get(key)
            if not pt_val or not str(pt_val).strip():
                raise SystemExit(f"missing PT {key} for pk={pk}")
            got.append(key)
        report.append(
            {
                "pk": pk,
                "name": row["name"],
                "name_pt": row["name_pt"],
                "fields": got,
            }
        )

    out = {
        "kind": pt.get("kind", "Feat"),
        "mode": pt.get("mode", "translate-only"),
        "count": len(pt["rows"]),
        "rows": pt["rows"],
    }
    PT_PATH.write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    special_n = sum(1 for r in report if "special" in r["fields"])
    normal_n = sum(1 for r in report if "normal" in r["fields"])
    both_n = sum(1 for r in report if set(r["fields"]) == {"special", "normal"})

    lines = [
        "# Feats PT — campos extras `special` / `normal`",
        "",
        "Fonte EN: `failed-en-extra.json`. Atualização local de `traducao-pt.json` (49 linhas).",
        "",
        f"**Linhas enriquecidas:** {len(report)}",
        "",
        "| pk | name | name_pt | campos adicionados |",
        "|---:|---|---|---|",
    ]
    for r in report:
        fields = ", ".join(r["fields"])
        lines.append(f"| {r['pk']} | {r['name']} | {r['name_pt']} | {fields} |")
    lines.extend(
        [
            "",
            "## Contagens",
            "",
            f"- com `special`: {special_n}",
            f"- com `normal`: {normal_n}",
            f"- com ambos: {both_n}",
            f"- total de pks atualizados: {len(report)}",
            "",
            "Sem git/publish.",
            "",
        ]
    )
    MD_PATH.write_text("\n".join(lines), encoding="utf-8")

    print(f"rows_total={out['count']}")
    print(f"rows_updated={len(report)}")
    print(f"wrote {PT_PATH.name}")
    print(f"wrote {MD_PATH.name}")


if __name__ == "__main__":
    main()
