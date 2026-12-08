"""Link named entries in class skill and proficiency lists at display time."""

import re
from html import escape
from html.parser import HTMLParser
from unicodedata import normalize

from django.utils.safestring import mark_safe

from dnd.templatetags.catalog_html import safe_catalog_html


_HEADINGS = {
    'class skills': 'skill', 'perícias de classe': 'skill',
    'weapon and armor proficiency': 'equipment', 'usar armas e armaduras': 'equipment',
}
_ABILITY = re.compile(r'\*?\s*\((?:str|dex|con|int|wis|cha|for|des|sab|car)\)\s*$', re.I)
_INTRO = re.compile(r'\b(?:proficient with|sabem? usar)\s+', re.I)
_JOIN = re.compile(r'\b(?:and|or|e|ou)\b', re.I)
_SEPARATORS = re.compile(r'[,;:.\n]')
_ARTICLE = re.compile(r'(?:(?:the|a|an|o|uma?)\s+)', re.I)
_INTERNAL_PATH = re.compile(r'/(?!/)[\w/-]+/')


def reference_term_key(value):
    return ' '.join(normalize('NFC', value).casefold().split())


def _destination(path):
    return path.partition('#')[0].partition('?')[0].removeprefix('/pt-br/').removeprefix('/').removeprefix('m/')


def _slices(text, separators):
    start = 0
    for separator in separators.finditer(text):
        yield start, text[start:separator.start()]
        start = separator.end()
    yield start, text[start:]


def _matches(text, kind, terms):
    # Read complete entries, so "silver dagger" cannot fall back to "dagger".
    offset = 0
    if kind == 'equipment':
        text = text.partition('.')[0]
        intro = _INTRO.search(text)
        if intro:
            offset = intro.end()
            text = text[offset:]
    def candidate(position, value):
        if kind == 'skill':
            ability = _ABILITY.search(value)
            if not ability:
                return
            value = value[:ability.start()]
        position += len(value) - len(value.lstrip())
        value = value.strip()
        if kind == 'equipment' and reference_term_key(value) not in terms:
            article = _ARTICLE.match(value)
            if article:
                position += article.end()
                value = value[article.end():]
        key = reference_term_key(value)
        if key in terms:
            return offset + position, offset + position + len(value), terms[key]

    for start, entry in _slices(text, _SEPARATORS):
        whole = candidate(start, entry)
        if whole:
            yield whole
        else:
            for part, name in _slices(entry, _JOIN):
                match = candidate(start + part, name)
                if match:
                    yield match


class _Paragraphs(HTMLParser):
    """Edit only complete names inside a single visible text node."""

    def __init__(self, resolve):
        super().__init__(convert_charrefs=True)
        self.resolve = resolve
        self.index = {}
        self.out = []
        self.paragraph = None
        self.changed = False

    def _append(self, tag, value, href=None):
        if self.paragraph is None:
            self.out.append(escape(value, quote=False) if tag == 'text' else value)
        else:
            self.paragraph.append((tag, value, href))

    def handle_starttag(self, tag, attrs):
        self._append(tag, self.get_starttag_text(), dict(attrs).get('href'))
        if tag == 'p':
            self.paragraph = []

    def handle_endtag(self, tag):
        if tag == 'p' and self.paragraph is not None:
            self.out.extend(self._linked_paragraph(self.paragraph))
            self.paragraph = None
        self._append('/' + tag, f'</{tag}>')

    def handle_data(self, data):
        self._append('text', data)

    def _linked_paragraph(self, tokens):
        html = [escape(v, quote=False) if t == 'text' else v for t, v, _ in tokens]
        first = next((i for i, (t, v, _) in enumerate(tokens) if t != 'text' or v.strip()), len(tokens))
        title = tokens[first:first + 3]
        if (len(title) != 3 or title[0][0] not in ('b', 'strong') or
                title[1][0] != 'text' or title[2][0] != '/' + title[0][0]):
            return html
        kind = _HEADINGS.get(reference_term_key(title[1][1]).rstrip(':'))
        if kind is None:
            return html
        if kind not in self.index:
            index = {}
            for term, url in self.resolve(kind).items():
                key = reference_term_key(term)
                index[key] = url if index.get(key, url) == url else None
            self.index[kind] = index
        if not self.index[kind]:
            return html

        text, eligible = [], []
        length = blocked = 0
        used = {_destination(href) for t, _, href in tokens if t == 'a' and href}
        for i in range(first + 3, len(tokens)):
            tag, value, _ = tokens[i]
            if tag in ('a', 'code', 'pre', 'del'):
                blocked += 1
            elif tag in ('/a', '/code', '/pre', '/del'):
                blocked -= 1
            elif tag in ('text', 'br'):
                value = '\n' if tag == 'br' else value
                if tag == 'text' and not blocked:
                    eligible.append((i, length, length + len(value)))
                text.append(value)
                length += len(value)

        position = 0
        changes = {}
        for start, end, url in _matches(''.join(text), kind, self.index[kind]):
            if not url or not _INTERNAL_PATH.fullmatch(url) or _destination(url) in used:
                continue
            while position < len(eligible) and start >= eligible[position][2]:
                position += 1
            if position == len(eligible):
                break
            i, left, right = eligible[position]
            if left <= start and end <= right:
                changes.setdefault(i, []).append((start - left, end - left, url))
                used.add(_destination(url))
        for i, spans in changes.items():
            value, pieces, cursor = tokens[i][1], [], 0
            for start, end, url in spans:
                pieces.extend((escape(value[cursor:start], quote=False),
                               f'<a class="catalog-auto-link" href="{escape(url, quote=True)}">'
                               f'{escape(value[start:end], quote=False)}</a>'))
                cursor = end
            html[i] = ''.join(pieces) + escape(value[cursor:], quote=False)
            self.changed = True
        return html


def enrich_class_features(value, resolve):
    """Resolve names in the selected language. A None target means ambiguous."""
    clean = safe_catalog_html(value)
    if not ('<strong>' in clean or '<b>' in clean):
        return clean
    parser = _Paragraphs(resolve)
    parser.feed(str(clean))
    parser.close()
    return mark_safe(''.join(parser.out)) if parser.changed else clean
