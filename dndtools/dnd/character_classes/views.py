# -*- coding: utf-8 -*-

from django.http import HttpResponsePermanentRedirect
from django.shortcuts import get_object_or_404, render_to_response
from django.template.context import RequestContext
from dnd.character_classes.power_lists import level_url, power_navigation
from dnd.menu import MenuItem
from dnd.menu import menu_item, submenu_item
from dnd.dnd_paginator import DndPaginator
from dnd.catalog_ordering import search_book_names
from dnd.filters import CharacterClassFilter
from dnd.models import AuraDetail, Rulebook, Spell, CharacterClass, CharacterClassVariant
from dnd.views import is_3e_edition, permanent_redirect_view, permanent_redirect_object


@menu_item(MenuItem.CHARACTER_OPTIONS)
@submenu_item(MenuItem.CharacterOptions.CLASSES)
def character_class_list(request):
    f = CharacterClassFilter(
        request.GET,
        queryset=CharacterClassVariant.objects.select_related(
            'rulebook', 'rulebook__dnd_edition', 'character_class')
    )

    form_submitted = 1 if '_filter' in request.GET else 0

    paginator = DndPaginator(f.qs, request)

    return render_to_response('dnd/character_classes/character_class_list.html',
                              {
                                  'character_class_list': paginator.items(),
                                  'paginator': paginator,
                                  'request': request,
                                  'filter': f,
                                  'form_submitted': form_submitted,
                              }, context_instance=RequestContext(request), )


@menu_item(MenuItem.CHARACTER_OPTIONS)
@submenu_item(MenuItem.CharacterOptions.CLASSES)
def character_class_detail(request, character_class_slug, rulebook_slug=None,
                           rulebook_id=None):
    # fetch the class
    character_class = get_object_or_404(
        CharacterClass.objects.all(),
        slug=character_class_slug)

    assert isinstance(character_class, CharacterClass)

    # fetch primary variant, this is independent of rulebook selected
    try:
        primary_variant = CharacterClassVariant.objects.select_related(
            'rulebook', 'rulebook__dnd_edition',
        ).filter(
            character_class=character_class,
        ).order_by('-rulebook__dnd_edition__core', '-rulebook__published')[0]
    except Exception:
        primary_variant = None

    # if rulebook is supplied, select find this variant
    if rulebook_slug and rulebook_id:
        # use canonical link in head as this is more or less duplicated content
        use_canonical_link = True
        selected_variant = get_object_or_404(
            CharacterClassVariant.objects.select_related(
                'rulebook', 'character_class', 'rulebook__dnd_edition'),
            character_class__slug=character_class_slug,
            rulebook__pk=rulebook_id)

        # possible malformed/changed slug
        if rulebook_slug != selected_variant.rulebook.slug:
            return permanent_redirect_object(request, selected_variant)

        # selected variant is primary! Redirect to canonical url
        if selected_variant == primary_variant:
            return permanent_redirect_view(
                request, character_class_detail, kwargs={
                    'character_class_slug': character_class_slug}
            )
    else:
        # this is canonical, no need to specify it
        use_canonical_link = False
        selected_variant = primary_variant

    other_variants = [
        variant
        for variant
        in character_class.characterclassvariant_set.select_related(
            'rulebook', 'rulebook__dnd_edition', 'character_class').all()
        if variant != selected_variant
    ]

    if selected_variant:
        required_races = selected_variant.required_races.select_related('race', 'race__rulebook').all()
        required_skills = selected_variant.required_skills.select_related('skill').all()
        required_feats = selected_variant.required_feats.select_related('feat', 'feat__rulebook').all()
        display_3e_warning = is_3e_edition(selected_variant.rulebook.dnd_edition)
    else:
        required_races = ()
        required_skills = ()
        required_feats = ()
        display_3e_warning = False

    navigation = {} if display_3e_warning else power_navigation(character_class)
    levels = [(level, level_url(navigation, level))
              for level in range(1, navigation.get('maximum', 0) + 1)]
    return render_to_response('dnd/character_classes/character_class_detail.html',
                              {
                                  'character_class': character_class,
                                  'power_levels': levels,
                                  'power_navigation': navigation,
                                  'has_auras': not display_3e_warning and AuraDetail.objects.filter(
                                      character_class=character_class, entry__kind='auras').exists(),
                                  'request': request,
                                  'i_like_it_url': request.build_absolute_uri(),
                                  'inaccurate_url': request.build_absolute_uri(),
                                  'selected_variant': selected_variant,
                                  'required_races': required_races,
                                  'required_skills': required_skills,
                                  'required_feats': required_feats,
                                  'other_variants': other_variants,
                                  'use_canonical_link': use_canonical_link,
                                  'display_3e_warning': display_3e_warning,
                              }, context_instance=RequestContext(request), )


@menu_item(MenuItem.CHARACTER_OPTIONS)
@submenu_item(MenuItem.CharacterOptions.CLASSES)
def character_class_spells(request, character_class_slug, level):
    character_class = get_object_or_404(CharacterClass,
                                        slug=character_class_slug)

    navigation = power_navigation(character_class)
    if 1 <= int(level) <= navigation.get('maximum', 0):
        return HttpResponsePermanentRedirect(level_url(navigation, level, request.GET))
    if navigation:
        return HttpResponsePermanentRedirect(character_class.get_absolute_url() + '#class-powers')

    spell_list = Spell.objects.filter(
        spellclasslevel__character_class=character_class.id,
        spellclasslevel__level=level).select_related(
        'rulebook',
        'rulebook__dnd_edition',
        'school')

    paginator = DndPaginator(spell_list, request)

    return render_to_response('dnd/character_classes/character_class_spells.html',
                              {
                                  'character_class': character_class,
                                  'spell_list': paginator.items(),
                                  'paginator': paginator,
                                  'level': level,
                                  'request': request, }, context_instance=RequestContext(request),
    )


@menu_item(MenuItem.CHARACTER_OPTIONS)
@submenu_item(MenuItem.CharacterOptions.CLASSES)
def character_classes_in_rulebook(request, rulebook_slug, rulebook_id):
    rulebook = get_object_or_404(Rulebook, pk=rulebook_id)
    if not rulebook.slug == rulebook_slug:
        return permanent_redirect_view(request, 'character_classes_in_rulebook',
                                       kwargs={
                                           'rulebook_slug': rulebook.slug,
                                           'rulebook_id': rulebook_id, })

    class_ids = rulebook.characterclassvariant_set.values_list('character_class_id', flat=True)
    class_list = search_book_names(CharacterClass.objects.filter(pk__in=class_ids), request)
    paginator = DndPaginator(class_list, request)

    return render_to_response('dnd/character_classes/character_classes_in_rulebook.html',
                              {
                                  'rulebook': rulebook,
                                  'class_list': paginator.items(),
                                  'paginator': paginator,
                                  'request': request,
                                  'display_3e_warning': is_3e_edition(rulebook.dnd_edition),
                              }, context_instance=RequestContext(request), )
