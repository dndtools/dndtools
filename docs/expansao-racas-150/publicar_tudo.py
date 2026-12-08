# -*- coding: utf-8 -*-
"""Publish all race batches then feat/spell deps. Production fill-gaps only."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from publicar_racas import apply_batch, verify  # noqa: E402
from publicar_deps import apply_kind  # noqa: E402


def main() -> None:
    idx = json.loads((ROOT / "faixas-index.json").read_text(encoding="utf-8"))
    # smaller books first for faster fail
    batches = sorted(idx["batches"], key=lambda b: b["total"])
    summary = {"races": [], "feats": None, "spells": None, "verify_before": None, "verify_after": None}
    summary["verify_before"] = verify()
    for b in batches:
        slug = b["slug"]
        print("APPLY", slug, flush=True)
        try:
            data = apply_batch(slug)
            summary["races"].append(
                {
                    "slug": slug,
                    "created": data.get("created"),
                    "translated": data.get("translated"),
                    "skipped_existing_en": data.get("skipped_existing_en"),
                    "failed": [
                        r
                        for r in data.get("results") or []
                        if str(r.get("action", "")).endswith("failed")
                    ],
                }
            )
            print(
                " ",
                data.get("created"),
                "created,",
                data.get("translated"),
                "translated,",
                len(summary["races"][-1]["failed"]),
                "failed",
                flush=True,
            )
        except Exception as e:
            summary["races"].append({"slug": slug, "error": str(e)[:500]})
            print(" ERROR", e, flush=True)
            break
    print("APPLY feats", flush=True)
    summary["feats"] = apply_kind("Feat")
    print(" feats", summary["feats"].get("translated"), "translated", summary["feats"].get("failed"), "failed", flush=True)
    print("APPLY spells", flush=True)
    summary["spells"] = apply_kind("Spell")
    print(" spells", summary["spells"].get("translated"), "translated", summary["spells"].get("failed"), "failed", flush=True)
    summary["verify_after"] = verify()
    out = ROOT / "publish-all-result.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("WROTE", out, flush=True)
    print(
        "VERIFY",
        summary["verify_before"].get("total"),
        "->",
        summary["verify_after"].get("total"),
        "pt",
        summary["verify_before"].get("pt"),
        "->",
        summary["verify_after"].get("pt"),
        flush=True,
    )


if __name__ == "__main__":
    # gate: require explicit flag via argv
    if "--i-reviewed-locally" not in sys.argv:
        raise SystemExit("Recusa: passe --i-reviewed-locally")
    main()
