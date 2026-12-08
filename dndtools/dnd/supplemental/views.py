from django.core.paginator import Paginator
from django.db import models
from django.db.models import Exists, F, OuterRef, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _

from dnd.character_classes.power_lists import BY_MANTLE, mantle_rules
from dnd.models import PsionicClassLevel, PsionicMantleLevel, SupplementalEntry
from dnd.catalog_ordering import order_catalog, search_book_names
from dnd.supplemental.catalog import DETAILS, DISPLAY, FACETS, displayed_details, psionic_class_label
from dnd.templatetags.catalog_i18n import localized_value, translation_payload


PSIONIC_ACCESS_RELATED = ('psionic_detail__class_levels__character_class', 'psionic_detail__mantle_levels')


def _label(kind):
    try:
        return dict(SupplementalEntry.KINDS)[kind]
    except KeyError:
        raise Http404


def _psionic_point_options(detail_model):
    costs = set()
    for model in (detail_model, PsionicClassLevel, PsionicMantleLevel):
        costs.update(model.objects.filter(power_points__isnull=False).order_by()
                     .values_list('power_points', flat=True).distinct())
    return [(str(value), str(value)) for value in sorted(costs)]


def _filter_psionic_access(entries, filters):
    class_id = filters.get('class_levels')
    points = filters.get('power_points')
    level = filters.get('power_level')
    classes = PsionicClassLevel.objects.filter(power__entry_id=OuterRef('pk'))
    mantles = PsionicMantleLevel.objects.filter(power__entry_id=OuterRef('pk'))
    if level is not None:
        classes = classes.filter(level=level)
        mantles = mantles.filter(level=level)
    if points is not None:
        cost = Q(power__power_points=points) | Q(power_points=points)
        classes = classes.filter(cost)
        mantles = mantles.filter(cost)
    if class_id is not None:
        classes = classes.filter(character_class_id=class_id)
    if 'specialty' in filters:
        specialty = filters['specialty']
        classes = classes.filter(character_class__slug='psion', specialty='' if specialty == 'general' else specialty)
    if 'mantle' in filters:
        mantles = mantles.filter(mantle=filters['mantle'])
    if 'access' in filters:
        mantles = mantles.filter(level__lte=BY_MANTLE[filters['access']])
    has_class = class_id is not None or 'specialty' in filters
    has_mantle = 'mantle' in filters or 'access' in filters
    if has_class or has_mantle:
        if has_class:
            entries = entries.filter(Exists(classes))
        if has_mantle:
            entries = entries.filter(Exists(mantles))
        return entries
    matching = Q(Exists(classes)) | Q(Exists(mantles))
    if level is None and points is not None:
        matching |= Q(psionic_detail__power_points=points)
    return entries.filter(matching)


