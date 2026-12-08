# -*- coding: utf-8 -*-
"""Create missing EN Spell 'Teleport without Error' (PHB 3.0) and PT.

3.5 renamed this to Teleport, Greater (pk 2462). We still add the 3.0 entry
so Shade's linked EN is not absent, and rewrite race links to the new Quest URL.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

ROOT = Path(__file__).resolve().parent

DESC_EN = (
    "This spell functions like \"Teleport\":/spells/players-handbook-v35--6/teleport--2461/, "
    "except that there is no range limit and there is no chance you arrive off target. "
    "In addition, you need not have seen the destination, but in that case you must have "
    "at least a reliable description of the place to which you are teleporting. "
    "If you attempt to teleport with insufficient information (or with misleading information), "
    "you disappear and simply reappear in your original location. "
    "Interplanar travel is not possible.\n\n"
    "_3.5 revision note:_ This spell was renamed "
    "\"Teleport, Greater\":/spells/players-handbook-v35--6/teleport-greater--2462/ "
    "in the D&D 3.5 revision."
)

DESC_PT = (
    "Esta Magia funciona como \"Teleporte\":/spells/players-handbook-v35--6/teleport--2461/, "
    "exceto por não haver limite de alcance e nenhuma chance de você chegar fora do alvo. "
    "Além disso, você não precisa ter visto o destino, mas nesse caso precisa ter ao menos "
    "uma descrição confiável do lugar para o qual está se teleportando. "
    "Se tentar se teleportar com informação insuficiente (ou enganosa), você desaparece e "
    "simplesmente reaparece no local original. "
    "Viagem interplanar não é possível.\n\n"
    "_Nota da revisão 3.5:_ Esta Magia foi renomeada para "
    "\"Teleporte Maior\":/spells/players-handbook-v35--6/teleport-greater--2462/ "
    "na revisão D&D 3.5."
)

GREATER_PT = {
    "name": "Teleporte Maior",
    "description": (
        "Esta Magia funciona como \"Teleporte\":/spells/players-handbook-v35--6/teleport--2461/, "
        "exceto por não haver limite de alcance e nenhuma chance de você chegar fora do alvo. "
        "Além disso, você não precisa ter visto o destino, mas nesse caso precisa ter ao menos "
        "uma descrição confiável do lugar para o qual está se teleportando. "
        "Se tentar se teleportar com informação insuficiente (ou enganosa), você desaparece e "
        "simplesmente reaparece no local original. "
        "Viagem interplanar não é possível."
    ),
}

REMOTE = r'''
import json
from django.contrib.auth.models import User
from django.db import transaction
from dnd.editorial import (
    approve, editable_form, lock_creation_books, owner, serialize_form,
    source_digest, translatable_fields, translation_form,
)
from dnd.models import EditorialProposal, PublishedTranslation, Spell, SpellSchool, Rulebook

payload = json.loads(PAYLOAD_JSON)
results = {}

with transaction.atomic():
    user = User.objects.get(username='Ronassic', is_active=True, is_superuser=True)
    assert owner(user)
    book = Rulebook.objects.get(pk=106)  # Player's Handbook 3.0
    lock_creation_books([book.pk, 6])

    existing = Spell.objects.filter(name__iexact='Teleport without Error', rulebook=book).first()
    if existing:
        obj = existing
        results['create'] = {'action': 'already', 'pk': obj.pk, 'url': obj.get_absolute_url()}
    else:
        school = SpellSchool.objects.get(name='Conjuration')
        # sub_school Teleportation if exists as string/id — inspect greater
        greater = Spell.objects.get(pk=2462)
        fv = {
            'name': 'Teleport without Error',
            'page': 265,
            'rulebook': book.pk,
            'school': school.pk,
            'sub_school': greater.sub_school_id,
            'verbal_component': True,
            'somatic_component': True,
            'material_component': False,
            'arcane_focus_component': False,
            'divine_focus_component': False,
            'xp_component': False,
            'meta_breath_component': False,
            'true_name_component': False,
            'corrupt_component': False,
            'casting_time': '1 standard action',
            'range': 'Personal and touch',
            'target': 'You and touched objects or other willing creatures',
            'duration': 'Instantaneous',
            'saving_throw': 'None and Will negates (object)',
            'spell_resistance': 'No and Yes (object)',
            'description': payload['desc_en'],
            'area': '',
            'effect': '',
            'extra_components': '',
        }
        form = editable_form('Spell')(fv)
        if not form.is_valid():
            results['create'] = {'action': 'failed', 'errors': form.errors.as_json()}
        else:
            prop = EditorialProposal.objects.create(
                resource='Spell', author=user, action='create',
                payload=serialize_form(form),
                source_reference="Player's Handbook 3.0, p. 265.",
            )
            obj = Spell.objects.get(pk=approve(prop, user).target_pk)
            results['create'] = {'action': 'created', 'pk': obj.pk, 'url': obj.get_absolute_url()}

    # PT for new spell if missing
    obj = Spell.objects.get(pk=results['create']['pk'])
    if not PublishedTranslation.objects.filter(resource='Spell', target_pk=obj.pk, locale='pt-br').exists():
        needed = set(translatable_fields(obj))
        pay = {'name': 'Teleporte sem Erro', 'description': payload['desc_pt']}
        final = {k: pay[k] for k in needed if k in pay and pay[k]}
        form = translation_form(obj)(final)
        if form.is_valid():
            approve(EditorialProposal.objects.create(
                resource='Spell', author=user, action='translate',
                payload=serialize_form(form), target_pk=obj.pk,
                source_digest=source_digest(obj, translation=True),
                source_reference="Player's Handbook 3.0, p. 265.",
            ), user)
            results['pt_new'] = 'translated'
        else:
            results['pt_new'] = form.errors.as_json()
    else:
        results['pt_new'] = 'already'

    # PT for Greater Teleport 2462
    g = Spell.objects.get(pk=2462)
    if not PublishedTranslation.objects.filter(resource='Spell', target_pk=2462, locale='pt-br').exists():
        needed = set(translatable_fields(g))
        pay = payload['greater_pt']
        final = {k: pay[k] for k in needed if k in pay and pay[k]}
        form = translation_form(g)(final)
        if form.is_valid():
            approve(EditorialProposal.objects.create(
                resource='Spell', author=user, action='translate',
                payload=serialize_form(form), target_pk=2462,
                source_digest=source_digest(g, translation=True),
                source_reference="Player's Handbook v.3.5.",
            ), user)
            results['pt_greater'] = 'translated'
        else:
            results['pt_greater'] = form.errors.as_json()
    else:
        results['pt_greater'] = 'already'

print('RESULT=' + json.dumps(results, ensure_ascii=False))
'''


def rewrite_shade_links(new_url: str) -> int:
    n = 0
    for path in (ROOT / "faixas").glob("*/importar-en.json"):
        for fname in ("importar-en.json", "traducao-pt.json"):
            fp = path.parent / fname
            if not fp.exists():
                continue
            text = fp.read_text(encoding="utf-8")
            text2, c = re.subn(
                r'(/spells/teleport-without-error-5027)',
                new_url.rstrip("/"),
                text,
            )
            # also bare pk leftovers
            text2, c2 = re.subn(r'teleport-without-error-5027', new_url.strip("/").split("/")[-1], text2)
            if text2 != text:
                # safer explicit replace of full textile targets
                pass
            data = json.loads(fp.read_text(encoding="utf-8"))
            changed = False
            for row in data.get("rows") or []:
                if row.get("name") not in ("Shade", "shade"):
                    # still replace any occurrence
                    pass
                for field in ("description", "racial_traits", "combat"):
                    before = row.get(field) or ""
                    after = before.replace(
                        "/spells/teleport-without-error-5027",
                        new_url.rstrip("/") if new_url.startswith("/") else "/" + new_url.strip("/"),
                    )
                    # if already quest-style missing, leave
                    if after != before:
                        row[field] = after
                        changed = True
                        n += 1
            if changed:
                fp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return n


def main() -> None:
    payload = {
        "desc_en": DESC_EN,
        "desc_pt": DESC_PT,
        "greater_pt": GREATER_PT,
    }
    remote = REMOTE.replace("PAYLOAD_JSON", repr(json.dumps(payload, ensure_ascii=False)))
    raw = django(remote)
    line = [x for x in raw.splitlines() if x.startswith("RESULT=")][0]
    data = json.loads(line[len("RESULT=") :])
    (ROOT / "deps-spells" / "teleport-without-error-result.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    url = (data.get("create") or {}).get("url")
    if url:
        rewritten = rewrite_shade_links(url)
        data["links_rewritten"] = rewritten
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
