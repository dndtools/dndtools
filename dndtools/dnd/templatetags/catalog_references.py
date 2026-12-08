"""Render optional references using the source book and the active public locale."""
from collections import Counter

from django import template
from django.db.models import Q
from django.utils.translation import get_language

from dnd.editorial import source_digest
from dnd.inline_references import enrich_class_features, reference_term_key
from dnd.models import Item, PublishedTranslation, SkillVariant
from dnd.templatetags.catalog_html import safe_catalog_html

register = template.Library()


def _targets(source_book, kind):
    books = Q(rulebook=source_book) | Q(rulebook__slug='players-handbook-v35',
                                       rulebook__dnd_edition__system='DnD 3.5')
    if kind == 'skill':
        variants = SkillVariant.objects.filter(books).select_related('skill', 'rulebook').only(
            'skill__name', 'skill__slug', 'skill__base_skill', 'rulebook__slug')
        return [(row.skill, row.get_absolute_url()) for row in variants]
    if kind == 'equipment':
        items = Item.objects.filter(books, type=Item.ItemType.MUNDANE).select_related('rulebook')
        return [(item, item.get_absolute_url()) for item in items]
    return []


def _term_index(source_book, kind):
    targets = _targets(source_book, kind)
    translations = {}
    if targets and get_language() == 'pt-br':
        model = targets[0][0]._meta.object_name
        translations = {row.target_pk: row for row in PublishedTranslation.objects.filter(
            resource=model, locale='pt-br', target_pk__in={obj.pk for obj, _ in targets}
        ).only('target_pk', 'source_digest', 'payload')}
    # A missing translation on one version must not give its homonym priority.
    versions = Counter(reference_term_key(obj.name) for obj, _ in targets)
    aliases = {}
    for obj, url in targets:
        names = [obj.name]
        translated = translations.get(obj.pk)
        if translated and translated.source_digest == source_digest(obj, translation=True):
            names.append(translated.payload.get('name'))
        destination = url if versions[reference_term_key(obj.name)] == 1 else None
        for name in names:
            if name and name.strip():
                key = reference_term_key(name)
                aliases[key] = destination if aliases.get(key, destination) == destination else None
    return aliases


@register.simple_tag
def linked_class_features(variant):
    if variant.rulebook.dnd_edition.system != 'DnD 3.5':
        return safe_catalog_html(variant.class_features_html)
    return enrich_class_features(variant.class_features_html, lambda kind: _term_index(variant.rulebook, kind))
