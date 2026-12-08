# -*- coding: utf-8 -*-
"""Publish race batches fill-gaps-only: never overwrite existing EN Race rows.

LOCAL REVIEW FIRST: do not run `apply` until the user approves after reading
faixas/*/importar-en.json + traducao-pt.json (see REVISAO-LOCAL.md).
No git involvement.

Modes:
  apply <faixa-slug>  — create missing EN + missing PT only (production)
  verify              — count Quest races / coverage vs inventario
  list                — show faixas-index.json
"""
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


def load_batch(slug: str) -> dict:
    folder = ROOT / "faixas" / slug
    en = json.loads((folder / "importar-en.json").read_text(encoding="utf-8"))
    pt_path = folder / "traducao-pt.json"
    pt = json.loads(pt_path.read_text(encoding="utf-8")) if pt_path.exists() else {"rows": []}
    return {"en": en, "pt": pt, "slug": slug, "folder": str(folder)}


REMOTE_APPLY = r'''
import json
from django.contrib.auth.models import User
from django.db import transaction
from dnd.editorial import (
    approve, editable_form, lock_creation_books, owner, serialize_form,
    source_digest, translatable_fields, translation_form,
)
from dnd.models import (
    CharacterClass, EditorialProposal, Language, PublishedTranslation, Race,
    RaceFavoredCharacterClass, RaceSize, RaceSpeed, RaceSpeedType, RaceType, Rulebook,
)
from dnd.utilities import remove_special_chars

payload = json.loads(PAYLOAD_JSON)
en_book = payload['en']
pt_rows = {r['name']: r for r in payload['pt'].get('rows', [])}
book = Rulebook.objects.get(pk=en_book['rulebook_id'])
assert book.name == en_book['rulebook'] or book.name.replace('û','u') == en_book['rulebook'].replace('û','u')

def get_size(name):
    return RaceSize.objects.get(name=name)

def get_type(name):
    if not name:
        return None
    obj = RaceType.objects.filter(name=name).first()
    if obj:
        return obj
    return RaceType.objects.filter(name__istartswith=name.split('(')[0].strip()).first()

def lang_ids(names):
    ids = []
    for n in names or []:
        obj = Language.objects.filter(name=n).first()
        if obj:
            ids.append(obj.pk)
    return ids

def propose(resource, user, action, form, source_reference, target_pk=None, digest=None):
    kwargs = dict(
        resource=resource, author=user, action=action,
        payload=serialize_form(form), source_reference=source_reference,
    )
    if target_pk is not None:
        kwargs['target_pk'] = target_pk
    if digest is not None:
        kwargs['source_digest'] = digest
    return approve(EditorialProposal.objects.create(**kwargs), user)

land = RaceSpeedType.objects.filter(name='Land', extra='').first() or RaceSpeedType.objects.filter(name='Land').first()
results = []
created = translated = skipped_existing = relations = 0

with transaction.atomic():
    user = User.objects.get(username='Ronassic', is_active=True, is_superuser=True)
    assert owner(user)
    lock_creation_books([book.pk])
    for row in en_book['rows']:
        name = row['name']
        existing = Race.objects.filter(name__iexact=name, rulebook=book).first()
        status = row.get('status')
        qm = row.get('quest_match') or {}
        if not existing and qm.get('id'):
            existing = Race.objects.filter(pk=qm['id'], rulebook=book).first()

        if existing:
            skipped_existing += 1
            obj = existing
            # NEVER overwrite EN content
        else:
            if status == 'already':
                results.append({'name': name, 'action': 'skip-already-missing-local'})
                continue
            src_ref = row.get('source_reference') or book.name
            fv = {
                'name': name,
                'page': row.get('page'),
                'str': row.get('str') or 0,
                'dex': row.get('dex') or 0,
                'con': row.get('con') or 0,
                'int': row.get('int') or 0,
                'wis': row.get('wis') or 0,
                'cha': row.get('cha') or 0,
                'level_adjustment': row.get('level_adjustment') or 0,
                'space': row.get('space') or 5,
                'reach': row.get('reach') or 5,
                'natural_armor': row.get('natural_armor'),
                'racial_hit_dice_count': row.get('racial_hit_dice_count'),
                'description': remove_special_chars(row.get('description') or '', strict=True),
                'racial_traits': remove_special_chars(row.get('racial_traits') or '', strict=True),
                'combat': remove_special_chars(row.get('combat') or '', strict=True),
                'rulebook': book.pk,
                'size': get_size(row['size']).pk,
                'race_type': (get_type(row.get('race_type')).pk if row.get('race_type') and get_type(row.get('race_type')) else None),
                'automatic_languages': lang_ids(row.get('automatic_languages')),
                'bonus_languages': lang_ids(row.get('bonus_languages')),
            }
            form = editable_form('Race')(fv)
            if not form.is_valid():
                results.append({'name': name, 'action': 'create-failed', 'errors': form.errors.as_json()})
                continue
            obj = Race.objects.get(pk=propose('Race', user, 'create', form, src_ref).target_pk)
            if land:
                for sp in row.get('speeds') or [{'type': 'Land', 'speed': row.get('speed') or 30}]:
                    st = RaceSpeedType.objects.filter(name=sp.get('type') or 'Land').first() or land
                    if not RaceSpeed.objects.filter(race=obj, type=st).exists():
                        f = editable_form('RaceSpeed')({'race': obj.pk, 'type': st.pk, 'speed': int(sp.get('speed') or 30)})
                        if f.is_valid():
                            propose('RaceSpeed', user, 'create', f, src_ref)
                            relations += 1
            fav = row.get('favored')
            if fav:
                klass = CharacterClass.objects.filter(name__iexact=fav).first()
                if klass and not RaceFavoredCharacterClass.objects.filter(race=obj, character_class=klass).exists():
                    f = editable_form('RaceFavoredCharacterClass')({
                        'race': obj.pk, 'character_class': klass.pk, 'extra': '',
                    })
                    if f.is_valid():
                        propose('RaceFavoredCharacterClass', user, 'create', f, src_ref)
                        relations += 1
            created += 1
            results.append({'name': name, 'pk': obj.pk, 'action': 'created', 'url': obj.get_absolute_url()})

        pt = pt_rows.get(name) or pt_rows.get(obj.name)
        has_pt = PublishedTranslation.objects.filter(resource='Race', target_pk=obj.pk, locale='pt-br').exists()
        if pt and not has_pt:
            needed = set(translatable_fields(obj))
            pay = {
                'name': pt.get('name_pt') or pt.get('name') or obj.name,
                'description': pt.get('description') or '',
                'racial_traits': pt.get('racial_traits') or '',
                'combat': pt.get('combat') or '',
            }
            final = {}
            for k in needed:
                if k == 'name':
                    final[k] = pay.get('name') or obj.name
                elif pay.get(k):
                    final[k] = pay[k]
            form = translation_form(obj)(final)
            if form.is_valid():
                propose(
                    'Race', user, 'translate', form,
                    row.get('source_reference') or book.name,
                    target_pk=obj.pk,
                    digest=source_digest(obj, translation=True),
                )
                translated += 1
                results.append({'name': obj.name, 'pk': obj.pk, 'action': 'translated'})
            else:
                results.append({'name': obj.name, 'pk': obj.pk, 'action': 'translate-failed', 'errors': form.errors.as_json()})
        elif has_pt:
            results.append({'name': obj.name, 'pk': obj.pk, 'action': 'pt-already'})

print('RESULT=' + json.dumps({
    'book': book.name,
    'book_id': book.pk,
    'created': created,
    'translated': translated,
    'skipped_existing_en': skipped_existing,
    'relations': relations,
    'results': results,
}, ensure_ascii=False))
'''


