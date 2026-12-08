# -*- coding: utf-8 -*-
"""Build EN import batches from scraped Textile races + inventory status."""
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
scraped = json.loads((ROOT / "scraped-new-races.json").read_text(encoding="utf-8"))
invent = json.loads((ROOT / "inventario-racas-150.json").read_text(encoding="utf-8"))
mapa = json.loads((ROOT / "mapa-final.json").read_text(encoding="utf-8"))

BOOK_ALIAS = mapa.get("alias", {})


def norm_name(s: str) -> str:
    return (
        s.lower()
        .replace("’", "'")
        .replace("doppleganger", "doppelganger")
        .replace("feral gargan", "feral gargun")
        .strip()
    )


def quest_book_name(name: str) -> str:
    return BOOK_ALIAS.get(name, name)


def space_value(n: int) -> int:
    allowed = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
    if n in allowed:
        return n
    # Tiny/Fine -> 0; otherwise nearest lower allowed
    below = [a for a in allowed if a <= n]
    return below[-1] if below else 0


def rewrite_links(text: str, link_map: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        label, path = m.group(1), m.group(2)
        if path in link_map:
            return f'"{label}":{link_map[path]}'
        # try without trailing slash variants
        p = path.rstrip("/")
        if p in link_map:
            return f'"{label}":{link_map[p]}'
        return m.group(0)

    return re.sub(r'"([^"]+)":(/[^"\s]+)', repl, text)


def collect_new_paths(rows: list[dict]) -> set[str]:
    paths: set[str] = set()
    for r in rows:
        for field in ("description", "racial_traits"):
            for m in re.finditer(r'"[^"]+":(/[^"\s]+)', r.get(field) or ""):
                paths.add(m.group(1))
    return paths


def build_link_map(paths: set[str]) -> dict[str, str]:
    # Resolve by legacy pk suffix when possible
    payload = sorted(paths)
    code = f"""
import json, re
from dnd.models import Spell, Feat, Race, Rulebook, CharacterClass, Skill, Item, Monster
paths = {payload!r}
out = {{}}
for path in paths:
    m = re.search(r'/spells/[^/]*?(\\d+)/?$', path) or re.search(r'/spells/.*?-(\\d+)/?$', path)
    if path.startswith('/spells/'):
        mm = re.search(r'(\\d+)/?$', path)
        if mm:
            pk = int(mm.group(1))
            obj = Spell.objects.filter(pk=pk).select_related('rulebook').first()
            if obj:
                out[path] = obj.get_absolute_url()
                continue
    if path.startswith('/feats/'):
        mm = re.search(r'(\\d+)/?$', path)
        if mm:
            pk = int(mm.group(1))
            obj = Feat.objects.filter(pk=pk).select_related('rulebook').first()
            if obj:
                out[path] = obj.get_absolute_url()
                continue
    if path.startswith('/rulebooks/'):
        slug = path.strip('/').split('/',1)[-1]
        # new uses slug without --id
        obj = Rulebook.objects.filter(slug=slug).first()
        if not obj:
            obj = Rulebook.objects.filter(slug__startswith=slug).first()
        if obj:
            out[path] = obj.get_absolute_url()
            continue
    if path.startswith('/classes/'):
        mm = re.search(r'(\\d+)/?$', path)
        if mm:
            obj = CharacterClass.objects.filter(pk=int(mm.group(1))).first()
            if obj:
                out[path] = obj.get_absolute_url()
                continue
    if path.startswith('/skills/'):
        mm = re.search(r'(\\d+)/?$', path)
        if mm:
            obj = Skill.objects.filter(pk=int(mm.group(1))).first()
            if obj:
                out[path] = obj.get_absolute_url()
                continue
print('LINKS=' + json.dumps(out, ensure_ascii=False))
"""
    raw = django(code)
    line = [x for x in raw.splitlines() if x.startswith("LINKS=")][0]
    return json.loads(line[len("LINKS=") :])


def resolve_type(raw: str | None) -> str | None:
    if not raw:
        return None
    type_pk = mapa["type_pk"]
    if raw in type_pk:
        return raw
    # try exact race_type_raw later; prefer null over wrong
    for cand in type_pk:
        if cand.lower().startswith(raw.lower()):
            return cand
    return None


def favored_name(name: str | None) -> str | None:
    if not name:
        return None
    name = name.strip().rstrip(".")
    # common cleanup
    if name.lower() == "any":
        return None
    return name


def main() -> None:
    invent_by_href = {r["href"]: r for r in invent["rows"]}
    rows = [r for r in scraped["rows"] if not r.get("error")]
    paths = collect_new_paths(rows)
    print("unique links", len(paths))
    link_map = build_link_map(paths)
    (ROOT / "link-map.json").write_text(json.dumps(link_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("resolved links", len(link_map))

    # class name resolution for favored
    class_code = r"""
import json
from dnd.models import CharacterClass
print('CLASSES=' + json.dumps(dict(CharacterClass.objects.values_list('name','id')), ensure_ascii=False))
"""
    class_raw = django(class_code)
    classes = json.loads([x for x in class_raw.splitlines() if x.startswith("CLASSES=")][0][len("CLASSES=") :])
    # case-insensitive map
    classes_ci = {k.lower(): k for k in classes}

    by_book: dict[str, list] = defaultdict(list)
    skipped = []
    for r in rows:
        inv = invent_by_href.get(r["href"]) or invent_by_href.get(r["href"].rstrip("/") + "/")
        status = (inv or {}).get("status", "create")
        book = quest_book_name(r["rulebook"])
        book_id = mapa["book_pk"].get(book) or mapa["book_pk"].get(r["rulebook"])
        if not book_id:
            skipped.append({"name": r["name"], "reason": "no book", "book": book})
            continue
        size = r.get("size") or "Medium"
        if size not in mapa["size_pk"]:
            size = "Medium"
        fav = favored_name(r.get("favored"))
        if fav and fav.lower() in classes_ci:
            fav = classes_ci[fav.lower()]
        elif fav and fav not in classes:
            # keep name; publisher will warn/skip relation
            pass

        race_type = resolve_type(r.get("race_type_raw")) or resolve_type(r.get("race_type"))

        # languages that exist
        auto = [n for n in (r.get("automatic_languages") or []) if n in mapa["lang_pk"]]
        bonus = [n for n in (r.get("bonus_languages") or []) if n in mapa["lang_pk"]]

        desc = rewrite_links(r.get("description") or "", link_map)
        traits = rewrite_links(r.get("racial_traits") or "", link_map)

        en = {
            "name": r["name"],
            "source_reference": r.get("source_reference") or f"{book}.",
            "rulebook": book,
            "rulebook_id": book_id,
            "page": r.get("page"),
            "description": desc,
            "racial_traits": traits,
            "combat": r.get("combat") or "",
            "size": size,
            "space": space_value(int(r.get("space") or 5)),
            "reach": space_value(int(r.get("reach") or 5)),
            "level_adjustment": int(r.get("level_adjustment") or 0),
            "natural_armor": r.get("natural_armor"),
            "race_type": race_type,
            "racial_hit_dice_count": None,
            "automatic_languages": auto,
            "bonus_languages": bonus,
            "speed": int(r.get("speed") or 30),
            "speeds": r.get("speeds") or [{"type": "Land", "speed": int(r.get("speed") or 30)}],
            "favored": fav if fav in classes or (fav and fav.lower() in classes_ci) else fav,
            "str": int(r.get("str") or 0),
            "dex": int(r.get("dex") or 0),
            "con": int(r.get("con") or 0),
            "int": int(r.get("int") or 0),
            "wis": int(r.get("wis") or 0),
            "cha": int(r.get("cha") or 0),
            "status": status,
            "href": r["href"],
            "edition": r.get("edition"),
            "quest_match": (inv or {}).get("quest_match"),
        }
        # For diverge-name-match with same book fuzzy, treat as translate-only on existing pk
        if status == "diverge-name-match" and inv and inv.get("fuzzy"):
            # prefer fuzzy entry on same book
            fuzzy = inv["fuzzy"]
            same = [f for f in fuzzy if quest_book_name(f["book"]) == book or f["book"] == book]
            if same:
                en["status"] = "translate-only" if not same[0].get("has_pt") else "already"
                en["quest_match"] = same[0]
                en["name"] = same[0]["name"]  # keep Quest spelling
            else:
                en["status"] = "create"
        by_book[book].append(en)

    batches_dir = ROOT / "faixas"
    batches_dir.mkdir(exist_ok=True)
    index = []
    for book, items in sorted(by_book.items(), key=lambda x: (-len(x[1]), x[0])):
        slug = re.sub(r"[^a-z0-9]+", "-", book.lower()).strip("-")
        folder = batches_dir / slug
        folder.mkdir(exist_ok=True)
        creates = [x for x in items if x["status"] == "create"]
        translates = [x for x in items if x["status"] == "translate-only"]
        already = [x for x in items if x["status"] == "already"]
        payload = {
            "rulebook": book,
            "rulebook_id": items[0]["rulebook_id"],
            "counts": {
                "total": len(items),
                "create": len(creates),
                "translate_only": len(translates),
                "already": len(already),
            },
            "rows": items,
        }
        (folder / "importar-en.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        index.append({"book": book, "slug": slug, **payload["counts"]})
        print(book, payload["counts"])

    (ROOT / "faixas-index.json").write_text(
        json.dumps({"batches": index, "skipped": skipped}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("batches", len(index), "skipped", skipped)


if __name__ == "__main__":
    main()
