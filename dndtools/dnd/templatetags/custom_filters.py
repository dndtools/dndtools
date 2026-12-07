# -*- coding: utf-8 -*-
from django import template
from decimal import Decimal
from django.utils.safestring import mark_safe
from django.utils.translation import get_language
import dndproject.settings
from dnd.utilities import int_with_commas


register = template.Library()

BOOLEAN_MAPPING = {True: 'yes', False: 'no', None: 'unknown', 1: 'yes',
                   0: 'no', '1': 'yes', '0': 'no', u'1': 'yes'}


def _boolean_as_img(value):
    try:
        mapped = BOOLEAN_MAPPING[value]
    except Exception:
        mapped = BOOLEAN_MAPPING[None]

    return mark_safe(u'<img src="%simages/icons/icon-%s.gif" alt="%s" class="yes-no-icon" />' % (
        dndproject.settings.STATIC_URL, mapped, mapped))


_boolean_as_img.is_safe = False


def _plus_minus(value):
    try:
        i = int(value)

        if i >= 0:
            return '+%d' % i
        else:
            return mark_safe(u'&minus;%d' % (-i))
    except Exception:
        return value


def _empty_as_dash(value):
    if value:
        return value
    return mark_safe(u'&mdash;')


def _ordinal_number(value):
    if not value:
        return value

    if not isinstance(value, int):
        return value

    if 11 <= value % 100 <= 13:
        return '%d%s' % (value, 'th')
    if value % 10 == 1:
        return '%d%s' % (value, 'st')
    if value % 10 == 2:
        return '%d%s' % (value, 'nd')
    if value % 10 == 3:
        return '%d%s' % (value, 'rd')

    return '%d%s' % (value, 'th')


def _thousands_separator(value):
    return int_with_commas(value)


def _catalog_ordinal(value):
    if get_language() == 'pt-br' and isinstance(value, int):
        return '%dº' % value
    return _ordinal_number(value)


def _catalog_thousands_separator(value):
    formatted = int_with_commas(value)
    return formatted.replace(',', '.') if get_language() == 'pt-br' else formatted


@register.filter
def catalog_distance_feet(value):
    """Display stored feet using the project's 0.3 m/foot PT-BR convention."""
    if value is None:
        return '—'
    if get_language() == 'pt-br':
        meters = format((Decimal(str(value)) * Decimal('0.3')).normalize(), 'f')
        return meters.replace('.', ',') + ' m'
    return '%s ft.' % value


@register.filter
def catalog_weight_pounds(value):
    """Display stored pounds using the project's 0.45 kg/pound PT-BR convention."""
    if value is None or value == '':
        return '—'
    if get_language() == 'pt-br':
        from dnd.unidades_pt_br import format_kilograms, pounds_to_kg
        return format_kilograms(pounds_to_kg(value))
    text = format(Decimal(str(value)).normalize(), 'f').rstrip('0').rstrip('.')
    return '%s lb.' % text


register.filter('boolean_as_img', _boolean_as_img)
register.filter('plus_minus', _plus_minus)
register.filter('empty_as_dash', _empty_as_dash)
register.filter('ordinal_number', _ordinal_number)
register.filter('thousands_separator', _thousands_separator)
register.filter('catalog_ordinal', _catalog_ordinal)
register.filter('catalog_thousands_separator', _catalog_thousands_separator)