def apply_batch(slug: str) -> dict:
    batch = load_batch(slug)
    payload_json = json.dumps(batch, ensure_ascii=False)
    remote_src = REMOTE_APPLY.replace("PAYLOAD_JSON", repr(payload_json))
    raw = django(remote_src)
    line = [x for x in raw.splitlines() if x.startswith("RESULT=")]
    assert line, raw[-3000:]
    data = json.loads(line[0][len("RESULT=") :])
    out = ROOT / "faixas" / slug / "apply-result.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def verify() -> dict:
    code = r"""
import json
from collections import Counter
from dnd.models import Race, PublishedTranslation
total = Race.objects.count()
pt = PublishedTranslation.objects.filter(resource='Race', locale='pt-br').count()
c = Counter(Race.objects.values_list('rulebook__name', flat=True))
print('VERIFY=' + json.dumps({'total': total, 'pt': pt, 'by_book': dict(c)}, ensure_ascii=False))
"""
    raw = django(code)
    line = [x for x in raw.splitlines() if x.startswith("VERIFY=")][0]
    data = json.loads(line[len("VERIFY=") :])
    (ROOT / "verify-quest-races.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("apply", "verify", "list"))
    p.add_argument("slug", nargs="?")
    p.add_argument(
        "--i-reviewed-locally",
        action="store_true",
        help="Required gate for apply: confirms local review before production write.",
    )
    args = p.parse_args()
    if args.mode == "list":
        idx = json.loads((ROOT / "faixas-index.json").read_text(encoding="utf-8"))
        print(json.dumps(idx, ensure_ascii=False, indent=2))
        return
    if args.mode == "verify":
        print(json.dumps(verify(), ensure_ascii=False, indent=2))
        return
    if args.mode == "apply":
        assert args.slug
        if not args.i_reviewed_locally:
            raise SystemExit(
                "Recusa: revise localmente (REVISAO-LOCAL.md) e rode com --i-reviewed-locally"
            )
        print(json.dumps(apply_batch(args.slug), ensure_ascii=False, indent=2)[:2000])


if __name__ == "__main__":
    main()
