# -*- coding: utf-8 -*-
import re
from django.utils.html import escape
import textile


def remove_special_chars(s, strict=False):
    if not strict:
        s = re.sub(r'fl +(?=[A-z])', 'fl', s)
        s = re.sub(r'fj +(?=[A-z])', 'fj', s)
        s = re.sub(r'fi +(?=[A-z])', 'fi', s)
    s = re.sub(u'ﬁ *', 'fi', s)
    s = re.sub(u'ﬂ *', 'fl', s)
    s = re.sub(u'’', "'", s)
    s = re.sub(u'[–—]', "--", s)
    s = re.sub(u'[“”]', '"', s)
    return s


def create_links(s):
    """
    Creates HTML links from format

    &quote;link title&quote;:feats/lords-of-madness--72/aberration-blood--8/
    &quote;link title&quote;:/feats/lords-of-madness--72/aberration-blood--8/
    &quote;link title&quote;:http://foo.bar/feats/lords-of-madness--72/aberration-blood--8/
    &quote;link title&quote;:https://foo.bar/feats/lords-of-madness--72/aberration-blood--8/

    The usage of "&quote;" instead of quote character itself is because text is escaped first and only then it is textilized.

    Labels can include apostrophes already escaped by Django or a typographic apostrophe.
    Relative and absolute destinations may include a single #fragment for deep links.
    """
    label = r'&quot;((?:[-\w ():/’]|&#39;|&#x27;)+)&quot;:'
    fragment = r'(?:#[-a-z0-9]+)?'
    s = re.sub(
        label + r"/?(?![-a-z0-9/]+://)([-a-z0-9/]+" + fragment + r")",
        r'<a href="/\2">\1</a>', s)
    s = re.sub(
        label + r'(https?://(?:(?:[-A-z0-9]+)\.)+(?:[-A-z0-9]+)+/(?:[-A-z0-9/?&=%.;]+)' + fragment + r')',
        r'<a href="\2">\1</a>', s)
    s = re.sub(
        r'&quot;&quot;:(https?://(?:(?:[-A-z0-9]+)\.)+(?:[-A-z0-9]+)+/(?:[-A-z0-9/?&=%.;]+)' + fragment + r')',
        r'<a href="\1">\1</a>', s)

    return s


def create_hr(s):
    """
    Replaces ----- (five or more dashes) into <hr/>
    """
    return re.sub(u'-{5,}', '<hr/>', s)


def update_html_cache_attributes(object, *args, normalize_source=True):
    for attr_name in args:
        if isinstance(attr_name, tuple):
            attr_name, html_attr_name = attr_name
        else:
            html_attr_name = '%s_html' % attr_name
        value = getattr(object, attr_name)

        if normalize_source:
            # Legacy entries store the normalized Textile input.
            value = remove_special_chars(value, strict=True)
            setattr(object, attr_name, value)

        # apply textile
        value = escape(value)
        value = create_hr(value)
        value = create_links(value)

        value = textile.textile(value)
        value = re.sub(r'\[errata\](.*?)\[new\](.*?)\[/errata\]',
                       r'<span class="errata-old">\1</span><span class="errata-new">\2</span>', value)

        # set it to '_html'
        setattr(object, html_attr_name, value)


def int_with_commas(x):
    if type(x) == (type(0.0)):
        x = int(x)
    if type(x) is not int:
        raise TypeError("Parameter must be an integer, got %s" % type(x).__name__)
    if x < 0:
        return '-' + int_with_commas(-x)
    result = ''
    while x >= 1000:
        x, r = divmod(x, 1000)
        result = ",%03d%s" % (r, result)
    return "%d%s" % (x, result)
