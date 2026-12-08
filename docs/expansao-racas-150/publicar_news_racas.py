# -*- coding: utf-8 -*-
"""Create jovial NewsEntry for the 150-race expansion (EN+PT)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

NEWS = {
    "title_en": "A whole crowd of races just walked into the catalog",
    "title_pt": "Uma multidão de raças acabou de entrar no catálogo",
    "body_en": (
        "The waiting room just got crowded — in a good way. We filled the race gap against "
        "new.dndtools.org with bilingual sheets across Faerûn favorites, Dragon Magic bloodlines, "
        "Stormwrack shores, Sandstorm dunes, and more.\n\n"
        "English stays print-faithful; Brazilian Portuguese follows Devir glossary and game-scale "
        "meters (yes, medium folk still walk at 9 m). Racial feat and spell links from those sheets "
        "were chased down too — so when an Arctic Dwarf points you at "
        "\"Oral History\":/feats/races-of-faerun--23/oral-history--2098/, "
        "\"Survivor\":/feats/players-guide-to-faerun--22/survivor--2855/, or "
        "\"Swarmfighting\":/feats/races-of-faerun--23/swarmfighting--2862/, the doors actually open.\n\n"
        "Start wandering: \"Races of Faerûn\":/races/races-of-faerun--23/, "
        "\"Forgotten Realms Campaign Setting\":/races/forgotten-realms-campaign-setting--19/, "
        "or the full \"race list\":/races/."
    ),
    "body_pt": (
        "A sala de espera encheu — do jeito bom. Fechamos a lacuna de raças em relação ao "
        "new.dndtools.org com fichas bilíngues: queridinhos de Faerûn, linhagens de Dragon Magic, "
        "costas de Stormwrack, dunas de Sandstorm e muito mais.\n\n"
        "O inglês segue o impresso; o português do Brasil vem com glossário Devir e métrica de jogo "
        "(humanoides médios continuam andando 9 m). Também perseguimos os talentos e magias linkados "
        "nessas fichas — então quando um Anão ártico aponta para "
        "\"História Oral\":/pt-br/feats/races-of-faerun--23/oral-history--2098/, "
        "\"Sobrevivente\":/pt-br/feats/players-guide-to-faerun--22/survivor--2855/ ou "
        "\"Combate em Enxame\":/pt-br/feats/races-of-faerun--23/swarmfighting--2862/, a porta abre de verdade.\n\n"
        "Comece a explorar: \"Races of Faerûn\":/pt-br/races/races-of-faerun--23/, "
        "\"Forgotten Realms Campaign Setting\":/pt-br/races/forgotten-realms-campaign-setting--19/ "
        "ou a \"lista de raças\":/pt-br/races/."
    ),
}

REMOTE = r'''
import json
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from dnd.editorial import owner, source_digest, translatable_fields
from dnd.models import NewsEntry, PublishedTranslation
from dnd.utilities import update_html_cache_attributes, remove_special_chars

m = json.loads(PAYLOAD_JSON)
with transaction.atomic():
    user = User.objects.get(username='Ronassic', is_active=True, is_superuser=True)
    assert owner(user)
    entry = NewsEntry(title=m['title_en'], body=m['body_en'], enabled=True)
    entry.body = remove_special_chars(entry.body, strict=True)
    update_html_cache_attributes(entry, 'body')
    entry.save()
    payload = {'title': m['title_pt'], 'body': m['body_pt']}
    assert set(payload) == set(translatable_fields(entry))
    PublishedTranslation.objects.update_or_create(
        resource='NewsEntry', target_pk=entry.pk, locale='pt-br',
        defaults={
            'payload': payload,
            'source_digest': source_digest(entry, translation=True),
            'author': user,
            'reviewer': user,
            'approved_at': timezone.now(),
        },
    )
    print('NEWS=' + json.dumps({'pk': entry.pk, 'title': entry.title, 'url': f'/news/{entry.pk}/'}, ensure_ascii=False))
'''


def main() -> None:
    remote = REMOTE.replace("PAYLOAD_JSON", repr(json.dumps(NEWS, ensure_ascii=False)))
    raw = django(remote)
    line = [x for x in raw.splitlines() if x.startswith("NEWS=")][0]
    data = json.loads(line[len("NEWS=") :])
    Path(__file__).resolve().parent.joinpath("news-racas-result.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
