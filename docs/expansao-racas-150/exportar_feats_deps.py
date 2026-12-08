# -*- coding: utf-8 -*-
"""Export EN text for race-linked feats that lack PT. Local only."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

ROOT = Path(__file__).resolve().parent
inv = json.loads((ROOT / "deps-feats-inventory.json").read_text(encoding="utf-8"))

need = []
seen = set()
for row in inv["feats"]:
    if row["status"] != "translate-only":
        continue
    q = row.get("quest") or {}
    pk = q.get("id") or row.get("pk_guess")
    if not pk or pk in seen:
        continue
    seen.add(pk)
    need.append(pk)

code = f"""
import json
from dnd.editorial import translatable_fields
from dnd.models import Feat, PublishedTranslation, TextFeatPrerequisite

pks = {need!r}
rows = []
for f in Feat.objects.filter(pk__in=pks).select_related('rulebook').prefetch_related('feat_categories'):
    fields = list(translatable_fields(f))
    payload = {{k: getattr(f, k) or '' for k in fields}}
    cats = list(f.feat_categories.values_list('name', flat=True))
    prereq_text = []
    for t in TextFeatPrerequisite.objects.filter(feat=f):
        has_pt = PublishedTranslation.objects.filter(
            resource='TextFeatPrerequisite', target_pk=t.pk, locale='pt-br'
        ).exists()
        prereq_text.append({{'pk': t.pk, 'text': t.text, 'has_pt': has_pt}})
    rows.append({{
        'pk': f.pk,
        'name': f.name,
        'slug': f.slug,
        'rulebook': f.rulebook.name,
        'rulebook_id': f.rulebook_id,
        'page': f.page,
        'url': f.get_absolute_url(),
        'categories': cats,
        'translatable_fields': fields,
        'en': payload,
        'text_prerequisites': prereq_text,
        'races': [],
    }})
print('EXPORT=' + json.dumps(rows, ensure_ascii=False))
"""
raw = django(code)
line = [x for x in raw.splitlines() if x.startswith("EXPORT=")][0]
rows = json.loads(line[len("EXPORT=") :])

# attach race refs from inventory
by_pk = {}
for feat in inv["feats"]:
    q = feat.get("quest") or {}
    pk = q.get("id") or feat.get("pk_guess")
    if not pk:
        continue
    by_pk.setdefault(pk, {"races": set(), "labels": set(), "paths": set()})
    by_pk[pk]["races"].update(feat.get("races") or [])
    by_pk[pk]["labels"].update(feat.get("labels") or [])
    by_pk[pk]["paths"].add(feat["path"])

for r in rows:
    meta = by_pk.get(r["pk"], {})
    r["races"] = sorted(meta.get("races") or [])
    r["labels"] = sorted(meta.get("labels") or [])
    r["source_paths"] = sorted(meta.get("paths") or [])

out_dir = ROOT / "deps-feats"
out_dir.mkdir(exist_ok=True)
(out_dir / "importar-en.json").write_text(
    json.dumps(
        {
            "kind": "Feat",
            "mode": "translate-only",
            "count": len(rows),
            "note": "Feats linked from the 150 races; EN already on Quest; local PT pending review",
            "rows": rows,
        },
        ensure_ascii=False,
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)
print(json.dumps({"exported": len(rows), "pks": [r["pk"] for r in rows]}, ensure_ascii=False))
