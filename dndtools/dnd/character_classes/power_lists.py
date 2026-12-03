from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from dnd.models import CharacterClass, PsionicClassLevel, PsionicMantleLevel, Rule


# Maximum power level in the printed class progression, not character level.
# Class progressions in Expanded Psionics Handbook and Complete Psionic.
DIRECT = {'psion': 9, 'wilder': 9, 'psychic-warrior': 6, 'lurk': 6}
FROM_ANOTHER_LIST = {
    'war-mind': ('psychic-warrior', 5),
    'fist-of-zuoken': ('psychic-warrior', 5),
    'zerth-cenobite': ('psychic-warrior', 4),
    'erudite-variant-psion': ('psion', 9),
}
BY_MANTLE = {'ardent': 9, 'divine-mind': 6}
ADVANCES_MANIFESTING = {
    'cerebremancer', 'elocater', 'illithid-slayer', 'metamind', 'psion-uncarnate', 'thrallherd',
    'anarchic-initiate', 'ebon-saint', 'ectopic-adept', 'flayerspawn-psychic', 'storm-disciple',
}
CLASS_ABILITIES = {
    'soulknife', 'pyrokineticist', 'illumine-soul', 'soulbow', 'duergar-racial-class',
    'githyanki-racial-class', 'githzerai-racial-class', 'half-giant-racial-class', 'thri-kreen-racial-class',
}

# These rules describe a mantle's granted ability independently of its list of powers.
MANTLE_RULE_NAMES = {name: f'{name} Mantle — Granted Ability' for name, _label in PsionicMantleLevel.MANTLES}


def mantle_rules(names):
    return Rule.objects.select_related('rulebook').filter(
        rulebook__slug='complete-psionic', name__in=[MANTLE_RULE_NAMES[name] for name in names],
    )


def powers_of_mantle_rule(rule):
    if rule.rulebook.slug == 'complete-psionic':
        for key, title in MANTLE_RULE_NAMES.items():
            if rule.name == title:
                return reverse('supplemental_index', args=('psionics',), query={'mantle': key})
    return None


def power_navigation(character_class):
    slug = character_class.slug
    if slug in ADVANCES_MANIFESTING:
        return {'inherited': True, 'note': _('Consult the power list of the class whose manifesting you advance. The progression table below specifies which levels count.')}
    if slug in CLASS_ABILITIES:
        return {'note': _('Consult the class features below for psionic abilities and their uses.')}
    if slug in BY_MANTLE:
        published = set(PsionicMantleLevel.objects.filter(level__lte=BY_MANTLE[slug])
                        .values_list('mantle', flat=True).distinct())
        rules = {rule.name: rule for rule in mantle_rules(MANTLE_RULE_NAMES)}
        mantles = [(name, label, rules.get(MANTLE_RULE_NAMES[name]), name in published)
                   for name, label in PsionicMantleLevel.MANTLES
                   if name in published or MANTLE_RULE_NAMES[name] in rules]
        return {
            'maximum': BY_MANTLE[slug],
            'params': {'access': slug},
            'note': (_('Choose a mantle your character has adopted.') if slug == 'ardent' else
                     _('Consult your deity’s mantles in the class description and choose one your character has adopted.')),
            'mantles': mantles,
        }
    if slug in DIRECT:
        list_class = character_class
        maximum = DIRECT[slug]
    elif slug in FROM_ANOTHER_LIST:
        source, maximum = FROM_ANOTHER_LIST[slug]
        list_class = CharacterClass.objects.filter(slug=source).first()
        if list_class is None:
            return {}
    else:
        return {}
    result = {'maximum': maximum, 'params': {'class_levels': list_class.pk}}
    if list_class.slug == 'psion':
        result['params']['specialty'] = 'general'
        if slug == 'psion':
            result['specialties'] = PsionicClassLevel.SPECIALTIES
            result['note'] = _('The level links open the general list. Choose a specialty to see its exclusive powers.')
        else:
            result['note'] = _('The level links open the general Psion list. Additional discipline powers follow the Erudite acquisition rules below.')
    elif slug in FROM_ANOTHER_LIST:
        result['note'] = _('This class learns powers from the Psychic Warrior list using its own progression.')
    return result


def level_url(navigation, level, query=None):
    params = query.copy() if query else {}
    for name in ('access', 'class_levels', 'specialty', 'mantle', 'power_level'):
        params.pop(name, None)
    params.update(navigation['params'])
    params['power_level'] = level
    return reverse('supplemental_index', args=('psionics',), query=params)
