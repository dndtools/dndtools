import json
import re
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "faixas" / "races-of-faerun" / "traducao-pt.json"
data = json.loads(p.read_text(encoding="utf-8"))
rows = data["rows"] if isinstance(data, dict) else data
feats = set()
for r in rows:
    blob = "\n".join(r.get(k) or "" for k in ("description", "racial_traits"))
    for m in re.finditer(r'"([^"]+)":/feats/[^\s"]+', blob):
        feats.add(m.group(1))
for f in sorted(feats):
    print(f)
