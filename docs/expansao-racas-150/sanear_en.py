# -*- coding: utf-8 -*-
"""Sanitize local EN race batches before review/publish.

Lessons applied:
- strip new.dndtools.org chrome (Facebook / copyright / About Legal)
- fix broken source_reference scraped from title attrs
- parse Level Adjustment from racial_traits when field is 0
- scrub leftover span junk from bad HTML conversion
- never touches production or git
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAIXAS = ROOT / "faixas"

FOOTER_RE = re.compile(
    r'(?:\n\n)?"Facebook":https://www\.facebook\.com/[^\n]*'
    r'(?:\n\nDD 3\.5 reference data\. Content copyright Wizards of the Coast\.)?'
    r'(?:\n\nSpecial thanks to Bradley Lee[^\n]*)?'
    r'(?:\n\n"About\s+Legal":/about[^\n]*)?\s*\Z',
    re.I | re.S,
)
FOOTER_LOOSE = re.compile(
    r'\n*"Facebook":https://www\.facebook\.com/.*\Z',
    re.I | re.S,
)
SRC_TITLE = re.compile(
    r'title="([^"]+)"',
    re.I,
)
SRC_PAGE = re.compile(r",\s*p\.\s*(\d+)\s*$", re.I)
LA_RE = re.compile(
    r"Level Adjustment:\s*\+?(-?\d+)",
    re.I,
)
SPAN_JUNK = re.compile(
    r"</?span[^>]*>|span\s*/span|/span|aspan|span\u00a0|/span",
    re.I,
)
# leftover tokens like "aspan /span" from broken conversion
SPAN_TOKEN = re.compile(r"\b[a-z]*span\b|/span", re.I)


def clean_text(text: str) -> str:
    if not text:
        return ""
    t = FOOTER_RE.sub("", text)
    t = FOOTER_LOOSE.sub("", t)
    t = t.replace("\u00a0", " ")
    # remove obvious span leftovers without nuking words like "spaniel"
    t = re.sub(r"</?span\b[^>]*>", "", t, flags=re.I)
    t = re.sub(r"(?<=\w)span(?=\s|/|\")", "", t)  # "aspan" -> "a", "horsespan" -> "horse"
    t = re.sub(r"/span", "", t, flags=re.I)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def fix_source(row: dict) -> tuple[str, int | None]:
    raw = row.get("source_reference") or ""
    book = row.get("rulebook") or ""
    page = row.get("page")
    m = SRC_TITLE.search(raw)
    if m:
        title = m.group(1).strip().rstrip('"')
        pm = SRC_PAGE.search(title)
        if pm:
            page = int(pm.group(1))
            # drop trailing ", p. N"
            title = SRC_PAGE.sub("", title).strip()
        # title often "Races of Faerûn (Rac), p. 28" already handled
        # prefer clean book name + page
        src = f"{book}, p. {page}." if page else f"{book}."
        return src, page
    if raw.startswith("p class=") or "text-muted" in raw:
        return (f"{book}, p. {page}." if page else f"{book}."), page
    if page and not re.search(r"\bp\.\s*\d+", raw):
        return f"{book}, p. {page}.", page
    return (raw or f"{book}."), page


def fix_la(row: dict) -> int:
    current = int(row.get("level_adjustment") or 0)
    traits = row.get("racial_traits") or ""
    m = LA_RE.search(traits)
    if m:
        parsed = int(m.group(1))
        if current == 0 and parsed != 0:
            return parsed
        # if both present and disagree, prefer traits (source text)
        if parsed != current and current == 0:
            return parsed
        if current == 0:
            return parsed
    return current


def sanitize_batch(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    stats = {
        "file": str(path.parent.name),
        "rows": 0,
        "footers_stripped": 0,
        "la_fixed": 0,
        "src_fixed": 0,
        "span_cleaned": 0,
    }
    for row in data.get("rows", []):
        stats["rows"] += 1
        before_desc = row.get("description") or ""
        before_traits = row.get("racial_traits") or ""
        if "Facebook" in before_desc or "About  Legal" in before_desc:
            stats["footers_stripped"] += 1
        if "span" in before_desc.lower() or "span" in before_traits.lower():
            stats["span_cleaned"] += 1
        row["description"] = clean_text(before_desc)
        row["racial_traits"] = clean_text(before_traits)
        row["combat"] = clean_text(row.get("combat") or "")
        old_la = int(row.get("level_adjustment") or 0)
        new_la = fix_la(row)
        if new_la != old_la:
            stats["la_fixed"] += 1
            row["level_adjustment"] = new_la
        old_src = row.get("source_reference") or ""
        new_src, page = fix_source(row)
        if page is not None:
            row["page"] = page
        if new_src != old_src:
            stats["src_fixed"] += 1
            row["source_reference"] = new_src
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return stats


def main() -> None:
    report = []
    for path in sorted(FAIXAS.glob("*/importar-en.json")):
        report.append(sanitize_batch(path))
    out = ROOT / "sanear-en-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    totals = {
        "batches": len(report),
        "rows": sum(r["rows"] for r in report),
        "footers_stripped": sum(r["footers_stripped"] for r in report),
        "la_fixed": sum(r["la_fixed"] for r in report),
        "src_fixed": sum(r["src_fixed"] for r in report),
        "span_cleaned": sum(r["span_cleaned"] for r in report),
    }
    print(json.dumps(totals, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
