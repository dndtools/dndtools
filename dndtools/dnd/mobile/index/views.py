# -*- coding: utf-8 -*-
from django.shortcuts import render_to_response
from django.template import RequestContext
from dnd.menu import menu_item
from dnd.views import get_home_news_entries


@menu_item("home")
def index_mobile(request):
    recent_news_entries, legacy_news_entries = get_home_news_entries(request)

    response = render_to_response('dnd/mobile/index/index.html',
                                  {
                                      'request': request,
                                      'recent_news_entries': recent_news_entries,
                                      'legacy_news_entries': legacy_news_entries,
                                      'newsEntries': legacy_news_entries,
                                  },
                                  context_instance=RequestContext(request), )

    return response
