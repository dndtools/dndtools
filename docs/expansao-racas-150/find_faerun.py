# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

print(
    django(
        r"""
import json
from dnd.models import Rulebook, DndEdition
rows = list(Rulebook.objects.filter(name__icontains='faer').values('id','name','slug','dnd_edition__name'))
rows2 = list(Rulebook.objects.filter(slug__icontains='faer').values('id','name','slug','dnd_edition__name'))
eds = list(DndEdition.objects.values('id','name','slug'))
print('RESULT=' + json.dumps({'faer': rows, 'slug': rows2, 'editions': eds}, ensure_ascii=False))
"""
    )
)
