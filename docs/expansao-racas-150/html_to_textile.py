# -*- coding: utf-8 -*-
"""Convert new.dndtools.org race HTML fragments to Quest Textile."""
from __future__ import annotations

import html as html_lib
import re
from html.parser import HTMLParser
from typing import Optional


LINK_MAP_PREFIX = {
    "/spells/": "spell",
    "/feats/": "feat",
    "/classes/": "class",
    "/rulebooks/": "rulebook",
    "/races/": "race",
    "/monsters/": "monster",
    "/items/": "item",
    "/skills/": "skill",
}


def decode(text: str) -> str:
    return html_lib.unescape(text or "")


class TextileConverter(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self._stack: list[str] = []
        self._list_stack: list[str] = []  # '*' or '#'
        self._skip = False
        self._href: Optional[str] = None
        self._link_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attrs_d = {k: (v or "") for k, v in attrs}
        tag = tag.lower()
        if tag in ("script", "style"):
            self._skip = True
            return
        if tag in ("br",):
            self.out.append("\n")
            return
        if tag == "p":
            if self.out and not self.out[-1].endswith("\n\n"):
                if self.out[-1].endswith("\n"):
                    self.out.append("\n")
                else:
                    self.out.append("\n\n")
            self._stack.append("p")
            return
        if tag in ("strong", "b"):
            self.out.append("*")
            self._stack.append("strong")
            return
        if tag in ("em", "i"):
            self.out.append("_")
            self._stack.append("em")
            return
        if tag == "ul":
            self._list_stack.append("*")
            if self.out and not self.out[-1].endswith("\n"):
                self.out.append("\n")
            return
        if tag == "ol":
            self._list_stack.append("#")
            if self.out and not self.out[-1].endswith("\n"):
                self.out.append("\n")
            return
        if tag == "li":
            marker = self._list_stack[-1] if self._list_stack else "*"
            depth = len(self._list_stack) or 1
            prefix = marker * depth
            if self.out and not self.out[-1].endswith("\n"):
                self.out.append("\n")
            self.out.append(f"{prefix} ")
            self._stack.append("li")
            return
        if tag == "a":
            self._href = attrs_d.get("href") or ""
            self._link_text = []
            self._stack.append("a")
            return
        if tag in ("h1", "h2", "h3", "h4"):
            if self.out and not self.out[-1].endswith("\n\n"):
                self.out.append("\n\n")
            self._stack.append(tag)
            return
        if tag == "blockquote":
            self.out.append("\nbq. ")
            self._stack.append(tag)
            return

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in ("script", "style"):
            self._skip = False
            return
        if tag in ("strong", "b") and self._stack and self._stack[-1] == "strong":
            self.out.append("*")
            self._stack.pop()
            return
        if tag in ("em", "i") and self._stack and self._stack[-1] == "em":
            self.out.append("_")
            self._stack.pop()
            return
        if tag == "a" and self._stack and self._stack[-1] == "a":
            text = decode("".join(self._link_text)).strip()
            href = self._href or ""
            textile_link = self._map_link(text, href)
            self.out.append(textile_link)
            self._stack.pop()
            self._href = None
            self._link_text = []
            return
        if tag == "li":
            if self._stack and self._stack[-1] == "li":
                self._stack.pop()
            if self.out and not self.out[-1].endswith("\n"):
                self.out.append("\n")
            return
        if tag in ("ul", "ol"):
            if self._list_stack:
                self._list_stack.pop()
            if self.out and not self.out[-1].endswith("\n"):
                self.out.append("\n")
            return
        if tag == "p":
            if self._stack and self._stack[-1] == "p":
                self._stack.pop()
            self.out.append("\n\n")
            return
        if tag in ("h1", "h2", "h3", "h4") and self._stack and self._stack[-1] == tag:
            self._stack.pop()
            self.out.append("\n\n")
            return
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        text = decode(data)
        if self._stack and self._stack[-1] == "a":
            self._link_text.append(text)
            return
        # collapse pure whitespace runs except newlines already handled
        self.out.append(text)

    def _map_link(self, text: str, href: str) -> str:
        if not href:
            return text
        # external absolute new.dndtools — keep path part
        href = href.strip()
        if href.startswith("http://new.dndtools.org") or href.startswith("https://new.dndtools.org"):
            href = href.split("new.dndtools.org", 1)[1]
        if not href.startswith("/"):
            # leave as named URL if absolute elsewhere
            if href.startswith("http"):
                return f'"{text}":{href}'
            return text
        # Prefer Textile named links; Quest resolver/editorial often keeps relative catalog paths.
        # Keep new path as hint; build_batches will rewrite to Quest absolute URLs when catalog IDs known.
        return f'"{text}":{href}'

    def textile(self) -> str:
        text = "".join(self.out)
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        # fix empty bold/italic
        text = text.replace("**", "").replace("__", "")
        return text.strip()


_SPLIT_EM_LINK = re.compile(
    r"</(?:em|i)>\s*<a([^>]*)>\s*<(?:em|i)>(.*?)</(?:em|i)>\s*</a>\s*<(?:em|i)>",
    re.I | re.S,
)
_SPLIT_STRONG_LINK = re.compile(
    r"</(?:strong|b)>\s*<a([^>]*)>\s*<(?:strong|b)>(.*?)</(?:strong|b)>\s*</a>\s*<(?:strong|b)>",
    re.I | re.S,
)


def _fix_split_inline_links(fragment: str) -> str:
    """Merge </em><a><em>text</em></a><em> into <a>text</a> so italic stays continuous."""
    prev = None
    html = fragment
    while prev != html:
        prev = html
        html = _SPLIT_EM_LINK.sub(r"<a\1>\2</a>", html)
        html = _SPLIT_STRONG_LINK.sub(r"<a\1>\2</a>", html)
    return html


def html_fragment_to_textile(fragment: str) -> str:
    if not fragment or not fragment.strip():
        return ""
    fragment = _fix_split_inline_links(fragment)
    # new site often wraps content in a single prose div with empty <p></p>
    conv = TextileConverter()
    conv.feed(fragment)
    conv.close()
    return conv.textile()


def feet_to_metric_pt(text: str) -> str:
    """D&D 3.5 Devir game-metric (not SI): 5 ft=1,5 m, 30 ft=9 m."""

    def repl_ft(m: re.Match[str]) -> str:
        n = int(m.group(1))
        meters = n * 0.3
        if abs(meters - round(meters)) < 1e-9:
            meters_s = str(int(round(meters)))
        else:
            meters_s = f"{meters:.1f}".replace(".", ",")
        return f"{meters_s} m"

    text = re.sub(r"\b(\d+)\s*ft\.?\b", repl_ft, text, flags=re.I)
    text = re.sub(r"\b(\d+)\s*feet\b", repl_ft, text, flags=re.I)
    text = re.sub(r"\b(\d+)\s*foot\b", repl_ft, text, flags=re.I)
    return text