def index(request, kind):
    label = _label(kind)
    query = request.GET.get('q', '').strip()[:100]
    relation, model = DETAILS[kind]
    related = ['rulebook', relation]
    if kind == 'invocations':
        related.append(relation + '__character_class')
    elif kind == 'auras':
        related.extend((relation + '__character_class', relation + '__monster'))
    entries = (SupplementalEntry.objects.filter(kind=kind)
               .select_related(*related).order_by('name', 'pk'))
    if kind == 'psionics':
        entries = entries.prefetch_related(*PSIONIC_ACCESS_RELATED)
    elif kind == 'monstrous-traits':
        entries = entries.prefetch_related(relation + '__monsters')
    book_ids = SupplementalEntry.objects.filter(kind=kind).values_list('rulebook_id', flat=True).distinct()
    from dnd.models import Rulebook
    books = Rulebook.objects.filter(pk__in=book_ids).order_by('name')
    book = request.GET.get('book', '')
    if book.isdigit():
        entries = entries.filter(rulebook_id=int(book))
    entries = search_book_names(entries, request)
    facets = []
    psionic_filters = {}
    labels = dict(DISPLAY[kind])
    psionic_choices = {
        'power_level': [(str(level), str(level)) for level in range(10)],
        'specialty': [('general', _('General Psion list')), *PsionicClassLevel.SPECIALTIES],
        'mantle': PsionicMantleLevel.MANTLES,
        'access': [('ardent', _('Ardent')), ('divine-mind', _('Divine Mind'))],
    } if kind == 'psionics' else {}
    if kind == 'psionics':
        labels.update(class_levels=_('Class'), power_level=_('Level'), specialty=_('Psion specialty'),
                      mantle=_('Mantle'), access=_('Mantle progression'))
    for name in FACETS[kind]:
        field = None if name in psionic_choices or name in ('class_levels', 'monsters') else model._meta.get_field(name)
        if kind == 'psionics' and name == 'power_points':
            options = _psionic_point_options(model)
        elif name in psionic_choices:
            options = psionic_choices[name]
        elif field and field.choices:
            options = [(str(value), label) for value, label in field.choices]
        elif field and isinstance(field, models.ForeignKey):
            ids = model.objects.values_list(name + '_id', flat=True).distinct()
            choices = field.related_model.objects.filter(pk__in=ids).order_by('name')
            options = [(str(obj.pk), localized_value({'request': request}, obj, 'name')
                        if kind == 'auras' and name == 'character_class' else str(obj)) for obj in choices]
        elif field:
            options = [(str(value), str(value)) for value in model.objects.values_list(name, flat=True).distinct().order_by(name) if value is not None]
        elif name == 'class_levels':
            from dnd.models import CharacterClass
            ids = model.objects.values_list('class_levels__character_class_id', flat=True).distinct()
            classes = CharacterClass.objects.filter(pk__in=ids).order_by('name')
            options = [(str(obj.pk), psionic_class_label({'request': request}, obj)) for obj in classes]
        else:
            from dnd.models import Monster
            ids = model.objects.values_list('monsters__pk', flat=True).distinct()
            options = [(str(obj.pk), str(obj)) for obj in Monster.objects.filter(pk__in=ids).order_by('name')]
        selected = request.GET.get(name, '')
        if selected and selected in {str(value) for value, _ in options}:
            if kind == 'psionics' and name in ('class_levels', 'power_points', 'power_level'):
                psionic_filters[name] = int(selected)
            elif name in psionic_choices:
                psionic_filters[name] = selected
            else:
                lookup = '%s__%s' % (relation, name)
                if name == 'monsters' or (field and isinstance(field, models.ForeignKey)):
                    lookup += '__pk'
                entries = entries.filter(**{lookup: selected}).distinct()
        elif selected and (name == 'class_levels' or name in psionic_choices
                           or (kind == 'auras' and name == 'character_class')):
            # A stale class or access link must not open the entire catalog.
            entries = entries.none()
        facets.append({'name': name, 'label': labels.get(name, _('Class')),
                       'options': options, 'selected': selected})
    if psionic_filters:
        entries = _filter_psionic_access(entries, psionic_filters)
    order = request.GET.get('order', '')
    if order in ('details', '-details'):
        detail_field = {
            'mysteries': 'path', 'invocations': 'grade', 'psionics': 'discipline',
            'auras': 'character_class__name', 'maneuvers': 'discipline',
            'monstrous-traits': 'ability_type',
        }[kind]
        entries = entries.order_by(F(relation + '__' + detail_field).desc(nulls_last=True)
                                   if order.startswith('-') else
                                   F(relation + '__' + detail_field).asc(nulls_last=True), 'pk')
    else:
        entries, order = order_catalog(entries, request)
    requested_size = request.GET.get('page_size', '50')
    page_size = int(requested_size) if requested_size in ('20', '50', '100', '1000', '5000') else 50
    params = request.GET.copy()
    params.pop('page', None)
    querystring = params.urlencode()
    page = Paginator(entries, page_size).get_page(request.GET.get('page'))
    for entry in page.object_list:
        translation = translation_payload({'request': request}, entry)
        entry.summary = displayed_details(entry, request, translation)[:2]
    return render(request, 'dnd/supplemental/index.html', {
        'kind': kind, 'label': label, 'query': query,
        'mantle_rule': mantle_rules([psionic_filters['mantle']]).first() if 'mantle' in psionic_filters else None,
        'order': order,
        'entries': page, 'books': books, 'selected_book': book,
        'facets': facets, 'page_size': page_size, 'querystring': querystring,
    })


def detail(request, kind, slug, entry_id):
    label = _label(kind)
    entries = SupplementalEntry.objects.select_related('rulebook', DETAILS[kind][0])
    if kind == 'psionics':
        entries = entries.prefetch_related(*PSIONIC_ACCESS_RELATED)
    elif kind == 'auras':
        entries = entries.select_related('aura_detail__character_class', 'aura_detail__monster')
    entry = get_object_or_404(entries, pk=entry_id, kind=kind)
    if slug != entry.slug:
        return redirect(entry.get_absolute_url(), permanent=True)
    from dnd.localization import localize_record
    fallback = localize_record(request, entry)
    return render(request, 'dnd/supplemental/detail.html', {
        'entry': entry, 'label': label,
        'typed_details': displayed_details(entry, request),
        'translation_fallback': fallback})
