# -*- coding: utf-8 -*-
"""Post-pass: D&D 3.5 / Devir game-metric for local PT race batches.

NOT real SI. Brazilian 3.5 uses the battle-grid scale:
  5 ft  = 1,5 m   (1 square)
  30 ft = 9 m     (medium land speed)
  1 ft  = 0,3 m
  1 in  = 2,5 cm
  1 lb  ≈ 0,5 kg  (round Devir table numbers)

Height/weight table example:
  4'10" +2d10, 100 lb. × (2d4) lb.
  → 1,45 m +2d10 × 2,5 cm, 50 kg × (2d4) kg
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAIXAS = ROOT / "faixas"

# Game scale (Devir), not SI
FT_TO_M = 0.3
IN_TO_CM = 2.5
IN_TO_M = 0.025
LB_TO_KG = 0.5


def fmt_m_from_inches(total_inches: int) -> str:
    meters = total_inches * IN_TO_M  # inch→m via 2,5 cm
    # equivalently feet*0.3 + inches*0.025
    if meters < 1.0:
        cm = int(round(meters * 100))
        return f"{cm} cm"
    # two decimals max, comma, trim trailing zeros
    s = f"{meters:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",") + " m"


def fmt_kg(lb: float) -> str:
    kg = lb * LB_TO_KG
    if abs(kg - round(kg)) < 1e-9:
        return f"{int(round(kg))} kg"
    s = f"{kg:.1f}".replace(".", ",")
    return f"{s} kg"


def fmt_dist_ft(n: int) -> str:
    meters = n * FT_TO_M
    if abs(meters - round(meters)) < 1e-9:
        return f"{int(round(meters))} m"
    # 1,5 / 4,5 / 7,5 …
    s = f"{meters:.1f}".replace(".", ",")
    return f"{s} m"


def feet_inches_to_metric(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        feet = int(m.group(1))
        inches = int(m.group(2) or 0)
        return fmt_m_from_inches(feet * 12 + inches)

    return re.sub(
        r"(\d+)\s*['\u2019\u2032]\s*(\d+)\s*[\"\u201d\u2033]?",
        repl,
        text,
    )


def pounds_to_kg(text: str) -> str:
    def repl_base(m: re.Match[str]) -> str:
        return fmt_kg(float(m.group(1)))

    text = re.sub(
        r"\b(\d+(?:\.\d+)?)\s*(?:lb|lbs|pounds?)\.?\b",
        repl_base,
        text,
        flags=re.I,
    )
    text = re.sub(
        r"([x×])\s*(\([^)]+\)|\d+)\s*(?:lb|lbs)\.?",
        lambda m: f"× {m.group(2)} kg",
        text,
        flags=re.I,
    )
    return text


def feet_words_to_m(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        return fmt_dist_ft(int(m.group(1)))

    text = re.sub(r"\b(\d+)\s*ft\.?\b", repl, text, flags=re.I)
    text = re.sub(r"\b(\d+)\s*feet\b", repl, text, flags=re.I)
    text = re.sub(r"\b(\d+)\s*foot\b", repl, text, flags=re.I)
    return text


def fix_height_mods_in_tables(text: str) -> str:
    """Bare +NdN after a metric height → +NdN × 2,5 cm."""
    text = re.sub(
        r"((?:\d+,\d+\s*m|\d+\s*cm))\n(\t*)\+(\d+d\d+)(?!\s*×\s*2,5\s*cm)",
        r"\1\n\2+\3 × 2,5 cm",
        text,
    )
    text = re.sub(
        r"((?:\d+,\d+\s*m|\d+\s*cm))\n\n(\t*)\+(\d+d\d+)(?!\s*×\s*2,5\s*cm)",
        r"\1\n\n\2+\3 × 2,5 cm",
        text,
    )
    return text


def fix_bad_prior_metric(text: str) -> str:
    # SI leftovers from earlier pass: 1,47 m (58*0.0254) → 1,45 m (game)
    # Only rewrite known precise-SI artifacts when paired with table context — skip broad rewrite.
    # × (2d8) × 0,45 kg → × (2d8) kg
    text = re.sub(r"×\s*(\([^)]+\)|\d+)\s*×\s*0,45\s*kg", r"× \1 kg", text, flags=re.I)
    # x 0,45 kg (was ×1 lb with 0.45 factor) → × 1 kg
    text = re.sub(r"[x×]\s*0,45\s*kg", "× 1 kg", text, flags=re.I)
    # 13,5 kg from 30*0.45 → 15 kg if we want 0.5; fix common half-pound artifacts
    # Safer: convert explicit ",5 kg" only when from 0.45*even — skip auto to avoid collateral.
    return text


def convert_text(text: str) -> str:
    if not text:
        return text
    text = feet_inches_to_metric(text)
    text = pounds_to_kg(text)
    text = feet_words_to_m(text)
    text = fix_bad_prior_metric(text)
    text = fix_height_mods_in_tables(text)
    return text


def still_imperial(text: str) -> list[str]:
    hits = []
    for m in re.finditer(
        r"\d+['\u2019\u2032]\s*\d+|lb\.?|\blbs\b|\bpounds?\b|\bfeet\b|\bft\.?\b",
        text,
        re.I,
    ):
        i = m.start()
        # ignore false friends (ranger, balbucio)
        snip = text[max(0, i - 10) : i + 20]
        if re.search(r"ranger|balbuc", snip, re.I):
            continue
        hits.append(snip)
    return hits


def main() -> None:
    report = []
    for path in sorted(FAIXAS.glob("*/traducao-pt.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = 0
        leftovers = []
        for row in data.get("rows") or []:
            for field in ("description", "racial_traits", "combat"):
                before = row.get(field) or ""
                after = convert_text(before)
                if after != before:
                    row[field] = after
                    changed += 1
                leftovers.extend(still_imperial(row.get(field) or ""))
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        report.append(
            {
                "batch": path.parent.name,
                "fields_changed": changed,
                "leftover_samples": leftovers[:5],
            }
        )
    (ROOT / "metrico-pt-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "fields_changed": sum(r["fields_changed"] for r in report),
                "batches_with_leftover": sum(1 for r in report if r["leftover_samples"]),
                "scale": "Devir 5ft=1,5m / 30ft=9m / 1in=2,5cm / 1lb≈0,5kg",
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
