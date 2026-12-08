# -*- coding: utf-8 -*-
"""Build a local HTML preview of EN+PT race batches. No server, no production."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAIXAS = ROOT / "faixas"
OUT = ROOT / "preview-local.html"


def textile_light(text: str) -> str:
    if not text:
        return ""
    t = html.escape(text)
    # links "label":/path or "label":https://...
    t = re.sub(
        r"&quot;([^&]+?)&quot;:(/[^\s<]+|https?://[^\s<]+)",
        r'<a href="\2">\1</a>',
        t,
    )
    t = re.sub(r"(?<!\w)\*([^*\n]+?)\*(?!\w)", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\w)_([^_\n]+?)_(?!\w)", r"<em>\1</em>", t)
    lines = t.split("\n")
    out: list[str] = []
    in_ul = False
    for line in lines:
        if re.match(r"^\*\s+", line):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append("<li>" + re.sub(r"^\*\s+", "", line) + "</li>")
        else:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if line.strip() == "":
                out.append("<br>")
            else:
                out.append("<p>" + line + "</p>")
    if in_ul:
        out.append("</ul>")
    return "\n".join(out)


def main() -> None:
    idx = json.loads((ROOT / "faixas-index.json").read_text(encoding="utf-8"))
    sections: list[str] = []
    nav: list[str] = []
    for b in idx["batches"]:
        slug = b["slug"]
        folder = FAIXAS / slug
        en = json.loads((folder / "importar-en.json").read_text(encoding="utf-8"))
        pt_path = folder / "traducao-pt.json"
        pt_map = {}
        if pt_path.exists():
            pt = json.loads(pt_path.read_text(encoding="utf-8"))
            pt_map = {r["name"]: r for r in pt.get("rows") or []}
        nav.append(f'<a href="#{html.escape(slug)}">{html.escape(b["book"])}</a>')
        blocks = [f'<section id="{html.escape(slug)}"><h2>{html.escape(b["book"])}</h2>']
        blocks.append(
            f'<p class="meta">create {b["create"]} · traduzir {b["translate_only"]} · already {b["already"]}</p>'
        )
        for row in en["rows"]:
            if row.get("status") == "already":
                continue
            name = row["name"]
            pt_row = pt_map.get(name) or {}
            name_pt = pt_row.get("name_pt") or name
            blocks.append('<article class="race">')
            blocks.append(
                f'<h3>{html.escape(name)} <span class="pt">→ {html.escape(name_pt)}</span> '
                f'<span class="badge">{html.escape(row.get("status") or "")}</span></h3>'
            )
            blocks.append(f'<p class="src">{html.escape(row.get("source_reference") or "")} · LA {row.get("level_adjustment")}</p>')
            blocks.append('<div class="cols">')
            blocks.append('<div><h4>EN description</h4>' + textile_light(row.get("description") or "") + "</div>")
            blocks.append('<div><h4>PT description</h4>' + textile_light(pt_row.get("description") or "(sem PT)") + "</div>")
            blocks.append("</div>")
            blocks.append('<div class="cols">')
            blocks.append('<div><h4>EN traits</h4>' + textile_light(row.get("racial_traits") or "") + "</div>")
            blocks.append('<div><h4>PT traits</h4>' + textile_light(pt_row.get("racial_traits") or "(sem PT)") + "</div>")
            blocks.append("</div></article>")
        blocks.append("</section>")
        sections.append("\n".join(blocks))

    page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Revisão local — 150 raças</title>
<style>
:root {{ font-family: Georgia, "Times New Roman", serif; color: #1a1a1a; background: #f7f4ef; }}
body {{ margin: 0; }}
header {{ position: sticky; top: 0; background: #2c2418; color: #f7f4ef; padding: 0.75rem 1.25rem; z-index: 2; }}
header h1 {{ margin: 0 0 0.4rem; font-size: 1.15rem; font-weight: 600; }}
nav {{ display: flex; flex-wrap: wrap; gap: 0.4rem 0.8rem; font-size: 0.85rem; }}
nav a {{ color: #e8d7b0; text-decoration: none; }}
nav a:hover {{ text-decoration: underline; }}
main {{ max-width: 1200px; margin: 0 auto; padding: 1rem 1.25rem 3rem; }}
section {{ margin: 2rem 0; padding-top: 0.5rem; border-top: 2px solid #cbb896; }}
.meta {{ color: #666; font-size: 0.9rem; }}
.race {{ background: #fff; border: 1px solid #e0d6c4; padding: 1rem 1.1rem; margin: 1rem 0; }}
.race h3 {{ margin: 0 0 0.25rem; }}
.race .pt {{ color: #5a4630; font-weight: 500; }}
.badge {{ font-size: 0.7rem; background: #ebe3d4; padding: 0.1rem 0.4rem; border-radius: 3px; margin-left: 0.4rem; vertical-align: middle; }}
.src {{ color: #777; font-size: 0.85rem; margin: 0 0 0.75rem; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 0.75rem; }}
.cols h4 {{ margin: 0 0 0.4rem; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; color: #7a6a52; }}
.cols p {{ margin: 0.35rem 0; line-height: 1.45; font-size: 0.95rem; }}
.cols ul {{ margin: 0.35rem 0; padding-left: 1.2rem; }}
.cols a {{ color: #6b4f2a; }}
@media (max-width: 900px) {{ .cols {{ grid-template-columns: 1fr; }} }}
.note {{ background: #fff6df; border: 1px solid #e6d19a; padding: 0.75rem 1rem; margin: 1rem 0; }}
</style>
</head>
<body>
<header>
  <h1>Revisão local — 150 raças (EN × PT-BR)</h1>
  <nav>{" ".join(nav)}</nav>
</header>
<main>
  <div class="note">Arquivo estático gerado de <code>faixas/*/importar-en.json</code> + <code>traducao-pt.json</code>. Não é o site Quest; Textile renderizado de forma aproximada. Nada foi publicado.</div>
  {"".join(sections)}
</main>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
