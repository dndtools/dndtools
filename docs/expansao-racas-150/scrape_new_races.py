# -*- coding: utf-8 -*-
"""Scrape all 150 race detail pages from new.dndtools.org into Textile JSON."""
from __future__ import annotations

import json
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from html_to_textile import html_fragment_to_textile

ROOT = Path(__file__).resolve().parent
GAP = json.loads((ROOT / "races-gap-new-vs-quest.json").read_text(encoding="utf-8"))
UA = {"User-Agent": "Mozilla/5.0 (compatible; dndtools-quest-import/1.0)"}

SOURCE_BOOKS = {
    "RD": "Races of Destiny",
    "FRCS": "Forgotten Realms Campaign Setting",
    "Rac": "Races of Faerûn",
    "Sto": "Stormwrack",
    "Sa": "Sandstorm",
    "BE": "Book of Exalted Deeds",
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

ABILITY_RE = re.compile(
    r"([+-]\d+)\s+(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)"
    r"|"
    r"(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)\s+([+-]\d+)",
    re.I,
)
SPEED_RE = re.compile(r"(Land|Fly|Swim|Climb|Burrow)\s+(\d+)\s*ft\.?", re.I)
PAGE_RE = re.compile(r",\s*p\.\s*(\d+)", re.I)
FAVORED_RE = re.compile(r"Favored Class[:\s]*([A-Za-z][A-Za-z '\-]*)", re.I)
NAT_ARMOR_RE = re.compile(r"\+(\d+)\s+natural armor", re.I)
H2_RE = re.compile(r"<h2[^>]*>\s*(Racial Traits|Description)\s*</h2>", re.I)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read().decode("utf-8", "replace")


def section_html(html: str, heading: str) -> str:
    matches = list(H2_RE.finditer(html))
    for i, m in enumerate(matches):
        if m.group(1).lower() != heading.lower():
            continue
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(html)
        return html[start:end]
    # fallback explicit
    pat = re.compile(
        rf"<h2[^>]*>\s*{re.escape(heading)}\s*</h2>(.*?)(?:<h2\b|$)",
        re.I | re.S,
    )
    m = pat.search(html)
    return m.group(1) if m else ""


def dl_value(html: str, label: str) -> str:
    m = re.search(
        rf">{re.escape(label)}\s*</[^>]+>\s*<[^>]+>([^<]+)",
        html,
        re.I | re.S,
    )
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    return ""


def resolve_book(source: str, edition: str) -> str:
    if source == "MM":
        return "Monster Manual v.3.5" if "3.5" in edition else "Monster Manual"
    return SOURCE_BOOKS.get(source, f"UNKNOWN:{source}")


def parse_abilities(traits_plain: str) -> dict[str, int]:
    stats = {"str": 0, "dex": 0, "con": 0, "int": 0, "wis": 0, "cha": 0}
    key = {
        "strength": "str",
        "dexterity": "dex",
        "constitution": "con",
        "intelligence": "int",
        "wisdom": "wis",
        "charisma": "cha",
    }
    # Prefer early bullet lines
    head = "\n".join(traits_plain.splitlines()[:8])
    for m in ABILITY_RE.finditer(head):
        if m.group(1) and m.group(2):
            stats[key[m.group(2).lower()]] = int(m.group(1))
        elif m.group(3) and m.group(4):
            stats[key[m.group(3).lower()]] = int(m.group(4))
    return stats


def plain(textile: str) -> str:
    t = re.sub(r'"([^"]+)":[^\s]+', r"\1", textile)
    t = t.replace("*", "").replace("_", "")
    return t


def parse_detail(meta: dict, html: str) -> dict:
    traits_raw = section_html(html, "Racial Traits")
    desc_raw = section_html(html, "Description")
    racial_traits = html_fragment_to_textile(traits_raw)
    description = html_fragment_to_textile(desc_raw)
    traits_plain = plain(racial_traits)

    # Source line from near title
    source_line = ""
    m = re.search(
        r"<h1[^>]*>.*?</h1>.*?([A-Za-z][^<\n]{2,90},\s*p\.\s*\d+)",
        html,
        re.I | re.S,
    )
    if m:
        source_line = re.sub(r"<[^>]+>", "", m.group(1))
        source_line = re.sub(r"\s+", " ", source_line).strip()

    page_m = PAGE_RE.search(source_line or "")
    page = int(page_m.group(1)) if page_m else None

    size = dl_value(html, "Size") or meta.get("size") or "Medium"
    size_norm = size.split()[0] if size else "Medium"
    race_type = dl_value(html, "Type")
    race_type_name = re.split(r"\s*\(", race_type, maxsplit=1)[0].strip() if race_type else None

    la_raw = dl_value(html, "Level Adjustment") or meta.get("la") or "0"
    la_m = re.search(r"-?\d+", str(la_raw).replace("+", ""))
    level_adjustment = int(la_m.group(0)) if la_m else 0

    langs = dl_value(html, "Languages")
    speed_block = dl_value(html, "Speed")
    speeds = []
    for sm in SPEED_RE.finditer(speed_block or html[:2000]):
        speeds.append({"type": sm.group(1).title(), "speed": int(sm.group(2))})
    if not speeds:
        speeds = [{"type": "Land", "speed": 30}]

    favored = None
    fm = FAVORED_RE.search(traits_plain)
    if fm:
        favored = fm.group(1).strip().rstrip(".")

    auto = []
    bonus = []
    am = re.search(
        r"Automatic Languages?:\s*(.+?)(?:\.|Bonus Languages?:)",
        traits_plain,
        re.I | re.S,
    )
    if am:
        auto = [x.strip() for x in re.split(r",| and ", am.group(1)) if x.strip()]
    bm = re.search(r"Bonus Languages?:\s*(.+?)(?:\.|$)", traits_plain, re.I | re.S)
    if bm:
        bonus_raw = re.split(r"\.\s+[A-Z]", bm.group(1))[0]
        bonus = [
            x.strip()
            for x in re.split(r",| and ", bonus_raw)
            if x.strip() and len(x.strip()) < 40
        ]
    if not auto and langs:
        auto = [x.strip() for x in re.split(r",| and ", langs) if x.strip()]

    nat = NAT_ARMOR_RE.search(traits_plain)
    natural_armor = int(nat.group(1)) if nat else None
    stats = parse_abilities(traits_plain)

    space_reach = {
        "Fine": (1, 0),
        "Diminutive": (1, 0),
        "Tiny": (2, 0),
        "Small": (5, 5),
        "Medium": (5, 5),
        "Large": (10, 10),
        "Huge": (15, 15),
        "Gargantuan": (20, 20),
        "Colossal": (30, 30),
    }
    space, reach = space_reach.get(size_norm, (5, 5))
    book = resolve_book(meta["source"], meta["edition"])

    return {
        "name": meta["name"],
        "href": meta["href"],
        "source_abbr": meta["source"],
        "edition": meta["edition"],
        "rulebook": book,
        "source_line": source_line,
        "page": page,
        "size": size_norm,
        "race_type_raw": race_type,
        "race_type": race_type_name,
        "level_adjustment": level_adjustment,
        "speeds": speeds,
        "speed": next((s["speed"] for s in speeds if s["type"] == "Land"), speeds[0]["speed"]),
        "languages_line": langs,
        "automatic_languages": auto,
        "bonus_languages": bonus,
        "favored": favored,
        "natural_armor": natural_armor,
        "space": int(space),
        "reach": int(reach),
        "description": description,
        "racial_traits": racial_traits,
        "combat": "",
        "description_html_links": len(re.findall(r'"[^"]+":/', description)),
        "racial_traits_html_links": len(re.findall(r'"[^"]+":/', racial_traits)),
        "has_bold": ("*" in racial_traits) or ("*" in description),
        "has_italic": ("_" in racial_traits) or ("_" in description),
        "has_list": bool(re.search(r"(?m)^\*+ ", racial_traits)),
        **stats,
        "source_reference": source_line or f"{book}.",
    }


def scrape_one(meta: dict) -> dict:
    href = meta["href"]
    if not href.startswith("http"):
        href = "https://new.dndtools.org" + href
    last_err = None
    for attempt in range(3):
        try:
            return parse_detail(meta, fetch(href))
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(1.2 * (attempt + 1))
    return {"name": meta["name"], "href": meta["href"], "error": str(last_err)}


def main() -> None:
    # quick self-check converter on known fragment shape
    sample = (
        '<p><em>Note: a <strong>template</strong></em></p><ul>'
        '<li>+2 Constitution.</li>'
        '<li><em>Poison kiss (Ex)</em>: text <a href="/feats/alertness-56">Alertness</a>.</li>'
        "</ul>"
    )
    tx = html_fragment_to_textile(sample)
    assert "_Note: a *template*_" in tx or ("_Note:" in tx and "*template*" in tx), tx
    assert "* +2 Constitution." in tx or tx.startswith("* +2") or "\n* +2" in tx, tx
    assert '"Alertness":/feats/alertness-56' in tx, tx

    metas = GAP["new_all"]
    assert len(metas) == 150, len(metas)
    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(scrape_one, m): m for m in metas}
        for i, fut in enumerate(as_completed(futs), 1):
            row = fut.result()
            results.append(row)
            if i % 25 == 0 or row.get("error"):
                print(i, row.get("name"), "ERR" if row.get("error") else "ok")
    results.sort(key=lambda r: (r.get("name") or "", r.get("href") or ""))
    errors = [r for r in results if r.get("error")]
    fmt_ok = sum(1 for r in results if r.get("has_list") or r.get("has_bold") or r.get("has_italic"))
    out = {
        "total": len(results),
        "errors": len(errors),
        "error_rows": errors,
        "formatted_rows": fmt_ok,
        "rows": results,
    }
    path = ROOT / "scraped-new-races.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # dump one showcase
    tainted = next((r for r in results if "Tainted One" in r.get("name", "") and r.get("source_abbr") == "SK"), None)
    if tainted:
        (ROOT / "sample-tainted-one-textile.txt").write_text(
            tainted["racial_traits"] + "\n\n---\n\n" + tainted["description"][:1200],
            encoding="utf-8",
        )
    print("wrote", path, "errors", len(errors), "formatted", fmt_ok)


if __name__ == "__main__":
    main()
