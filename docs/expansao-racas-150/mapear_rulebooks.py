# -*- coding: utf-8 -*-
"""Map Quest rulebooks for scraped races; report missing books."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path.home() / "Downloads/Campanha de Forgotten Realms (Atual)/outputs/lena-dndtools-2026-12-02"),
)
from production_transport import django

ROOT = Path(__file__).resolve().parent


def main() -> None:
    scraped = json.loads((ROOT / "scraped-new-races.json").read_text(encoding="utf-8"))
    books = sorted({r["rulebook"] for r in scraped["rows"] if r.get("rulebook") and not r.get("error")})
    code = (
        "import json\n"
        "from dnd.models import Rulebook, DndEdition, RaceSize, RaceType, Language, CharacterClass, RaceSpeedType\n"
        f"wanted = {books!r}\n"
        "hits = {}\n"
        "missing = []\n"
        "for n in wanted:\n"
        "    qs = list(Rulebook.objects.filter(name=n).values('id','name','slug','dnd_edition__name','dnd_edition_id'))\n"
        "    if not qs:\n"
        "        # fuzzy\n"
        "        qs = list(Rulebook.objects.filter(name__icontains=n.split('(')[0].strip()[:20]).values('id','name','slug','dnd_edition__name','dnd_edition_id')[:5])\n"
        "    if qs:\n"
        "        hits[n] = qs\n"
        "    else:\n"
        "        missing.append(n)\n"
        "sizes = list(RaceSize.objects.values_list('id','name'))\n"
        "types = list(RaceType.objects.values_list('id','name'))\n"
        "speed_types = list(RaceSpeedType.objects.values('id','name','extra'))\n"
        "langs = list(Language.objects.values_list('id','name'))\n"
        "print('MAP=' + json.dumps({'hits':hits,'missing':missing,'sizes':sizes,'types':types,'speed_types':speed_types,'lang_count':len(langs),'langs':langs}, ensure_ascii=False))\n"
    )
    out = django(code)
    line = [x for x in out.splitlines() if x.startswith("MAP=")][0]
    data = json.loads(line[len("MAP=") :])
    (ROOT / "rulebook-map.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("books wanted", len(books))
    print("missing", data["missing"])
    print("sizes", len(data["sizes"]), "types", len(data["types"]), "langs", data["lang_count"])


if __name__ == "__main__":
    main()
