# -*- coding: utf-8 -*-
"""Export EN for spells linked from races that lack PT. Local only."""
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
FAIXAS = ROOT / "faixas"
LINK_RE = re.compile(r'"([^"]+)":(/[^\s"]+)')


def collect_spell_pks() -> dict[int, dict]:
    refs: dict[int, dict] = {}
    for p in FAIXAS.glob("*/importar-en.json"):
        data = json.loads(p.read_text(encoding="utf-8"))
        book = data.get("rulebook")
        for row in data.get("rows") or []:
            if row.get("status") == "already":
                continue
            blob = "\n".join(
                [row.get("description") or "", row.get("racial_traits") or "", row.get("combat") or ""]
            )
            for label, path in LINK_RE.findall(blob):
                path = re.sub(r"[,.:;!?)]+$", "", path)
                if not path.startswith("/spells/"):
                    continue
                m = re.search(r"--(\d+)/?$", path) or re.search(r"-(\d+)/?$", path)
                if not m:
                    continue
                pk = int(m.group(1))
                rec = refs.setdefault(pk, {"pk": pk, "labels": set(), "races": set(), "paths": set()})
                rec["labels"].add(label)
                rec["races"].add(f"{row['name']} [{book}]")
                rec["paths"].add(path)
    return refs


refs = collect_spell_pks()
pks = sorted(refs)
code = f"""
import json
from dnd.editorial import translatable_fields
from dnd.models import Spell, PublishedTranslation
pks = {pks!r}
rows = []
skip = []
for s in Spell.objects.filter(pk__in=pks).select_related('rulebook'):
    if PublishedTranslation.objects.filter(resource='Spell', target_pk=s.pk, locale='pt-br').exists():
        skip.append(s.pk)
        continue
    fields = list(translatable_fields(s))
    payload = {{k: getattr(s, k) or '' for k in fields}}
    rows.append({{
        'pk': s.pk,
        'name': s.name,
        'slug': s.slug,
        'rulebook': s.rulebook.name,
        'rulebook_id': s.rulebook_id,
        'page': s.page,
        'url': s.get_absolute_url(),
        'translatable_fields': fields,
        'en': payload,
    }})
missing = [pk for pk in pks if not Spell.objects.filter(pk=pk).exists()]
print('EXPORT=' + json.dumps({{'rows': rows, 'skip_already_pt': skip, 'missing_en': missing}}, ensure_ascii=False))
"""
raw = django(code)
line = [x for x in raw.splitlines() if x.startswith("EXPORT=")][0]
payload = json.loads(line[len("EXPORT=") :])
for r in payload["rows"]:
    meta = refs[r["pk"]]
    r["labels"] = sorted(meta["labels"])
    r["races"] = sorted(meta["races"])
    r["source_paths"] = sorted(meta["paths"])

out = ROOT / "deps-spells"
out.mkdir(exist_ok=True)
(out / "importar-en.json").write_text(
    json.dumps(
        {
            "kind": "Spell",
            "mode": "translate-only",
            "count": len(payload["rows"]),
            "skip_already_pt": payload["skip_already_pt"],
            "missing_en": payload["missing_en"],
            "rows": payload["rows"],
        },
        ensure_ascii=False,
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)
print(
    json.dumps(
        {
            "exported": len(payload["rows"]),
            "already_pt": len(payload["skip_already_pt"]),
            "missing_en": payload["missing_en"],
        },
        ensure_ascii=False,
    )
)
