"""Typed catalog details; SupplementalEntry remains the stable public identity."""

from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext_lazy as _, ngettext

from dnd.models import (AuraDetail, InvocationDetail, ManeuverDetail,
                        MonstrousTraitDetail, MysteryDetail, PsionicPowerDetail)
from dnd.templatetags.catalog_i18n import localized_value


DETAILS = {
    'mysteries': ('mystery_detail', MysteryDetail),
    'invocations': ('invocation_detail', InvocationDetail),
    'psionics': ('psionic_detail', PsionicPowerDetail),
    'auras': ('aura_detail', AuraDetail),
    'maneuvers': ('maneuver_detail', ManeuverDetail),
    'monstrous-traits': ('trait_detail', MonstrousTraitDetail),
}

DISPLAY = {
    'mysteries': (('path', _('Path')), ('grade', _('Grade')),
                  ('mystery_level', _('Mystery level')), ('casting_time', _('Casting time')),
                  ('range', _('Range')), ('duration', _('Duration')),
                  ('saving_throw', _('Saving throw')), ('spell_resistance', _('Spell resistance'))),
    'invocations': (('grade', _('Grade')), ('invocation_type', _('Invocation type')),
                    ('equivalent_level', _('Equivalent spell level')),
                    ('character_class', _('Class')), ('activation', _('Activation')),
                    ('range', _('Range')), ('duration', _('Duration'))),
    'psionics': (('discipline', _('Discipline')), ('class_levels', _('Class levels')),
                 ('mantle_levels', _('Mantle levels')),
                 ('power_points', _('Power points')), ('manifestation_time', _('Manifestation time')),
                 ('range', _('Range')), ('duration', _('Duration')),
                 ('saving_throw', _('Saving throw')), ('power_resistance', _('Power resistance')),
                 ('augment', _('Augment'))),
    'auras': (('character_class', _('Class')), ('monster', _('Monster')),
              ('radius', _('Radius')), ('activation', _('Activation')),
              ('targets', _('Targets')), ('duration', _('Duration'))),
    'maneuvers': (('discipline', _('Discipline')), ('maneuver_level', _('Maneuver level')),
                  ('maneuver_type', _('Maneuver type')), ('initiation_action', _('Initiation action')),
                  ('range', _('Range')), ('target', _('Target')), ('duration', _('Duration'))),
    'monstrous-traits': (('ability_type', _('Ability type')), ('role', _('Role')),
                         ('monsters', _('Monsters')), ('activation', _('Activation')),
                         ('uses', _('Uses')), ('save_dc', _('Save DC'))),
}

FACETS = {
    'mysteries': ('grade', 'mystery_level'),
    'invocations': ('grade', 'invocation_type', 'character_class'),
    'psionics': ('discipline', 'power_points', 'class_levels', 'power_level', 'specialty', 'mantle', 'access'),
    'auras': ('character_class', 'monster'),
    'maneuvers': ('discipline', 'maneuver_level', 'maneuver_type'),
    'monstrous-traits': ('ability_type', 'role', 'monsters'),
}

PSIONIC_CLASS_LABELS = {
    'psion': _('Psion'),
    'wilder': _('Wilder'),
    'lurk': _('Lurk'),
    'psychic warrior': _('Psychic Warrior'),
}


def detail_for(entry):
    relation = DETAILS.get(entry.kind)
    if relation is None:
        return None
    try:
        return getattr(entry, relation[0])
    except ObjectDoesNotExist:
        return None


def _access_text(name, row):
    access = f'{name} {row.level}'
    if row.power_points is None:
        return access
    return ngettext('%(access)s (%(points)s power point)',
                    '%(access)s (%(points)s power points)', row.power_points) % {
        'access': access,
        'points': row.power_points,
    }


def psionic_class_label(context, character_class):
    fallback = None
    if getattr(context.get('request'), 'LANGUAGE_CODE', 'en-us') == 'pt-br':
        fallback = PSIONIC_CLASS_LABELS.get(character_class.name.casefold())
    return localized_value(context, character_class, 'name', fallback)


def _class_access_text(context, row):
    name = psionic_class_label(context, row.character_class)
    if row.specialty:
        name = f'{name} ({row.get_specialty_display()})'
    return _access_text(name, row)


def displayed_details(entry, request, translated=None):
    detail = detail_for(entry)
    if detail is None:
        return []
    values = []
    context = {'request': request}
    for name, label in DISPLAY[entry.kind]:
        url = None
        if name == 'class_levels':
            value = ', '.join(_class_access_text(context, row) for row in detail.class_levels.all())
        elif name == 'mantle_levels':
            value = ', '.join(_access_text(row.get_mantle_display(), row) for row in detail.mantle_levels.all())
        elif name == 'monsters':
            value = ', '.join(monster.name for monster in detail.monsters.all())
        else:
            field = detail._meta.get_field(name)
            value = getattr(detail, 'get_%s_display' % name)() if field.choices else getattr(detail, name)
            if translated and isinstance(value, str) and not field.choices:
                value = translated.get('detail_' + name, value)
            if entry.kind == 'auras' and name == 'character_class' and value:
                url = value.get_absolute_url()
                value = localized_value(context, value, 'name')
        if value or (name == 'power_points' and value == 0):
            values.append((label, value, url))
    return values
