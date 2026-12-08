# -*- coding: utf-8 -*-
"""Continue publishing remaining race batches after partial run."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from publicar_racas import apply_batch, verify

DONE = {
    "book-of-exalted-deeds",
    "drow-of-the-underdark",
    "eberron-campaign-setting",
    "magic-of-incarnum",
    "races-of-eberron",
    "underdark",
    "book-of-vile-darkness",
    "monster-manual-iii",
}


def main() -> None:
    idx = json.loads((ROOT / "faixas-index.json").read_text(encoding="utf-8"))
    pending = [b for b in sorted(idx["batches"], key=lambda x: x["total"]) if b["slug"] not in DONE]
    summary = {"before": verify(), "races": []}
    for b in pending:
        slug = b["slug"]
        print("APPLY", slug, flush=True)
        try:
            data = apply_batch(slug)
            fails = [r for r in data.get("results") or [] if str(r.get("action", "")).endswith("failed")]
            summary["races"].append(
                {
                    "slug": slug,
                    "created": data.get("created"),
                    "translated": data.get("translated"),
                    "skipped_existing_en": data.get("skipped_existing_en"),
                    "failed": fails,
                }
            )
            print(
                f"  created={data.get('created')} translated={data.get('translated')} failed={len(fails)}",
                flush=True,
            )
            if fails:
                print("  FAIL sample", fails[:2], flush=True)
        except Exception as e:
            summary["races"].append({"slug": slug, "error": str(e)[:800]})
            print(" ERROR", str(e)[:500], flush=True)
            # continue other books
            continue
    summary["after"] = verify()
    (ROOT / "publish-races-restante-result.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        "VERIFY",
        summary["before"].get("total"),
        "->",
        summary["after"].get("total"),
        "pt",
        summary["before"].get("pt"),
        "->",
        summary["after"].get("pt"),
        flush=True,
    )


if __name__ == "__main__":
    main()
