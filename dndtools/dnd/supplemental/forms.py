"""Editorial forms for each source-backed 3.5 mechanics family."""

from django import forms
from django.forms import modelform_factory
from django.utils.translation import gettext_lazy as _

from dnd.models import CharacterClass, PsionicClassLevel, PsionicMantleLevel, SupplementalEntry
from dnd.supplemental.catalog import DETAILS, DISPLAY, detail_for


COMMON_FIELDS = ('kind', 'rulebook', 'page', 'name', 'mechanics', 'description')
REQUIRED_DETAILS = {
    'mysteries': ('path', 'grade', 'mystery_level'),
    'invocations': ('grade', 'invocation_type', 'equivalent_level'),
    'psionics': ('discipline',),
    'auras': ('radius',),
    'maneuvers': ('discipline', 'maneuver_level', 'maneuver_type'),
    'monstrous-traits': ('ability_type', 'role', 'monsters'),
}


def parse_class_levels(value):
    """Validate a human-readable class/level list before storing relational rows."""
    result = []
    seen = set()
    for line in value.splitlines():
        if not line.strip():
            continue
        name, separator, level_text = line.partition('|')
        if not separator:
            raise forms.ValidationError(_('Use one class per line: Class name | Level.'))
        try:
            level = int(level_text.strip())
        except ValueError as error:
            raise forms.ValidationError(_('Use one class per line: Class name | Level.')) from error
        matches = list(CharacterClass.objects.filter(name__iexact=name.strip())[:2])
        if len(matches) != 1 or not 0 <= level <= 9 or matches[0].pk in seen:
            raise forms.ValidationError(_('Choose an existing class and a unique level from 0 to 9.'))
        seen.add(matches[0].pk)
        result.append((matches[0], level))
    if len(result) > 20:
        raise forms.ValidationError(_('Too many class levels.'))
    return result


def parse_accesses(value):
    """Resolve the class and mantle access rows of a printed psionic power."""
    class_levels, mantle_levels = [], []
    seen = set()
    specialties = {name.casefold(): name for name, _label in PsionicClassLevel.SPECIALTIES}
    mantles = {name.casefold(): name for name, _label in PsionicMantleLevel.MANTLES}
    for line in value.splitlines():
        if not line.strip():
            continue
        if len(seen) == 20:
            raise forms.ValidationError(_('Too many psionic accesses.'))
        parts = [part.strip() for part in line.split('|')]
        if not 3 <= len(parts) <= 5 or parts[0].casefold() not in ('class', 'mantle'):
            raise forms.ValidationError(_('Use one access per line in the published format.'))
        kind, name, level_text, specialty_text, points_text = parts + [''] * (5 - len(parts))
        try:
            level = int(level_text)
            points = int(points_text) if points_text else None
        except ValueError as error:
            raise forms.ValidationError(_('Access level and power points must be whole numbers.')) from error
        if not 0 <= level <= 9:
            raise forms.ValidationError(_('An access level must be from 0 to 9.'))
        if points is not None and not 0 <= points <= 32767:
            raise forms.ValidationError(_('Access power points must be from 0 to 32767.'))
        if kind.casefold() == 'class':
            matches = list(CharacterClass.objects.filter(name__iexact=name)[:2])
            if len(matches) != 1:
                raise forms.ValidationError(_('Choose one existing class for each class access.'))
            character_class = matches[0]
            specialty = specialties.get(specialty_text.casefold(), '')
            if specialty_text and (character_class.name.casefold() != 'psion' or not specialty):
                raise forms.ValidationError(_('Choose a valid Psion specialty for this class access.'))
            identity = ('class', character_class.pk, specialty)
            class_levels.append((character_class, level, specialty, points))
        else:
            mantle = mantles.get(name.casefold())
            if mantle is None or specialty_text:
                raise forms.ValidationError(_('Choose a known mantle and leave its specialty blank.'))
            identity = ('mantle', mantle)
            mantle_levels.append((mantle, level, points))
        if identity in seen:
            raise forms.ValidationError(_('Each psionic access must be unique.'))
        seen.add(identity)
    return class_levels, mantle_levels


def format_accesses(detail):
    """Format typed access rows for the editorial form and review."""
    rows = [
        ('class', row.character_class.name, row.level, row.specialty, row.power_points)
        for row in detail.class_levels.select_related('character_class').all()
    ]
    rows.extend(('mantle', row.mantle, row.level, '', row.power_points)
                for row in detail.mantle_levels.all())
    return '\n'.join(' | '.join('' if value is None else str(value) for value in row).rstrip(' |')
                     for row in rows)


