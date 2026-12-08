# -*- coding: utf-8 -*-
"""Freeze inventory 150 new vs Quest + divergencias.md."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

ROOT = Path(__file__).resolve().parent
GAP = json.loads((ROOT / "races-gap-new-vs-quest.json").read_text(encoding="utf-8"))

SOURCE_BOOKS = {
    "RD": "Races of Destiny",
    "FRCS": "Forgotten Realms Campaign Setting",
    "Rac": "Races of Faerûn",
    "Sto": "Stormwrack",
    "Sa": "Sandstorm",
    "BE": "Book of Exalted Deeds",
    "MM": None,  # depends on edition
    "RW": "Races of the Wild",
    "RS": "Races of Stone",
    "DM": "Dragon Magic",
    "DC": "Dragon Compendium",
    "RDr": "Races of the Dragon",
    "PH": "Player's Handbook v.3.5",
    "MM3": "Monster Manual III",
    "DrU": "Drow of the Underdark",
    "SS": "Savage Species",
    "OA": "Oriental Adventures",
    "BV": "Book of Vile Darkness",
    "RE": "Races of Eberron",
    "Und": "Underdark",
    "MoI": "Magic of Incarnum",
    "ECS": "Eberron Campaign Setting",
    "SK": "Serpent Kingdoms",
}


def resolve_book(source: str, edition: str) -> str:
    if source == "MM":
        if "3.5" in edition:
            return "Monster Manual v.3.5"
        return "Monster Manual"
    name = SOURCE_BOOKS.get(source)
    if name:
        return name
    return f"UNKNOWN:{source}"


def norm(s: str) -> str:
    return (
        s.lower()
        .replace("’", "'")
        .replace("–", "-")
        .replace("—", "-")
        .replace("doppleganger", "doppelganger")
        .replace("feral gargan", "feral gargun")
        .strip()
    )


def quest_rows() -> list[dict]:
    code = r"""
import json
from dnd.models import Race, PublishedTranslation
rows = []
for r in Race.objects.select_related('rulebook', 'rulebook__dnd_edition'):
    tr = PublishedTranslation.objects.filter(resource='Race', target_pk=r.pk, locale='pt-br').first()
    rows.append({
        'id': r.pk,
        'name': r.name,
        'slug': r.slug,
        'book': r.rulebook.name,
        'book_slug': r.rulebook.slug,
        'edition': r.rulebook.dnd_edition.name if r.rulebook.dnd_edition_id else None,
        'has_pt': bool(tr),
        'pt_name': (tr.payload or {}).get('name') if tr else None,
    })
print('QUEST_JSON=' + json.dumps(rows, ensure_ascii=False))
"""
    out = django(code)
    line = [x for x in out.splitlines() if x.startswith("QUEST_JSON=")][0]
    return json.loads(line[len("QUEST_JSON=") :])


def main() -> None:
    new_rows = GAP["new_all"]
    quest = quest_rows()
    q_by_key = {}
    for r in quest:
        q_by_key[(norm(r["name"]), norm(r["book"]))] = r
    q_by_name = defaultdict(list)
    for r in quest:
        q_by_name[norm(r["name"])].append(r)

    statuses = []
    for r in new_rows:
        book = resolve_book(r["source"], r["edition"])
        key = (norm(r["name"]), norm(book))
        existing = q_by_key.get(key)
        fuzzy = None
        if not existing and norm(r["name"]) in q_by_name:
            # same name, possibly spelling/book mismatch
            fuzzy = q_by_name[norm(r["name"])]
        if existing:
            status = "already" if existing.get("has_pt") else "translate-only"
        elif fuzzy:
            status = "diverge-name-match"
        else:
            status = "create"
        statuses.append(
            {
                "name": r["name"],
                "source": r["source"],
                "edition": r["edition"],
                "href": r["href"],
                "book": book,
                "status": status,
                "quest_match": existing,
                "fuzzy": fuzzy,
                "size": r.get("size"),
                "la": r.get("la"),
            }
        )

    by_status = Counter(s["status"] for s in statuses)
    invent = {
        "new_total": len(new_rows),
        "quest_total": len(quest),
        "by_status": dict(by_status),
        "rows": statuses,
        "quest_only": GAP.get("quest_only_vs_new", []),
        "source_book_map": {k: v for k, v in SOURCE_BOOKS.items() if v},
    }
    (ROOT / "inventario-racas-150.json").write_text(
        json.dumps(invent, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    diverge_lines = [
        "# Divergências — raças 150 (new vs Quest)",
        "",
        f"- new total: **{len(new_rows)}**",
        f"- Quest total: **{len(quest)}**",
        f"- status: `{dict(by_status)}`",
        "",
        "## Quest-only (manter)",
        "",
    ]
    for r in invent["quest_only"]:
        diverge_lines.append(f"- {r['name']} — {r['book']} ({r['edition']})")
    diverge_lines += ["", "## Matches por nome com livro/grafia diferente", ""]
    for s in statuses:
        if s["status"] != "diverge-name-match":
            continue
        fuzzy = ", ".join(f"{x['name']} @ {x['book']}" for x in (s["fuzzy"] or []))
        diverge_lines.append(
            f"- new `{s['name']}` ({s['book']}/{s['edition']}) ≈ Quest: {fuzzy}"
        )
    diverge_lines += ["", "## A criar (create)", ""]
    creates = [s for s in statuses if s["status"] == "create"]
    by_book = Counter(s["book"] for s in creates)
    for book, n in sorted(by_book.items(), key=lambda x: (-x[1], x[0])):
        diverge_lines.append(f"- {book}: **{n}**")
    diverge_lines.append("")
    (ROOT / "divergencias.md").write_text("\n".join(diverge_lines) + "\n", encoding="utf-8")
    print(json.dumps({"by_status": dict(by_status), "creates": len(creates), "quest": len(quest)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
