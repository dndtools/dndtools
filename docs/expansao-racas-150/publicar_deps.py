# -*- coding: utf-8 -*-
"""Publish translate-only Feat/Spell deps linked from races. Fill-gaps only."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

ROOT = Path(__file__).resolve().parent

REMOTE = r'''
import json
from django.contrib.auth.models import User
from django.db import transaction
from dnd.editorial import approve, owner, serialize_form, source_digest, translatable_fields, translation_form
from dnd.models import EditorialProposal, Feat, PublishedTranslation, Spell

payload = json.loads(PAYLOAD_JSON)
kind = payload['kind']
Model = Feat if kind == 'Feat' else Spell
rows = payload['rows']
results = []
translated = skipped = failed = 0

with transaction.atomic():
    user = User.objects.get(username='Ronassic', is_active=True, is_superuser=True)
    assert owner(user)
    for row in rows:
        pk = row['pk']
        obj = Model.objects.filter(pk=pk).first()
        if not obj:
            failed += 1
            results.append({'pk': pk, 'name': row.get('name'), 'action': 'missing-en'})
            continue
        if PublishedTranslation.objects.filter(resource=kind, target_pk=pk, locale='pt-br').exists():
            skipped += 1
            results.append({'pk': pk, 'name': obj.name, 'action': 'pt-already'})
            continue
        needed = set(translatable_fields(obj))
        # accept either flat fields or nested
        src = row
        pay = {}
        if 'name_pt' in row or 'description' in row or 'benefit' in row:
            mapping = {
                'name': row.get('name_pt') or row.get('name') or obj.name,
                'description': row.get('description') or '',
                'benefit': row.get('benefit') or '',
                'special': row.get('special') or '',
                'normal': row.get('normal') or '',
                'casting_time': row.get('casting_time') or '',
                'range': row.get('range') or '',
                'target': row.get('target') or '',
                'effect': row.get('effect') or '',
                'area': row.get('area') or '',
                'duration': row.get('duration') or '',
                'saving_throw': row.get('saving_throw') or '',
                'spell_resistance': row.get('spell_resistance') or '',
                'extra_components': row.get('extra_components') or '',
            }
            for k in needed:
                if mapping.get(k):
                    pay[k] = mapping[k]
                elif k == 'name':
                    pay[k] = mapping['name']
        form = translation_form(obj)(pay)
        if not form.is_valid():
            failed += 1
            results.append({'pk': pk, 'name': obj.name, 'action': 'translate-failed', 'errors': form.errors.as_json()})
            continue
        approve(EditorialProposal.objects.create(
            resource=kind, author=user, action='translate',
            payload=serialize_form(form), target_pk=pk,
            source_digest=source_digest(obj, translation=True),
            source_reference=row.get('rulebook') or obj.rulebook.name,
        ), user)
        translated += 1
        results.append({'pk': pk, 'name': obj.name, 'action': 'translated', 'url': obj.get_absolute_url()})

print('RESULT=' + json.dumps({
    'kind': kind,
    'translated': translated,
    'skipped': skipped,
    'failed': failed,
    'results': results,
}, ensure_ascii=False))
'''


def apply_kind(kind: str) -> dict:
    folder = ROOT / ("deps-feats" if kind == "Feat" else "deps-spells")
    data = json.loads((folder / "traducao-pt.json").read_text(encoding="utf-8"))
    # enrich with rulebook from EN import when present
    en_path = folder / "importar-en.json"
    en_by_pk = {}
    if en_path.exists():
        en = json.loads(en_path.read_text(encoding="utf-8"))
        en_by_pk = {r["pk"]: r for r in en.get("rows") or []}
    rows = []
    for r in data["rows"]:
        er = en_by_pk.get(r["pk"]) or {}
        rows.append({**r, "rulebook": er.get("rulebook") or r.get("rulebook")})
    payload = {"kind": kind, "rows": rows}
    remote = REMOTE.replace("PAYLOAD_JSON", repr(json.dumps(payload, ensure_ascii=False)))
    raw = django(remote)
    line = [x for x in raw.splitlines() if x.startswith("RESULT=")]
    assert line, raw[-3000:]
    out = json.loads(line[0][len("RESULT=") :])
    (folder / "apply-result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=("Feat", "Spell", "both"))
    args = p.parse_args()
    if args.kind in ("Feat", "both"):
        print(json.dumps(apply_kind("Feat"), ensure_ascii=False, indent=2)[:2500])
    if args.kind in ("Spell", "both"):
        print(json.dumps(apply_kind("Spell"), ensure_ascii=False, indent=2)[:2500])


if __name__ == "__main__":
    main()