def _clean_psionic_accesses(form, values):
    legacy = values.get('detail_class_levels')
    typed = values.get('detail_accesses')
    if legacy and typed:
        form.add_error('detail_accesses', _('Use either psionic accesses or the legacy class levels.'))
        return
    if not (legacy or typed):
        form.add_error('detail_accesses', _('Enter at least one psionic access.'))
        return
    try:
        if legacy:
            classes = [(cls, level, '', None) for cls, level in parse_class_levels(legacy)]
            mantles = []
        else:
            classes, mantles = parse_accesses(typed)
    except forms.ValidationError as error:
        form.add_error('detail_class_levels' if legacy else 'detail_accesses', error)
        return
    if 'detail_power_points' in form.errors:
        return
    has_common_cost = values.get('detail_power_points') is not None
    individual_costs = [row[-1] is not None for row in (*classes, *mantles)]
    conflicting_costs = has_common_cost and any(individual_costs)
    missing_costs = not has_common_cost and not all(individual_costs)
    if conflicting_costs or missing_costs:
        form.add_error('detail_power_points', _(
            'Enter a common power point cost or a power point cost for each access.'))
        return
    form.psionic_accesses = classes, mantles


def typed_form(kind):
    if kind not in DETAILS:
        raise ValueError('Unknown mechanics family.')
    relation, detail_model = DETAILS[kind]
    parent_form = modelform_factory(SupplementalEntry, fields=COMMON_FIELDS)
    detail_form = modelform_factory(detail_model, exclude=('entry',))
    attributes = {'__module__': __name__}
    labels = dict(DISPLAY[kind])
    for name, field in detail_form.base_fields.items():
        if name in labels:
            field.label = labels[name]
        attributes['detail_' + name] = field
    if kind == 'psionics':
        attributes['detail_class_levels'] = forms.CharField(
            required=False, widget=forms.Textarea(attrs={'rows': 3}),
            label=_('Class levels'),
            help_text=_('One class per line: Class name | Level. Use the printed class and level.'),
        )
        attributes['detail_accesses'] = forms.CharField(
            required=False, max_length=4096, widget=forms.Textarea(attrs={'rows': 4}),
            label=_('Psionic accesses'),
            help_text=_('Use canonical English names. One line per access: class | Name | Level | Specialty | PP, '
                        'or mantle | Name | Level | | PP. Omit trailing fields that do not apply.'),
        )

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        if instance and instance.pk:
            detail = detail_for(instance)
            if detail:
                initial = dict(kwargs.pop('initial', {}) or {})
                for field in detail_model._meta.fields:
                    if field.name not in ('id', 'entry'):
                        initial['detail_' + field.name] = getattr(detail, field.name)
                if kind == 'monstrous-traits':
                    initial['detail_monsters'] = list(detail.monsters.values_list('pk', flat=True))
                if kind == 'psionics':
                    initial['detail_accesses'] = format_accesses(detail)
                kwargs['initial'] = initial
        super(type(self), self).__init__(*args, **kwargs)
        self.fields['kind'].widget = forms.HiddenInput()
        self.fields['kind'].initial = kind

    def clean(self):
        values = super(type(self), self).clean()
        if values.get('kind') != kind:
            raise forms.ValidationError(_('The selected catalog type changed. Reload the form.'))
        for name in REQUIRED_DETAILS[kind]:
            value = values.get('detail_' + name)
            if value is None or value == '' or (name == 'monsters' and not value):
                self.add_error('detail_' + name, _('Required for this catalog type.'))
        if kind == 'auras' and not (values.get('detail_character_class') or values.get('detail_monster')):
            self.add_error('detail_character_class', _('Choose a class or monster source.'))
        linked_monsters = []
        if kind == 'auras' and values.get('detail_monster'):
            linked_monsters = [values['detail_monster']]
        elif kind == 'monstrous-traits':
            linked_monsters = values.get('detail_monsters', [])
        if any(monster.rulebook.dnd_edition.system != 'DnD 3.5' for monster in linked_monsters):
            self.add_error('detail_monster' if kind == 'auras' else 'detail_monsters',
                           _('Linked monsters must come from confirmed D&D 3.5 rulebooks.'))
        if kind == 'psionics':
            _clean_psionic_accesses(self, values)
        return values

    def save_details(self, entry):
        detail, _ = detail_model.objects.get_or_create(entry=entry)
        for field in detail_model._meta.fields:
            if field.name not in ('id', 'entry'):
                setattr(detail, field.name, self.cleaned_data['detail_' + field.name])
        detail.full_clean()
        detail.save()
        if kind == 'monstrous-traits':
            detail.monsters.set(self.cleaned_data['detail_monsters'])
        if kind == 'psionics':
            classes, mantles = self.psionic_accesses
            detail.class_levels.all().delete()
            detail.mantle_levels.all().delete()
            detail.class_levels.bulk_create([
                PsionicClassLevel(power=detail, character_class=character_class, level=level,
                                  specialty=specialty, power_points=points)
                for character_class, level, specialty, points in classes
            ])
            detail.mantle_levels.bulk_create([
                PsionicMantleLevel(power=detail, mantle=mantle, level=level, power_points=points)
                for mantle, level, points in mantles
            ])
        return detail

    attributes.update({'__init__': __init__, 'clean': clean, 'save_details': save_details})
    return type('%sEditorialForm' % detail_model.__name__, (parent_form,), attributes)
