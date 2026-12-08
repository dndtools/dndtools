# -*- coding: utf-8 -*-
"""Inventory linked deps from race EN batches and check Quest coverage.

Focus: feats referenced by the 150 races (racial feat lists etc.).
Local only — no publish.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

ROOT = Path(__file__).resolve().parent
FAIXAS = ROOT / "faixas"

LINK_RE = re.compile(r'"([^"]+)":(/[^\s"]+)')


def clean_path(path: str) -> str:
    path = path.strip()
    # trailing punctuation leaked from scrape
    path = re.sub(r"[,.:;!?)]+$", "", path)
    return path


def extract_feat_refs() -> dict[str, dict]:
    """path -> {labels, races, pk?}"""
    refs: dict[str, dict] = {}
    for p in FAIXAS.glob("*/importar-en.json"):
        data = json.loads(p.read_text(encoding="utf-8"))
        book = data.get("rulebook")
        for row in data.get("rows") or []:
            if row.get("status") == "already":
                continue
            blob = "\n".join(
                [
                    row.get("description") or "",
                    row.get("racial_traits") or "",
                    row.get("combat") or "",
                ]
            )
            for label, path in LINK_RE.findall(blob):
                path = clean_path(path)
                if not path.startswith("/feats/"):
                    continue
                rec = refs.setdefault(
                    path,
                    {"path": path, "labels": set(), "races": set(), "books": set()},
                )
                rec["labels"].add(label)
                rec["races"].add(f"{row['name']} [{book}]")
                rec["books"].add(book)
    # serialize sets
    out = {}
    for path, rec in refs.items():
        m = re.search(r"(\d+)/?$", path)
        # also /feats/slug-123 or /feats/book--id/slug--123/
        m2 = re.search(r"--(\d+)/?$", path) or re.search(r"-(\d+)/?$", path)
        pk = int(m2.group(1)) if m2 else (int(m.group(1)) if m else None)
        out[path] = {
            "path": path,
            "pk_guess": pk,
            "labels": sorted(rec["labels"]),
            "races": sorted(rec["races"]),
            "books": sorted(rec["books"]),
            "race_count": len(rec["races"]),
        }
    return out


def check_quest(refs: dict) -> dict:
    pks = sorted({r["pk_guess"] for r in refs.values() if r["pk_guess"]})
    names = sorted({lab for r in refs.values() for lab in r["labels"]})
    code = f"""
import json
from dnd.models import Feat, PublishedTranslation
pks = {pks!r}
names = {names!r}
by_pk = {{}}
for f in Feat.objects.filter(pk__in=pks).select_related('rulebook'):
    by_pk[f.pk] = {{
        'id': f.pk,
        'name': f.name,
        'slug': f.slug,
        'rulebook': f.rulebook.name,
        'rulebook_id': f.rulebook_id,
        'url': f.get_absolute_url(),
        'has_pt': PublishedTranslation.objects.filter(resource='Feat', target_pk=f.pk, locale='pt-br').exists(),
        'benefit_len': len(f.benefit or ''),
        'description_len': len(getattr(f, 'description', None) or ''),
    }}
by_name = {{}}
for n in names:
    hits = []
    for f in Feat.objects.filter(name__iexact=n).select_related('rulebook')[:8]:
        hits.append({{
            'id': f.pk,
            'name': f.name,
            'rulebook': f.rulebook.name,
            'url': f.get_absolute_url(),
            'has_pt': PublishedTranslation.objects.filter(resource='Feat', target_pk=f.pk, locale='pt-br').exists(),
        }})
    by_name[n] = hits
print('QUEST=' + json.dumps({{'by_pk': by_pk, 'by_name': by_name}}, ensure_ascii=False))
"""
    raw = django(code)
    line = [x for x in raw.splitlines() if x.startswith("QUEST=")][0]
    return json.loads(line[len("QUEST=") :])


def main() -> None:
    refs = extract_feat_refs()
    quest = check_quest(refs)
    by_pk = {int(k): v for k, v in quest["by_pk"].items()}

    rows = []
    for path, rec in sorted(refs.items(), key=lambda x: (-x[1]["race_count"], x[0])):
        pk = rec["pk_guess"]
        hit = by_pk.get(pk) if pk else None
        # fallback by exact label name if pk miss
        if not hit and rec["labels"]:
            for lab in rec["labels"]:
                hits = quest["by_name"].get(lab) or []
                if len(hits) == 1:
                    hit = hits[0]
                    break
                # prefer same pk_guess book later
        status = "missing-en"
        if hit:
            status = "translate-only" if not hit.get("has_pt") else "already"
        rows.append({**rec, "quest": hit, "status": status})

    summary = {
        "unique_feat_links": len(rows),
        "already_pt": sum(1 for r in rows if r["status"] == "already"),
        "translate_only": sum(1 for r in rows if r["status"] == "translate-only"),
        "missing_en": sum(1 for r in rows if r["status"] == "missing-en"),
    }
    out = {"summary": summary, "feats": rows}
    (ROOT / "deps-feats-inventory.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    md = [
        "# Dependências linkadas — talentos das 150 raças",
        "",
        f"- links únicos: **{summary['unique_feat_links']}**",
        f"- já com PT: **{summary['already_pt']}**",
        f"- EN existe, falta PT: **{summary['translate_only']}**",
        f"- EN ausente no Quest: **{summary['missing_en']}**",
        "",
        "Escopo de completeza local: traduzir/criar esses talentos e reescrever URLs nas fichas.",
        "",
        "## translate-only (amostra)",
        "",
    ]
    for r in [x for x in rows if x["status"] == "translate-only"][:30]:
        q = r.get("quest") or {}
        md.append(
            f"- **{q.get('name') or r['labels'][0]}** (`{q.get('id')}`) — {r['race_count']} raça(s); {q.get('url')}"
        )
    if summary["missing_en"]:
        md.extend(["", "## missing EN", ""])
        for r in [x for x in rows if x["status"] == "missing-en"]:
            md.append(f"- {r['labels']} `{r['path']}` pk={r['pk_guess']} — {r['race_count']} raça(s)")
    (ROOT / "deps-feats-inventory.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
