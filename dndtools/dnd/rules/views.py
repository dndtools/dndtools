# -*- coding: utf-8 -*-
from django.shortcuts import render, render_to_response, get_object_or_404
from django.template import RequestContext
from django.urls import reverse
from dnd.character_classes.power_lists import powers_of_mantle_rule
from dnd.dnd_paginator import DndPaginator
from dnd.filters import RuleFilter
from dnd.menu import menu_item, MenuItem, submenu_item
from dnd.views import permanent_redirect_object
from dnd.models import CharacterClass, Race, Rule, RuleCondition
from dnd.views import is_3e_edition


_CLASS_SLUGS = (
    'barbarian', 'bard', 'cleric', 'druid', 'fighter', 'monk',
    'paladin', 'ranger', 'rogue', 'sorcerer', 'wizard',
)
_RACE_NAMES = (
    'Human', 'Dwarf', 'Elf', 'Gnome', 'Half-Elf', 'Half-Orc', 'Halfling',
)


def _catalog_links():
    classes = {
        slug: reverse('character_class_detail', kwargs={'character_class_slug': slug})
        for slug in _CLASS_SLUGS
    }
    classes.update({
        character_class.slug: character_class.get_absolute_url()
        for character_class in CharacterClass.objects.filter(slug__in=_CLASS_SLUGS)
    })

    races = {}
    for name in _RACE_NAMES:
        key = name.lower().replace(' ', '_').replace('-', '_')
        race = (
            Race.objects.filter(name=name)
            .select_related('rulebook')
            .order_by('rulebook_id', 'id')
            .first()
        )
        if race is not None:
            races[key] = race.get_absolute_url()
        else:
            races[key] = '%s?name=%s&_filter=1' % (
                reverse('race_index'), name.replace(' ', '+'))
    return {'classes': classes, 'races': races}


@menu_item(MenuItem.RULEBOOKS)
@submenu_item(MenuItem.Rulebooks.RULES)
def condition_list(request):
    return render(request, 'dnd/rules/condition_list.html', {
        'conditions': RuleCondition.objects.all(),
    })


@menu_item(MenuItem.RULEBOOKS)
@submenu_item(MenuItem.Rulebooks.ALIGNMENT_DESCRIPTION)
def alignment_and_description(request):
    return render(request, 'dnd/rules/alignment_and_description.html', {
        'catalog': _catalog_links(),
    })


@menu_item(MenuItem.RULEBOOKS)
@submenu_item(MenuItem.Rulebooks.RULES)
def condition_detail(request, condition_id):
    return render(request, 'dnd/rules/condition_detail.html', {
        'condition': get_object_or_404(RuleCondition, pk=condition_id),
    })


@menu_item(MenuItem.RULEBOOKS)
@submenu_item(MenuItem.Rulebooks.RULES)
def rule_list(request):
    f = RuleFilter(request.GET, queryset=Rule.objects.all())

    form_submitted = 1 if '_filter' in request.GET else 0

    paginator = DndPaginator(f.qs, request)

    return render_to_response('dnd/rules/rule_list.html',
                              {
                                  'request': request,
                                  'rule_list': paginator.items(),
                                  'paginator': paginator,
                                  'filter': f,
                                  'form_submitted': form_submitted,
                              }, context_instance=RequestContext(request), )


@menu_item(MenuItem.RULEBOOKS)
@submenu_item(MenuItem.Rulebooks.RULES)
def rule_detail(request, rulebook_slug, rulebook_id, rule_slug, rule_id):
    rule = get_object_or_404(
        Rule.objects.select_related('rulebook', 'rulebook__dnd_edition'),
        pk=rule_id)
    if (rule.slug != rule_slug or
                unicode(rule.rulebook.id) != rulebook_id or
                rule.rulebook.slug != rulebook_slug):
        return permanent_redirect_object(request, rule)

    return render_to_response('dnd/rules/rule_detail.html',
                              {
                                  'rule': rule,
                                  'mantle_powers_url': powers_of_mantle_rule(rule),
                                  'rulebook': rule.rulebook,
                                  'request': request,
                                  'i_like_it_url': request.build_absolute_uri(),
                                  'inaccurate_url': request.build_absolute_uri(),
                                  'display_3e_warning': is_3e_edition(rule.rulebook.dnd_edition),
                              }, context_instance=RequestContext(request), )
