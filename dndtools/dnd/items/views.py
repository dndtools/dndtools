# Create your views here.
from math import ceil
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, render_to_response
from django.template.context import RequestContext
from dnd.menu import menu_item, submenu_item, MenuItem
from dnd.dnd_paginator import DndPaginator
from dnd.editorial import owner
from dnd.filters import ItemFilter, ItemInRulebookFilter
from dnd.item_requirements import active_row, presentation
from dnd.localization import localize_record
from dnd.models import Feat, Rulebook, Item, Spell
from dnd.utilities import int_with_commas
from dnd.views import is_3e_edition, permanent_redirect_view, permanent_redirect_object


@menu_item(MenuItem.ITEMS)
@submenu_item(MenuItem.Items.MAGICAL)
def item_index(request):
    f = ItemFilter(request.GET, queryset=Item.objects.select_related(
        'rulebook', 'rulebook__dnd_edition', 'body_slot', 'property').distinct())

    paginator = DndPaginator(f.qs, request)

    form_submitted = 1 if '_filter' in request.GET else 0

    return render_to_response('dnd/items/item_index.html',
                              {
                                  'request': request,
                                  'item_list': paginator.items(),
                                  'paginator': paginator,
                                  'filter': f,
                                  'form_submitted': form_submitted,
                              }, context_instance=RequestContext(request), )


@menu_item(MenuItem.ITEMS)
@submenu_item(MenuItem.Items.MAGICAL)
def item_list_by_rulebook(request):
    rulebook_list = Rulebook.objects.select_related('dnd_edition').all()

    paginator = DndPaginator(rulebook_list, request)

    return render_to_response('dnd/items/item_list_by_rulebook.html',
                              {
                                  'request': request,
                                  'rulebook_list': paginator.items(),
                                  'paginator': paginator,
                              }, context_instance=RequestContext(request), )


@menu_item(MenuItem.ITEMS)
@submenu_item(MenuItem.Items.MAGICAL)
def items_in_rulebook(request, rulebook_slug, rulebook_id):
    rulebook = get_object_or_404(Rulebook, pk=rulebook_id)
    if not rulebook.slug == rulebook_slug:
        return permanent_redirect_view(request, 'items_in_rulebook',
                                       kwargs={
                                           'rulebook_slug': rulebook.slug,
                                           'rulebook_id': rulebook_id, })

    f = ItemInRulebookFilter(
        request.GET,
        queryset=rulebook.item_set.select_related(
            'rulebook', 'rulebook__dnd_edition', 'body_slot', 'property').distinct(),
    )
    paginator = DndPaginator(f.qs, request)
    form_submitted = 1 if '_filter' in request.GET else 0

    return render_to_response('dnd/items/items_in_rulebook.html',
                              {
                                  'rulebook': rulebook,
                                  'item_list': paginator.items(),
                                  'paginator': paginator,
                                  'filter': f,
                                  'form_submitted': form_submitted,
                                  'request': request,
                                  'display_3e_warning': is_3e_edition(rulebook.dnd_edition),
                              }, context_instance=RequestContext(request), )


@menu_item(MenuItem.ITEMS)
@submenu_item(MenuItem.Items.MAGICAL)
def item_detail(request, rulebook_slug, rulebook_id, item_slug, item_id):
    item = get_object_or_404(Item.objects.select_related(
        'rulebook', 'rulebook__dnd_edition', 'body_slot', 'aura',
        'activation', 'property', 'synergy_prerequisite', 'creation_requirements',
    ).prefetch_related(
        Prefetch('required_feats', queryset=Feat.objects.select_related('rulebook')),
        Prefetch('required_spells', queryset=Spell.objects.select_related('rulebook')),
    ), pk=item_id)
    assert isinstance(item, Item)

    if (item.slug != item_slug or
                unicode(item.rulebook.id) != rulebook_id or
                item.rulebook.slug != rulebook_slug):
        return permanent_redirect_object(request, item)

    structured = active_row(item)
    localize_record(request, item)
    required_feats = item.required_feats.all()
    required_spells = item.required_spells.all()
    prerequisites = [(feat, False) for feat in required_feats]
    prerequisites.extend((spell, True) for spell in required_spells)
    # Free text can encode alternatives and citations. Only explicit relations become links.
    required_extra = item.required_extra.strip()
    prerequisites_end = '' if required_extra.endswith(('.', '!', '?', '…')) else '.'

    cost_to_create = item.cost_to_create
    # calculate CTC
    if not cost_to_create:
        if item.price_gp and not item.price_bonus:
            cost_to_create = "%s gp, %s XP, %d day(s)" % (
                int_with_commas(ceil(item.price_gp / 2.0)), int_with_commas(ceil(item.price_gp / 25.0)),
                ceil(item.price_gp / 1000.0))
        elif not item.price_gp and item.price_bonus:
            cost_to_create = "Varies"
    if cost_to_create:
        cost_to_create = cost_to_create.removesuffix('.')

    return render_to_response('dnd/items/item_detail.html',
                              {
                                  'item': item,
                                  'aura_schools': item.aura_schools.all(),
                                  'structured_requirements': presentation(
                                      structured, include_portuguese=request.LANGUAGE_CODE == 'pt-br',
                                  ) if structured else None,
                                  'prerequisites': prerequisites,
                                  'required_extra': required_extra,
                                  'prerequisites_end': prerequisites_end,
                                  'can_edit_item': owner(request.user),
                                  'cost_to_create': cost_to_create,
                                  'rulebook': item.rulebook,
                                  'request': request,
                                  # enum
                                  'ItemType': Item.ItemType,
                                  'i_like_it_url': request.build_absolute_uri(),
                                  'inaccurate_url': request.build_absolute_uri(),
                                  'display_3e_warning': is_3e_edition(item.rulebook.dnd_edition),
                              },
                              context_instance=RequestContext(request), )
