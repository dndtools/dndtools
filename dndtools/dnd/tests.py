from io import BytesIO
import json
import re
from datetime import date
from hashlib import sha256
from html import unescape
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from types import SimpleNamespace

from PIL import Image
from axes.models import AccessAttempt
from django.conf import settings
from django.contrib.auth.models import Permission, User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, RequestFactory, SimpleTestCase, TestCase
from django.test.utils import override_settings
from django.urls import reverse
from django.utils.crypto import get_random_string
from django.utils.html import strip_tags

from dnd.models import (
    CharacterClass, CharacterClassVariant, DndEdition, Domain, DomainVariant, Feat, FeatCategory,
    Item, ItemActivationType, ItemAuraType, ItemProperty, ItemSlot, Monster, MonsterSubtype, MonsterType,
    PublishedTranslation, Race, RaceSize,
    NewsEntry, RuleCondition, Rulebook, Spell, SpellClassLevel, SpellDescriptor, SpellDomainLevel, SpellSchool, StaticPage,
    SupplementalEntry, TextFeatPrerequisite,
)
from dnd.templatetags.versioned_static import versioned_static
from dnd.templatetags.discussion_tags import record_discussions
from dnd.security import _tunnel_peers, axes_client_ip, axes_lockout_parameters
from dnd.templatetags.catalog_html import safe_catalog_html
from dndproject import settings as project_settings


class ForumNavigationTests(TestCase):
    @override_settings(FORUM_ENABLED=False)
    def test_forum_link_is_hidden_without_local_forum(self):
        self.assertNotContains(self.client.get('/'), 'class="forum-nav-link"')
        self.assertNotContains(self.client.get('/'), '/forum/app.php/my-dnd')

    @override_settings(FORUM_ENABLED=True)
    def test_forum_link_uses_local_gateway_in_both_languages(self):
        self.assertContains(self.client.get('/'), 'class="forum-nav-link" href="/forum/">Forum</a>')
        self.assertContains(self.client.get('/pt-br/'), 'class="forum-nav-link" href="/forum/">Fórum</a>')
        self.assertContains(self.client.get('/'), 'href="/forum/app.php/my-dnd"')
        self.assertContains(self.client.get('/pt-br/'), 'href="/forum/app.php/my-dnd"')


class RecordDiscussionTests(TestCase):
    @override_settings(FORUM_ENABLED=True)
    def test_widget_uses_canonical_record_and_skips_lists(self):
        request = SimpleNamespace(resolver_match=SimpleNamespace(url_name='spell_detail'), LANGUAGE_CODE='en-us')
        result = record_discussions({'request': request, 'spell': SimpleNamespace(pk=2474)})
        self.assertEqual(result, {'discussion_kind': 'spell', 'discussion_id': 2474, 'discussion_language': 'en-us'})
        from django.template.loader import render_to_string
        self.assertIn('/forum/app.php/my-dnd/save/spell/2474?dnd_lang=en-us',
                      render_to_string('dnd/discussions/widget.html', result))
        request.LANGUAGE_CODE = 'pt-br'
        self.assertEqual(record_discussions({'request': request, 'spell': SimpleNamespace(pk=2474)}), {
            'discussion_kind': 'spell', 'discussion_id': 2474, 'discussion_language': 'pt-br',
        })
        request.resolver_match.url_name = 'spell_index'
        self.assertEqual(record_discussions({'request': request}), {})

        request.resolver_match.url_name = 'skill_variant_detail'
        self.assertEqual(record_discussions({
            'request': request, 'skill': SimpleNamespace(pk=5),
            'selected_variant': SimpleNamespace(pk=19),
        }), {'discussion_kind': 'skill_variant', 'discussion_id': 19, 'discussion_language': 'pt-br'})

        request.resolver_match.url_name = 'character_class_variant_detail'
        self.assertEqual(record_discussions({
            'request': request, 'character_class': SimpleNamespace(pk=7),
            'selected_variant': SimpleNamespace(pk=23),
        }), {'discussion_kind': 'character_class_variant', 'discussion_id': 23, 'discussion_language': 'pt-br'})

    @override_settings(FORUM_ENABLED=False)
    def test_widget_is_hidden_without_forum(self):
        request = SimpleNamespace(resolver_match=SimpleNamespace(url_name='feat_detail'))
        self.assertEqual(record_discussions({'request': request, 'feat': SimpleNamespace(pk=1)}), {})

    def test_metadata_rejects_unknown_kind_and_missing_record(self):
        self.assertEqual(self.client.get('/forum-record/not-a-record/1/').status_code, 404)
        self.assertEqual(self.client.get('/forum-record/spell/999999999/').status_code, 404)

    def test_metadata_exposes_only_one_record_name_and_path(self):
        record = SimpleNamespace(name='Test spell', get_absolute_url=lambda: '/spells/test--1/')
        with patch('dnd.discussions.get_object_or_404', return_value=record):
            response = self.client.get('/forum-record/spell/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'name': 'Test spell', 'path': '/spells/test--1/'})

    def test_variant_metadata_uses_the_source_specific_name(self):
        class Variant:
            def __str__(self):
                return 'Appraise variant (Player Handbook)'

            def get_absolute_url(self):
                return '/skills/player-handbook--1/appraise/'

        with patch('dnd.discussions.get_object_or_404', return_value=Variant()):
            response = self.client.get('/forum-record/skill_variant/2/')
        self.assertEqual(response.json(), {
            'name': 'Appraise variant (Player Handbook)',
            'path': '/skills/player-handbook--1/appraise/',
        })


@override_settings(DEBUG=False)
class ErrorPageTests(SimpleTestCase):
    def test_returns_a_localized_404_with_a_catalog_link(self):
        cases = (
            ('/missing-page/', None, 'pt-BR,pt;q=0.9', 'pt-br', 'Página não encontrada', '/pt-br/'),
            ('/missing-page/', 'pt-br', 'en-US', 'pt-br', 'Página não encontrada', '/pt-br/'),
            ('/missing-page/', 'en-us', 'pt-BR', 'en-us', 'Page not found', '/'),
            ('/pt-br/missing-page/', 'en-us', 'en-US', 'pt-br', 'Página não encontrada', '/pt-br/'),
        )
        for path, cookie, browser, language, title, home in cases:
            with self.subTest(path=path, cookie=cookie):
                client = Client()
                if cookie:
                    client.cookies[settings.LANGUAGE_COOKIE_NAME] = cookie
                page = client.get(path, HTTP_ACCEPT_LANGUAGE=browser)
                self.assertContains(page, f'<h1>{title}</h1>', status_code=404)
                self.assertContains(page, f'<html lang="{language}">', status_code=404)
                self.assertContains(page, f'class="error-action" href="{home}"', status_code=404)
                self.assertEqual(page['Content-Language'], language)
                self.assertIn('no-store', page['Cache-Control'])

    def test_language_switch_preserves_the_missing_path(self):
        page = self.client.get(reverse('switch_language'), {
            'language': 'en-us', 'next': '/pt-br/missing-page/',
        }, HTTP_ACCEPT_LANGUAGE='pt-BR', follow=True)
        self.assertEqual(page.redirect_chain, [('/missing-page/', 302)])
        self.assertContains(page, '<h1>Page not found</h1>', status_code=404)


class AdminSecurityTests(TestCase):
    def test_legacy_admin_redirects_to_configured_index_without_caching(self):
        index = reverse('admin:index')
        legacy_paths = ['/admin']
        if index != '/admin/':
            legacy_paths.append('/admin/')
        for path in legacy_paths:
            with self.subTest(path=path):
                response = self.client.get(path, {'next': '/spells/'})
                self.assertRedirects(response, index, fetch_redirect_response=False)
                self.assertIn('no-store', response['Cache-Control'])

    @override_settings(ACCESS_REQUIRED=True)
    def test_legacy_admin_still_requires_access_at_destination(self):
        response = self.client.get('/admin', follow=True)
        self.assertEqual(response.redirect_chain, [(reverse('admin:index'), 302)])
        self.assertContains(response, 'Access authentication required.', status_code=403)

    def test_custom_route_and_report_only_csp(self):
        login = reverse('admin:login')
        self.assertEqual(login, '/' + settings.ADMIN_URL + 'login/')
        response = self.client.get(login)
        self.assertEqual(response['Cache-Control'], 'no-store')
        self.assertIn('Content-Security-Policy-Report-Only', response)
        self.assertNotIn('Content-Security-Policy', response)

    def test_cf_ip_requires_trusted_peer_and_valid_address(self):
        _tunnel_peers.cache_clear()
        factory = RequestFactory()
        request = factory.post('/' + settings.ADMIN_URL + 'login/',
                               REMOTE_ADDR='198.51.100.8', HTTP_CF_CONNECTING_IP='203.0.113.10')
        with patch('dnd.security.socket.getaddrinfo', return_value=[(2, 1, 6, '', ('172.20.0.2', 0))]):
            self.assertIsNone(axes_client_ip(request))
            self.assertEqual(axes_lockout_parameters(request, {}), ['username'])
            request.META['REMOTE_ADDR'] = '172.20.0.2'
            self.assertEqual(axes_client_ip(request), '203.0.113.10')
            self.assertEqual(axes_lockout_parameters(request, {}), ['username', 'ip_address'])
            request.META['HTTP_CF_CONNECTING_IP'] = '203.0.113.10, 198.51.100.8'
            self.assertIsNone(axes_client_ip(request))
        self.assertEqual(axes_lockout_parameters(SimpleNamespace(ip_address='203.0.113.10'), {}),
                         ['username', 'ip_address'])

    def test_cf_ip_limits_multiple_usernames_without_blocking_another_ip(self):
        _tunnel_peers.cache_clear()
        login = reverse('admin:login')
        with patch('dnd.security.socket.getaddrinfo', return_value=[(2, 1, 6, '', ('172.20.0.2', 0))]):
            for index in range(4):
                response = Client().post(login, {'username': 'invalid-%d' % index, 'password': 'wrong'},
                                         REMOTE_ADDR='172.20.0.2', HTTP_CF_CONNECTING_IP='203.0.113.10')
                self.assertEqual(response.status_code, 200)
            blocked = Client().post(login, {'username': 'invalid-4', 'password': 'wrong'},
                                    REMOTE_ADDR='172.20.0.2', HTTP_CF_CONNECTING_IP='203.0.113.10')
            self.assertEqual(blocked.status_code, 429)
            self.assertTrue(AccessAttempt.objects.filter(ip_address='203.0.113.10').exists())
            other = Client().post(login, {'username': 'invalid-other', 'password': 'wrong'},
                                  REMOTE_ADDR='172.20.0.2', HTTP_CF_CONNECTING_IP='203.0.113.11')
            self.assertEqual(other.status_code, 200)

    def test_login_is_branded_uncached_and_requires_csrf(self):
        login = reverse('admin:login')
        client = Client(enforce_csrf_checks=True)
        page = client.get(login)
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'Catalog administration')
        self.assertContains(page, 'css/admin-login.css?v=')
        self.assertEqual(page['Cache-Control'], 'no-store')
        self.assertEqual(client.post(login, {'username': 'someone', 'password': 'wrong'}).status_code, 403)

    def test_five_failures_lock_username_across_clients(self):
        login = reverse('admin:login')
        User.objects.create_superuser(username='editor', email='editor@example.test', password='Long-test-password-123')
        first = Client()
        for attempt in range(4):
            response = first.post(login, {'username': 'editor', 'password': 'wrong'}, HTTP_USER_AGENT='agent-%d' % attempt)
            self.assertEqual(response.status_code, 200)
        fifth = Client().post(login, {'username': 'editor', 'password': 'wrong'}, HTTP_USER_AGENT='another-agent')
        self.assertEqual(fifth.status_code, 429)
        self.assertContains(fifth, 'Too many login attempts', status_code=429)
        self.assertEqual(fifth['Cache-Control'], 'no-store')
        self.assertTrue(AccessAttempt.objects.filter(username='editor').exists())
        self.assertFalse(AccessAttempt.objects.filter(username='editor').exclude(ip_address__isnull=True).exists())
        self.assertFalse(AccessAttempt.objects.filter(username='editor', post_data__contains='wrong').exists())
        self.assertEqual(Client().post(login, {'username': 'editor', 'password': 'Long-test-password-123'}).status_code, 429)
        self.assertEqual(Client().get(login).status_code, 200)
        User.objects.create_superuser(username='another-editor', email='another@example.test', password='Long-test-password-456')
        self.assertEqual(Client().post(login, {'username': 'another-editor', 'password': 'Long-test-password-456'}).status_code, 302)

    def test_valid_admin_login_and_password_policy(self):
        User.objects.create_superuser(username='editor', email='editor@example.test', password='Long-test-password-123')
        self.assertEqual(self.client.post(reverse('admin:login'), {'username': 'editor', 'password': 'Long-test-password-123'}).status_code, 302)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 200)
        with self.assertRaises(ValidationError):
            validate_password('short')
        with self.assertRaises(ValidationError):
            validate_password('K7!' + 'a' * 4)
        validate_password('K7!' + 'a' * 5)

    def test_workspace_links_follow_model_permissions(self):
        editor = User.objects.create_user(username='book-editor', is_staff=True)
        editor.user_permissions.add(Permission.objects.get(
            content_type__app_label='dnd', codename='view_rulebook'))
        self.client.force_login(editor)
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Catalog workspace')
        self.assertContains(response, 'css/admin-workspace.css?v=')
        self.assertContains(response, reverse('admin:dnd_rulebook_changelist'))
        self.assertNotContains(response, reverse('admin:dnd_rulebook_add'))
        self.assertNotContains(response, reverse('admin:dnd_spell_changelist'))
        self.assertEqual(self.client.get(reverse('admin:dnd_spell_changelist')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:dnd_rulebook_add')).status_code, 403)

    def test_workspace_explains_missing_permissions(self):
        editor = User.objects.create_user(username='unassigned-editor', is_staff=True)
        self.client.force_login(editor)
        response = self.client.get(reverse('admin:index'))
        self.assertContains(response, 'You don’t have permission to view or edit anything.')
        self.assertNotContains(response, 'workspace-card-actions')


class CatalogSmokeTests(TestCase):
    def _item_statistics(self, response):
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        summary = re.search(r'<dl\b[^>]*\bclass="item-statistics"[^>]*>(.*?)</dl>', html, re.S)
        self.assertIsNotNone(summary, 'Item detail should contain a statistics definition list.')
        return {
            label.strip(): ' '.join(unescape(strip_tags(value)).split())
            for label, value in re.findall(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', summary[1], re.S)
        }

    @override_settings(PUBLIC_HOST='dndtools.quest')
    def test_sitemap_uses_public_domain_and_contains_catalog_entries(self):
        character_class = CharacterClass.objects.create(name='Test Wizard', slug='test-wizard', prestige=False)
        variant = CharacterClassVariant.objects.create(
            character_class=character_class, rulebook=self.spell.rulebook)
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn('<loc>https://dndtools.quest/</loc>', content)
        self.assertIn('<loc>https://dndtools.quest/spells/</loc>', content)
        self.assertIn('<loc>https://dndtools.quest%s</loc>' % self.spell.get_absolute_url(), content)
        self.assertIn('<loc>https://dndtools.quest%s</loc>' % character_class.get_absolute_url(), content)
        self.assertNotIn('<loc>https://dndtools.quest%s</loc>' % variant.get_absolute_url(), content)
        self.assertNotIn('example.com', content)

    @override_settings(PUBLIC_HOST='dndtools.quest')
    def test_catalog_listing_is_indexable_but_filtered_view_and_search_are_not(self):
        listing = self.client.get('/spells/')
        self.assertEqual(listing.status_code, 200)
        self.assertContains(listing, '<link rel="canonical" href="https://dndtools.quest/spells/">', html=True)
        self.assertNotIn('name="robots" content="noindex', listing.content.decode())
        self.assertContains(listing, 'hreflang="pt-BR"')
        filtered = self.client.get('/spells/', {'name': 'Ember'})
        self.assertContains(filtered, '<meta name="robots" content="noindex, follow">', html=True)
        search = self.client.get('/search/', {'q': 'Ember'})
        self.assertContains(search, '<meta name="robots" content="noindex, follow">', html=True)

    @override_settings(PUBLIC_HOST='dndtools.quest')
    def test_detail_has_absolute_canonical_and_breadcrumb_data(self):
        response = self.client.get(self.spell.get_absolute_url())
        self.assertContains(response, 'href="https://dndtools.quest%s"' % self.spell.get_absolute_url())
        scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                             response.content.decode(), re.DOTALL)
        breadcrumbs = [json.loads(script) for script in scripts if json.loads(script)['@type'] == 'BreadcrumbList']
        self.assertEqual(len(breadcrumbs), 1)
        self.assertEqual(breadcrumbs[0]['itemListElement'][-1]['item'],
                         'https://dndtools.quest' + self.spell.get_absolute_url())

    @override_settings(PUBLIC_HOST='dndtools.quest')
    def test_untranslated_portuguese_detail_points_to_english(self):
        response = self.client.get('/pt-br' + self.spell.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<meta name="robots" content="noindex, follow">', html=True)
        self.assertContains(response, '<link rel="canonical" href="https://dndtools.quest%s">' %
                            self.spell.get_absolute_url(), html=True)

    @override_settings(PUBLIC_HOST='dndtools.quest')
    def test_book_data_escapes_script_markup(self):
        Rulebook.objects.filter(pk=self.spell.rulebook_id).update(
            name='</script><script>alert(1)</script>')
        response = self.client.get(self.spell.rulebook.get_absolute_url())
        content = response.content.decode()
        scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', content, re.DOTALL)
        books = [json.loads(script) for script in scripts if json.loads(script)['@type'] == 'Book']
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0]['name'], '</script><script>alert(1)</script>')
        self.assertNotIn('<script>alert(1)</script>', content)

    def test_crawlers_can_discover_catalog_without_legacy_feed(self):
        robots = self.client.get('/robots.txt')
        self.assertEqual(robots.status_code, 200)
        self.assertIn('text/plain', robots['Content-Type'])
        self.assertIn('no-store', robots['Cache-Control'])
        self.assertContains(robots, 'Allow: /')
        self.assertContains(robots, 'Sitemap: https://dndtools.quest/sitemap.xml')
        self.assertEqual(self.client.get('/rss.xml').status_code, 404)
        sitemap = self.client.get('/sitemap.xml')
        self.assertEqual(sitemap.status_code, 200)
        self.assertContains(sitemap, self.spell.get_absolute_url())

    @classmethod
    def setUpTestData(cls):
        edition = DndEdition.objects.create(
            name='3.5 Core', system='DnD 3.5', slug='core-35', core=True)
        book = Rulebook.objects.create(
            dnd_edition=edition, name='Test Handbook', abbr='TH', slug='test-handbook')
        school = SpellSchool.objects.create(name='Evocation', slug='evocation')
        cls.spell = Spell.objects.create(
            rulebook=book, school=school, name='Arcane Ember', slug='arcane-ember',
            description='A small flame appears.', verbal_component=True,
            somatic_component=False, material_component=False,
            arcane_focus_component=False, divine_focus_component=False,
            xp_component=False, meta_breath_component=False, true_name_component=False,
        )

    def test_home_detail_and_first_party_search(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        detail = self.client.get(self.spell.get_absolute_url())
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, 'Arcane Ember')
        search = self.client.get(reverse('search'), {'q': 'Ember', 'category': 'spells'})
        self.assertEqual(search.status_code, 200)
        self.assertContains(search, self.spell.get_absolute_url())
        self.assertContains(search, 'Arcane Ember')
        self.assertContains(self.client.get(reverse('search'), {'q': 'no match'}), 'No matches')

    def test_admin_lists_filters_and_choices_show_catalog_names(self):
        descriptor = SpellDescriptor.objects.create(name='Fire', slug='fire')
        size = RaceSize.objects.create(name='Large', order=2)
        monster_type = MonsterType.objects.create(name='Magical Beast', slug='magical-beast')
        subtype = MonsterSubtype.objects.create(name='Extraplanar', slug='extraplanar')
        wizard = CharacterClass.objects.create(name='Wizard', slug='wizard', prestige=False)
        variant = CharacterClassVariant.objects.create(character_class=wizard, rulebook=self.spell.rulebook)
        domain = Domain.objects.create(name='Fire', slug='fire')
        domain_variant = DomainVariant.objects.create(domain=domain, rulebook=self.spell.rulebook)
        self.assertEqual(str(variant), 'Wizard variant (Test Handbook)')
        self.assertEqual(str(domain_variant), 'Fire variant (Test Handbook)')
        editor = User.objects.create_superuser(settings.ADMINS[0][0], settings.ADMINS[0][1], get_random_string(20))
        self.client.force_login(editor)
        choices = (
            ('admin:dnd_monster_add', (self.spell.rulebook, size, monster_type, subtype)),
            ('admin:dnd_spell_add', (descriptor, self.spell.rulebook, self.spell.school)),
        )
        for view, objects in choices:
            response = self.client.get(reverse(view))
            self.assertEqual(response.status_code, 200)
            for obj in objects:
                with self.subTest(view=view, model=type(obj).__name__):
                    self.assertContains(response, '<option value="%s">%s</option>' % (obj.pk, obj.name), html=True)
            self.assertNotRegex(response.content.decode(), r'\b[A-Z]\w* object \(')
        response = self.client.get(reverse('admin:dnd_characterclassvariant_changelist'))
        self.assertContains(response, 'Wizard')
        self.assertContains(response, 'Test Handbook')
        self.assertNotRegex(response.content.decode(), r'\b[A-Z]\w* object \(')

    def test_public_item_relations_show_names_instead_of_object_ids(self):
        slot = ItemSlot.objects.create(name='Shield', slug='shield')
        aura = ItemAuraType.objects.create(name='Moderate', slug='moderate')
        activation = ItemActivationType.objects.create(name='Command word', slug='command-word')
        feat = Feat.objects.create(rulebook=self.spell.rulebook, name='Craft Magic Arms and Armor',
                                   slug='craft-arms', description='Craft items.', benefit='Create equipment.')
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Absorbing Shield',
                                   slug='absorbing-shield', type=Item.ItemType.MAGIC,
                                   body_slot=slot, aura=aura, activation=activation,
                                   caster_level=7, price_gp=10000, description='A silver shield.')
        item.aura_schools.add(self.spell.school)
        item.required_feats.add(feat)
        item.required_spells.add(self.spell)
        response = self.client.get(item.get_absolute_url())
        for name in ('Absorbing Shield', 'Shield', 'Moderate', 'Command word',
                     'Evocation', 'Craft Magic Arms and Armor', 'Arcane Ember'):
            self.assertContains(response, name)
        self.assertNotRegex(response.content.decode(), r'\b[A-Z]\w* object \(')

    def test_item_detail_uses_one_period_for_source_costs_and_prerequisites(self):
        feat = Feat.objects.create(rulebook=self.spell.rulebook, name='Craft Magic Arms and Armor',
                                   slug='craft-arms', description='Craft items.', benefit='Create equipment.')
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Test Armor', slug='test-armor',
                                   type=Item.ItemType.ENHANCEMENT, description='Protective armor.')
        item.required_feats.add(feat)
        for suffix in ('.', ''):
            item.required_extra = 'heroism or empty mind (EPH 99)' + suffix
            item.cost_to_create = '1,500 gp, 120 XP, 3 days' + suffix
            item.save(update_fields=['required_extra', 'cost_to_create'])
            for path in (item.get_absolute_url(), '/pt-br' + item.get_absolute_url(),
                         item.get_absolute_url_mobile(), '/pt-br' + item.get_absolute_url_mobile()):
                with self.subTest(path=path, suffix=suffix):
                    response = self.client.get(path, follow=True)
                    self.assertEqual(response.status_code, 200)
                    if '/m/' in path:
                        self.assertEqual(response.redirect_chain, [(path.replace('/m/', '/'), 301)])
                    content = response.content.decode()
                    self.assertRegex(content, r'Craft Magic Arms and Armor</a>,\s*heroism or empty mind \(EPH 99\)\.')
                    self.assertIn('1,500 gp, 120 XP, 3 days.', content)
                    self.assertNotIn('EPH 99)..', content)
                    self.assertNotIn('3 days..', content)

    def test_item_detail_preserves_requirement_logic_and_links_by_record(self):
        from dnd.editorial import source_digest

        feat = Feat.objects.create(rulebook=self.spell.rulebook, name='Test Craft', slug='test-craft',
                                   description='Craft items.', benefit='Create equipment.')
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Test Armor', slug='test-armor',
                                   type=Item.ItemType.ENHANCEMENT, description='Protective armor.')
        item.required_feats.add(feat)
        item.required_spells.add(self.spell)
        reviewer = User.objects.create(username='prerequisite_reviewer')
        for related, name, digest in (
            (feat, 'Criar Equipamento', source_digest(feat, translation=True)),
            (self.spell, 'Tradução desatualizada', '0' * 64),
        ):
            PublishedTranslation.objects.create(resource=related._meta.object_name, target_pk=related.pk,
                                                locale='pt-br', payload={'name': name}, source_digest=digest,
                                                author=reviewer, reviewer=reviewer)

        path, feat_path, spell_path = (obj.get_absolute_url() for obj in (item, feat, self.spell))
        for original, translated in (
            ('Cloud form and still mind (TH 16).', 'Cloud form e still mind (TH 16).'),
            ('Cloud form or still mind (TH 16).', 'Cloud form ou still mind (TH 16).'),
            ('Still mind and (cloud form or spark) (TH 16).', 'Still mind e (cloud form ou spark) (TH 16).'),
        ):
            with self.subTest(original=original):
                item.required_extra = original
                item.save(update_fields=['required_extra'])
                PublishedTranslation.objects.update_or_create(
                    resource='Item', target_pk=item.pk, locale='pt-br',
                    defaults={'payload': {'required_extra': translated}, 'author': reviewer, 'reviewer': reviewer,
                              'source_digest': source_digest(item, translation=True)})
                english = self.client.get(path)
                self.assertContains(english, original)
                self.assertContains(english, f'href="{feat_path}"')
                self.assertContains(english, f'href="{spell_path}"')
                portuguese = self.client.get('/pt-br' + path)
                self.assertContains(portuguese, translated)
                self.assertContains(portuguese, f'<a href="/pt-br{feat_path}">Criar Equipamento</a>', html=True)
                self.assertContains(portuguese, '(Test Craft)')
                self.assertContains(portuguese, f'<a href="/pt-br{spell_path}" lang="en"><i>Arcane Ember</i></a>',
                                    html=True)
                self.assertNotContains(portuguese, 'Tradução desatualizada')

    def test_item_detail_separates_visual_intro_from_rules(self):
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Time Buttress', slug='time-buttress',
                                   type=Item.ItemType.ENHANCEMENT,
                                   visual_description='This shield seems to pulse with power.',
                                   description='The shield protects its bearer.')
        for path in (item.get_absolute_url(), '/pt-br' + item.get_absolute_url(),
                     item.get_absolute_url_mobile(), '/pt-br' + item.get_absolute_url_mobile()):
            with self.subTest(path=path):
                response = self.client.get(path, follow=True)
                self.assertEqual(response.status_code, 200)
                if '/m/' in path:
                    self.assertEqual(response.redirect_chain, [(path.replace('/m/', '/'), 301)])
                content = response.content.decode()
                self.assertRegex(content, r'<i>This shield seems to pulse with power\.</i>\s*</p>')
                self.assertIn('The shield protects its bearer.', content)
                self.assertNotIn('power. The shield protects', content)

    def test_item_detail_translation_preserves_english_and_translates_derived_fields(self):
        from dnd.editorial import source_digest

        item = Item.objects.create(rulebook=self.spell.rulebook, name='Original Shield', slug='original-shield',
                                   type=Item.ItemType.ENHANCEMENT,
                                   visual_description='An old shield.', description='It grants protection.',
                                   required_extra='An original requirement.', cost_to_create='2 days.')
        reviewer = User.objects.create(username='translation_reviewer')
        PublishedTranslation.objects.create(
            resource='Item', target_pk=item.pk, locale='pt-br',
            payload={'name': 'Escudo Original', 'visual_description': 'Um escudo antigo.',
                     'description': 'Concede proteção.', 'required_extra': 'Um requisito traduzido.',
                     'cost_to_create': '2 dias.'},
            source_digest=source_digest(item, translation=True), author=reviewer, reviewer=reviewer)
        original_path = item.get_absolute_url()
        translated = self.client.get('/pt-br' + original_path).content.decode()
        self.assertIn('<i>Um escudo antigo.</i>', translated)
        self.assertIn('Um requisito traduzido.', translated)
        self.assertIn('2 dias.', translated)
        self.assertNotIn('2 dias..', translated)
        english = self.client.get(original_path).content.decode()
        self.assertIn('<i>An old shield.</i>', english)
        self.assertIn('An original requirement.', english)
        self.assertIn('2 days.', english)
        item.refresh_from_db()
        self.assertEqual(item.description, 'It grants protection.')

    def test_item_language_switch_localizes_content_values_and_list(self):
        from dnd.editorial import source_digest

        reviewer = User.objects.create(username='item_translator')
        prop = ItemProperty.objects.create(name='Armor', slug='armor')
        aura = ItemAuraType.objects.create(name='Faint', slug='faint')
        activation = ItemActivationType.objects.create(name='Standard (command)', slug='standard-command')
        slot = ItemSlot.objects.create(name='held', slug='held')
        item = Item.objects.create(
            rulebook=self.spell.rulebook, name='Stamina', slug='stamina-test',
            page=15, type=Item.ItemType.ENHANCEMENT, property=prop, aura=aura,
            activation=activation, caster_level=5, aura_dc='17', price_gp=8000,
            visual_description='This armor looks sturdy.',
            description='It grants a +1 bonus.', required_extra='resistance.',
            cost_to_create='4,000 gp, 320 XP, 8 days.')
        item.aura_schools.add(self.spell.school)
        translations = (
            (prop, 'Armadura'), (aura, 'Fraca'),
            (activation, 'Padrão (comando)'), (slot, 'Empunhado'),
            (self.spell.school, 'Evocação'),
        )
        for obj, name in translations:
            PublishedTranslation.objects.create(
                resource=obj._meta.object_name, target_pk=obj.pk, locale='pt-br',
                payload={'name': name}, source_digest=source_digest(obj, translation=True),
                author=reviewer, reviewer=reviewer)
        PublishedTranslation.objects.create(
            resource='Item', target_pk=item.pk, locale='pt-br',
            payload={'name': 'Vigor', 'visual_description': 'Esta armadura parece resistente.',
                     'description': 'Ela concede um bônus de +1.',
                     'required_extra': 'resistência.',
                     'cost_to_create': '4.000 po, 320 XP, 8 dias.', 'aura_dc': '17'},
            source_digest=source_digest(item, translation=True),
            author=reviewer, reviewer=reviewer)

        path = item.get_absolute_url()
        english = self.client.get(path).content.decode()
        for value in ('Stamina', 'Enhancement', 'Armor', 'Faint', 'Evocation',
                      'Standard (command)', '+8,000 gp', '5th', 'DC&nbsp;17',
                      'This armor looks sturdy.', 'It grants a +1 bonus.',
                      '4,000 gp, 320 XP, 8 days.'):
            self.assertIn(value, english)
        switch = self.client.get('/language/', {'language': 'pt-br', 'next': path})
        self.assertEqual(switch['Location'], '/pt-br' + path)
        response_pt = self.client.get(switch['Location'])
        portuguese = response_pt.content.decode()
        self.assertEqual(self._item_statistics(response_pt)['Aura:'], 'Fraca · Evocação (CD 17)')
        self.assertRegex(portuguese, r'<h1\b[^>]*>\s*Vigor\s*</h1>')
        self.assertContains(response_pt, '<span lang="en">Stamina</span>', html=True)
        book = self.spell.rulebook
        self.assertContains(response_pt, f'href="/pt-br{book.get_absolute_url()}"')
        self.assertContains(response_pt, f'href="/pt-br{book.dnd_edition.get_absolute_url()}"')
        self.assertRegex(portuguese, r'Test Handbook</a>,\s*p\. 15')
        for value in ('Vigor', 'Aprimoramento', 'Armadura', 'Fraca', 'Evocação',
                      'Padrão (comando)', '+8.000 po', '5º', 'CD&nbsp;17',
                      '<i>Esta armadura parece resistente.</i>',
                      'Ela concede um bônus de +1.', '4.000 po, 320 XP, 8 dias.'):
            self.assertIn(value, portuguese)
        self.assertNotIn('This armor looks sturdy.', portuguese)
        self.assertNotIn('8 dias..', portuguese)
        self.assertNotIn('versão original em inglês', portuguese)
        listing = self.client.get('/pt-br/items/', {'name': 'Vigor', '_filter': '1'}).content.decode()
        self.assertIn('Vigor', listing)
        self.assertIn('8.000 po', listing)
        self.assertIn('<option value="held">Empunhado</option>', listing)
        self.assertIn('<option value="armor">Armadura</option>', listing)
        english_listing = self.client.get('/items/', {'name': 'Vigor', '_filter': '1'}).content.decode()
        self.assertNotIn('stamina-test--', english_listing)
        switch_back = self.client.get('/language/', {
            'language': 'en-us', 'next': '/pt-br' + path})
        self.assertEqual(switch_back['Location'], path)
        self.assertIn('This armor looks sturdy.', self.client.get(path).content.decode())
        item.refresh_from_db()
        self.assertEqual(item.name, 'Stamina')
        self.assertEqual(item.description, 'It grants a +1 bonus.')

    def test_item_calculated_cost_respects_language(self):
        from dnd.editorial import source_digest

        reviewer = User.objects.create(username='cost_translator')
        item = Item.objects.create(
            rulebook=self.spell.rulebook, name='Soulbound, Greater [Synergy]',
            slug='soulbound-greater-test', type=Item.ItemType.ENHANCEMENT,
            price_bonus=2, description='It grants a bonus.')
        PublishedTranslation.objects.create(
            resource='Item', target_pk=item.pk, locale='pt-br',
            payload={'name': 'Vinculado Maior [Sinergia]', 'description': 'Concede um bônus.'},
            source_digest=source_digest(item, translation=True),
            author=reviewer, reviewer=reviewer)
        english = self.client.get(item.get_absolute_url()).content.decode()
        portuguese = self.client.get('/pt-br' + item.get_absolute_url()).content.decode()
        self.assertIn('Cost to Create:</i> Varies.', english)
        self.assertIn('Custo de criação:</i> Varia.', portuguese)
        self.assertNotIn('Varies.', portuguese)

    def test_item_detail_keeps_price_types_and_levels_separate(self):
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Test Armor', slug='test-armor',
                                   type=Item.ItemType.ENHANCEMENT, price_gp=1200, price_bonus=2,
                                   caster_level=12, item_level=13, description='Protective armor.')
        path = item.get_absolute_url()
        english = self._item_statistics(self.client.get(path))
        self.assertEqual(english['Price increase:'], '+1,200 gp')
        self.assertEqual(english['Equivalent price bonus:'], '+2')
        self.assertEqual(english['Caster Level:'], '12th')
        self.assertEqual(english['Item Level:'], '13th')
        portuguese = self._item_statistics(self.client.get('/pt-br' + path))
        self.assertEqual(portuguese['Acréscimo ao preço:'], '+1.200 po')
        self.assertEqual(portuguese['Bônus equivalente de preço:'], '+2')
        self.assertEqual(portuguese['Nível de conjurador:'], '12º')
        self.assertEqual(portuguese['Nível do item:'], '13º')

        for item_type, price, expected in ((Item.ItemType.MAGIC, 2500, '2,500 gp'),
                                           (Item.ItemType.MUNDANE, 0, '0 gp'),
                                           (Item.ItemType.MUNDANE, None, None)):
            with self.subTest(item_type=item_type, price=price):
                Item.objects.filter(pk=item.pk).update(type=item_type, price_gp=price, price_bonus=None)
                stats = self._item_statistics(self.client.get(path))
                self.assertEqual(stats.get('Price:'), expected)
                self.assertNotIn('Price increase:', stats)
                self.assertNotIn('Equivalent price bonus:', stats)

    def test_item_detail_shows_metric_weight_in_portuguese(self):
        item = Item.objects.create(
            rulebook=self.spell.rulebook, name='Weighted Harp', slug='weighted-harp',
            type=Item.ItemType.MAGIC, weight=3.0, description='A heavy harp.',
        )
        path = item.get_absolute_url()
        self.assertEqual(self._item_statistics(self.client.get(path))['Weight:'], '3 lb.')
        self.assertEqual(self._item_statistics(self.client.get('/pt-br' + path))['Peso:'], '1,35 kg')

    def test_item_detail_formats_aura_with_missing_values(self):
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Test Armor', slug='test-armor',
                                   type=Item.ItemType.MAGIC, description='Protective armor.')
        faint = ItemAuraType.objects.create(name='Faint', slug='faint')
        path = item.get_absolute_url()
        for aura, dc, schools, expected in (
            (faint, '17', [self.spell.school], 'Faint · Evocation (DC 17)'),
            (faint, '17', [], 'Faint (DC 17)'),
            (None, '', [self.spell.school], 'Evocation'),
            (None, '17', [], 'DC 17'),
            (None, '', [], 'Not provided'),
        ):
            with self.subTest(aura=aura, dc=dc, schools=schools):
                Item.objects.filter(pk=item.pk).update(aura=aura, aura_dc=dc)
                item.aura_schools.set(schools)
                self.assertEqual(self._item_statistics(self.client.get(path))['Aura:'], expected)
        self.assertEqual(self._item_statistics(self.client.get('/pt-br' + path))['Aura:'], 'Não informada')

    def test_item_detail_uses_admin_edit_permission_and_keeps_public_report(self):
        item = Item.objects.create(rulebook=self.spell.rulebook, name='Test Armor', slug='test-armor', page=13,
                                   type=Item.ItemType.MUNDANE, description='Protective armor.')
        path = '/pt-br' + item.get_absolute_url()
        edit_url = reverse('admin:dnd_item_change', args=[item.pk])
        visitor = self.client.get(path)
        self.assertRegex(visitor.content.decode(), r'<h1\b[^>]*>\s*Test Armor\s*</h1>')
        self.assertContains(visitor, '/pt-br' + reverse('inaccurate_content') + '?url=')
        self.assertContains(visitor, 'Informar um problema nesta página', count=1)
        self.assertNotContains(visitor, edit_url)

        other_staff = User.objects.create(username='other_superuser', is_staff=True, is_superuser=True)
        self.client.force_login(other_staff)
        self.assertNotContains(self.client.get(path), edit_url)
        username, email = settings.ADMINS[0]
        owner = User.objects.create(username=username, email=email, is_staff=True, is_superuser=True)
        self.client.force_login(owner)
        response = self.client.get(path)
        self.assertContains(response, f'<a href="{edit_url}">Editar item</a>', html=True, count=1)
        self.assertContains(response, 'Informar um problema nesta página', count=1)

    def test_psionic_textile_links_with_apostrophes_survive_caching_and_rendering(self):
        url = '/spells/players-handbook-v35--6/tensers-floating-disk--2655/'
        for i, label in enumerate(("Tenser's Floating Disk", 'Tenser’s Floating Disk', 'Floating Disk')):
            with self.subTest(label=label):
                source = f'"{label}":{url}'
                power = SupplementalEntry.objects.create(kind='psionics', rulebook=self.spell.rulebook,
                    name=f'Power {i}', slug=f'power-{i}', mechanics=source)
                power.refresh_from_db()
                self.assertEqual(power.mechanics, source)
                self.assertIn(f'href="{url}"', power.mechanics_html)
                self.assertContains(self.client.get(power.get_absolute_url()), f'href="{url}"')

    def test_textile_relative_links_preserve_hash_fragments(self):
        url = '/rules/alignment-and-description/#lawful-good'
        source = f'"lawful good":{url}'
        power = SupplementalEntry.objects.create(
            kind='psionics', rulebook=self.spell.rulebook,
            name='Aligned Focus', slug='aligned-focus', mechanics=source)
        power.refresh_from_db()
        self.assertEqual(power.mechanics, source)
        self.assertIn(f'href="{url}"', power.mechanics_html)
        self.assertNotIn('</a>#lawful-good', power.mechanics_html)
        self.assertContains(self.client.get(power.get_absolute_url()), f'href="{url}"')

    def test_legacy_html_is_sanitized_at_render_time(self):
        fragment = ('<table><tr><td style="text-align:center; background-image:url(javascript:alert(5))"><strong>Arcane</strong> '
                    '<a href="/feats/test/">feat</a></td></tr></table>'
                    '<img src=x onerror=alert(1)><script>alert(2)</script>'
                    '<a href="javascript:alert(3)">bad</a>'
                    '<span class="errata-new" onclick="alert(4)">new</span>'
                    '<span class="caps">ABC</span>')
        Spell.objects.filter(pk=self.spell.pk).update(description_html=fragment)
        response = self.client.get(self.spell.get_absolute_url())
        self.assertContains(response, '<table>')
        self.assertContains(response, '<strong>Arcane</strong>')
        self.assertContains(response, 'href="/feats/test/"')
        self.assertContains(response, 'class="errata-new"')
        self.assertContains(response, 'class="caps"')
        self.assertContains(response, 'text-align:center')
        cleaned = str(safe_catalog_html(fragment))
        self.assertContains(response, cleaned, html=True)
        for dangerous in ('<img', '<script', 'alert(', 'javascript:', 'onclick=', 'onerror='):
            self.assertNotIn(dangerous, cleaned)
        self.assertNotIn('javascript:', safe_catalog_html('<a href="javascript:alert(1)">bad</a>'))
        self.assertNotIn('href=', safe_catalog_html('<a href="//evil.example">bad</a>'))
        self.assertNotIn('href=', safe_catalog_html('<a href="https://evil.example">bad</a>'))

    def test_html_revalidates_and_asset_urls_change_with_content(self):
        response = self.client.get('/')
        self.assertEqual(response['Cache-Control'], 'no-cache, max-age=0, must-revalidate')
        self.assertContains(response, '<option value="dark">Petroleo</option>')
        self.assertContains(response, '<option value="oled">Dark</option>')
        theme_script = (Path(settings.STATIC_DIR) / 'js/theme.js').read_text(encoding='utf-8')
        theme_styles = (Path(settings.STATIC_DIR) / 'css/themes.css').read_text(encoding='utf-8')
        self.assertIn("'dark'", theme_script)
        self.assertIn("'oled'", theme_script)
        for selector in ('--background: #101a23;', '--ink: #edf3f7;',
                         'a { color: #8edfff; }', 'color-scheme: dark;'):
            self.assertIn(selector, theme_styles)
        for path in ('css/modern.css', 'css/identity.css', 'css/privacy.css', 'css/themes.css',
                     'js/theme.js', 'js/navigation.js', 'js/search_suggest.js', 'js/privacy_notice.js'):
            digest = sha256((Path(settings.STATIC_DIR) / path).read_bytes()).hexdigest()[:12]
            self.assertContains(response, '/static/%s?v=%s' % (path, digest))
        with TemporaryDirectory() as static_dir, override_settings(STATIC_DIR=static_dir, DEBUG=True):
            asset = Path(static_dir) / 'theme-check.css'
            asset.write_text('body { color: blue; }', encoding='utf-8')
            before = versioned_static(asset.name)
            asset.write_text('body { color: red; }', encoding='utf-8')
            self.assertNotEqual(before, versioned_static(asset.name))

    def test_old_mobile_detail_redirects_to_same_content(self):
        response = self.client.get('/m' + self.spell.get_absolute_url(), {'page': '2'})
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], self.spell.get_absolute_url() + '?page=2')
        localized = self.client.get('/pt-br/m' + self.spell.get_absolute_url(), {'page': '2'})
        self.assertEqual(localized.status_code, 301)
        self.assertEqual(localized['Location'], '/pt-br' + self.spell.get_absolute_url() + '?page=2')

    def test_verification_requires_post_staff_and_csrf(self):
        url = reverse('spell_verify', kwargs={'spell_id': self.spell.id})
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.spell.refresh_from_db()
        self.assertFalse(self.spell.verified)

        staff = User.objects.create_user(username='editor', password='test-password', is_staff=True)
        client = Client(enforce_csrf_checks=True)
        client.force_login(staff)
        self.assertEqual(client.post(url).status_code, 403)
        detail = client.get(self.spell.get_absolute_url())
        self.assertEqual(detail.status_code, 200)
        token = client.cookies['csrftoken'].value
        response = client.post(url, HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 301)
        self.spell.refresh_from_db()
        self.assertTrue(self.spell.verified)
        self.assertEqual(self.spell.verified_author, staff)

    def test_contact_uses_issue_flow_without_unconfigured_email(self):
        self.assertContains(self.client.get(reverse('contact')), 'Open a project issue')
        self.assertEqual(self.client.post(reverse('contact')).status_code, 405)
        self.assertEqual(self.client.post(reverse('inaccurate_content')).status_code, 405)

    def test_public_help_explains_catalog_access_and_collaborator_recovery(self):
        english = self.client.get(reverse('help'))
        self.assertContains(english, 'Help and FAQ')
        self.assertContains(english, 'Public browsing, search and filters work without an account')
        self.assertContains(english, 'collaborators have no additional Django password')
        self.assertContains(english, 'lost Cloudflare authenticator')
        self.assertContains(english, 'I forgot my password. How do I recover it?')
        self.assertContains(english, 'an invalid code can also cause the access denied message')
        self.assertContains(english, 'href="/help/"')
        self.assertNotIn('sessionid', english.cookies)

        portuguese = self.client.get('/pt-br/help/')
        self.assertContains(portuguese, 'Ajuda e perguntas frequentes')
        self.assertContains(portuguese, 'colaboradores não têm uma senha adicional do Django')
        self.assertContains(portuguese, 'Esqueci minha senha. Como recupero?')
        self.assertContains(portuguese, 'um código inválido também pode causar a mensagem de acesso negado')
        self.assertContains(portuguese, 'href="/pt-br/help/"')
        self.assertContains(portuguese, 'aria-current="page"')
        self.assertNotIn('sessionid', portuguese.cookies)

    def test_privacy_notice_and_legacy_news_cookie(self):
        NewsEntry.objects.create(published=date(2026, 11, 15), title='Catalog update', body='Updated catalog.')
        home = self.client.get('/', HTTP_ACCEPT_LANGUAGE='pt-BR,pt;q=0.9')
        self.assertEqual(home.status_code, 302)
        self.assertEqual(home['Location'], '/pt-br/')
        home = self.client.get(home['Location'])
        self.assertContains(home, 'Sua privacidade')
        self.assertContains(home, '/pt-br/privacy/')
        self.assertNotIn('top_news', home.cookies)
        self.assertNotIn('sessionid', home.cookies)

        for name in ('top_news', 'disable_social', 'force_desktop'):
            self.client.cookies[name] = '1'
        response = self.client.get('/spells/')
        for name in ('top_news', 'disable_social', 'force_desktop'):
            self.assertEqual(int(response.cookies[name]['max-age']), 0)
        self.assertContains(self.client.get('/', HTTP_ACCEPT_LANGUAGE='en-US'), 'Your privacy')
        policy = self.client.get(reverse('privacy'))
        self.assertContains(policy, 'ronassic@gmail.com')
        self.assertContains(policy, 'dnd_privacy_notice_v1')
        self.assertContains(policy, 'dnd_theme_v2')
        self.assertContains(policy, 'Privacy at D&amp;D Tools')
        self.assertNotContains(policy, 'Privacidade no D&amp;D Tools')
        portuguese_policy = self.client.get(reverse('privacy'), {'lang': 'pt'})
        self.assertEqual(portuguese_policy.status_code, 302)
        portuguese_policy = self.client.get(portuguese_policy['Location'])
        self.assertContains(portuguese_policy, 'Privacidade no D&amp;D Tools')
        self.assertNotContains(portuguese_policy, 'Privacy at D&amp;D Tools')

    def test_staff_page_shows_current_maintainer_without_legacy_staff(self):
        response = self.client.get(reverse('staff'))
        self.assertContains(response, 'Ronassic')
        self.assertContains(response, '37 years')
        self.assertContains(response, 'SpellBrasil')
        self.assertContains(response, '270 members')
        self.assertContains(response, 'mailto:ronassic@gmail.com')
        self.assertContains(response, 'Maintainer')
        portuguese = self.client.get('/pt-br/contacts/staff/')
        self.assertContains(portuguese, '37 anos')
        self.assertContains(portuguese, '270 membros')
        StaticPage.objects.create(name='staff', body='Outdated volunteer listing')
        self.assertNotContains(self.client.get(reverse('staff')), 'Outdated volunteer listing')

    def test_home_hides_legacy_domain_announcements(self):
        NewsEntry.objects.create(published=date(2012, 5, 5), title='Old domain update',
                                 body='http://dndtools.eu/spells/')
        NewsEntry.objects.create(published=date(2026, 11, 16), title='Current catalog update',
                                 body='The catalog is available here.')
        response = self.client.get('/')
        self.assertContains(response, 'Current catalog update')
        self.assertNotContains(response, 'Old domain update')
        self.assertNotContains(response, 'dndtools.eu')

    def test_home_separates_recent_and_legacy_news_entries(self):
        legacy = NewsEntry.objects.create(
            published=date(2014, 3, 10),
            title='Legacy milestone',
            body='Archived announcement.',
        )
        older_recent = NewsEntry.objects.create(
            published=date(2026, 11, 15),
            title='First 2026 update',
            body='Earlier 2026 news.',
        )
        newer_recent = NewsEntry.objects.create(
            published=date(2026, 12, 3),
            title='Latest 2026 update',
            body='Newest 2026 news.',
        )
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [entry.pk for entry in response.context['recent_news_entries']],
            [newer_recent.pk, older_recent.pk],
        )
        self.assertEqual(
            [entry.pk for entry in response.context['legacy_news_entries']],
            [legacy.pk],
        )
        html = response.content.decode('utf-8')
        self.assertIn('Project updates', html)
        self.assertNotIn('The library is online again', html)
        archive_start = html.index('<details class="news-archive">')
        self.assertLess(html.index('Latest 2026 update'), archive_start)
        self.assertLess(html.index('First 2026 update'), archive_start)
        self.assertGreater(html.index('Legacy milestone'), archive_start)

    def test_home_renders_bilingual_news_entry_translation(self):
        from dnd.editorial import source_digest
        user = User.objects.create_user(username='news_translator', password='secret')
        entry = NewsEntry.objects.create(
            published=date(2026, 12, 3),
            title='Psionic powers milestone',
            body='*514/514* official powers are now live.',
        )
        PublishedTranslation.objects.create(
            resource='NewsEntry',
            target_pk=entry.pk,
            locale='pt-br',
            payload={
                'title': 'Marco de poderes psiônicos',
                'body': '*514/514* poderes oficiais publicados.',
            },
            source_digest=source_digest(entry, translation=True),
            author=user,
            reviewer=user,
        )
        en_response = self.client.get('/')
        self.assertContains(en_response, 'Psionic powers milestone')
        self.assertContains(en_response, '<strong>514/514</strong> official powers are now live.')
        self.assertNotContains(en_response, 'Marco de poderes psiônicos')

        pt_response = self.client.get('/pt-br/')
        self.assertContains(pt_response, 'Atualizações do projeto')
        self.assertContains(pt_response, 'Marco de poderes psiônicos')
        self.assertContains(pt_response, '<strong>514/514</strong> poderes oficiais publicados.')
        self.assertNotContains(pt_response, 'Psionic powers milestone')

    def test_conditions_and_missing_legacy_android_page(self):
        condition = RuleCondition.objects.create(name='Dazed', description='Limited actions.')
        self.assertContains(self.client.get(reverse('rule_condition_list')), condition.get_absolute_url())
        self.assertContains(self.client.get(condition.get_absolute_url()), 'Limited actions.')
        self.assertContains(self.client.get(reverse('search'), {'q': 'Dazed'}), condition.get_absolute_url())
        self.assertContains(self.client.get(reverse('android')), 'not available in this catalog snapshot')

    def test_alignment_and_description_is_bilingual_and_in_the_rules_menu(self):
        CharacterClass.objects.create(name='Barbarian', slug='barbarian', prestige=False)
        size = RaceSize.objects.create(name='Medium', order=1)
        human = Race.objects.create(
            rulebook=self.spell.rulebook, size=size, name='Human', slug='human', space=5, reach=5)

        english = self.client.get(reverse('alignment_and_description'))
        self.assertContains(english, 'Alignment and description')
        self.assertContains(english, 'Lawful Good, “Crusader”')
        self.assertContains(english, 'id="lawful-good"')
        self.assertContains(english, 'id="chaotic-evil"')
        self.assertContains(english, 'href="#lawful-good"')
        self.assertContains(english, 'id="good-vs-evil"')
        self.assertContains(english, 'id="height-and-weight"')
        self.assertContains(english, '4′ 10″')
        self.assertContains(english, '120 lb.')
        self.assertContains(english, 'href="/classes/barbarian/"')
        self.assertContains(english, 'href="%s"' % human.get_absolute_url())
        self.assertContains(
            english,
            '<a href="/rules/alignment-and-description/" aria-current="page">Alignment and description</a>',
            html=True,
        )
        self.assertNotContains(english, 'Tendência e descrição')
        self.assertNotContains(english, '1,45 m')

        portuguese = self.client.get('/pt-br/rules/alignment-and-description/')
        self.assertContains(portuguese, 'Tendência e descrição')
        self.assertContains(portuguese, 'Leal e bom, “Cruzado”')
        self.assertContains(portuguese, 'id="lawful-good"')
        self.assertContains(portuguese, 'id="chaotic-evil"')
        self.assertContains(portuguese, 'href="#lawful-good"')
        self.assertContains(portuguese, 'id="good-vs-evil"')
        self.assertContains(portuguese, 'id="height-and-weight"')
        self.assertContains(portuguese, 'href="#alignment"')
        self.assertNotContains(portuguese, 'id="tendencia"')
        self.assertContains(portuguese, '1,45 m')
        self.assertContains(portuguese, '54 kg')
        self.assertContains(portuguese, '+2d10 × 2,5 cm')
        self.assertContains(portuguese, 'href="/pt-br/classes/barbarian/"')
        self.assertContains(portuguese, 'href="/pt-br%s"' % human.get_absolute_url())
        self.assertContains(
            portuguese,
            '<a href="/pt-br/rules/alignment-and-description/" aria-current="page">Tendência e descrição</a>',
            html=True,
        )
        self.assertNotContains(portuguese, 'Lawful Good, “Crusader”')
        self.assertNotContains(portuguese, '120 lb.')
        self.assertNotContains(portuguese, ' ft')
        self.assertContains(self.client.get('/sitemap.xml'), '/rules/alignment-and-description/')

    def test_navigation_keeps_legacy_destinations_and_mobile_redirects(self):
        page = self.client.get('/spells/')
        self.assertContains(page, 'href="%s"' % reverse('admin:index'))
        self.assertContains(page, 'class="lore-mark"')
        self.assertContains(page, 'rel="nofollow noopener"')
        self.assertContains(page, 'aria-label="Oghma"')
        self.assertNotContains(page, 'Admin login')
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 302)
        self.assertContains(page, reverse('feat_category_list'))
        self.assertContains(page, reverse('spell_school_list'))
        self.assertContains(page, reverse('race_type_index'))
        self.assertContains(page, reverse('spell_list_by_rulebook'))
        self.assertContains(page, reverse('skills_list_by_rulebook'))
        self.assertContains(page, 'Planned')
        self.assertEqual(self.client.get('/m/spells/by-rulebooks/')['Location'],
                         reverse('spell_list_by_rulebook'))
        self.assertEqual(self.client.get('/m/skills/by-rulebooks/')['Location'],
                         reverse('skills_list_by_rulebook'))

    def test_classes_navigation_marks_the_index_and_the_section_on_detail_pages(self):
        character_class = CharacterClass.objects.create(name='Psychic Warrior', slug='psychic-warrior', prestige=False)
        CharacterClassVariant.objects.create(character_class=character_class, rulebook=self.spell.rulebook)
        for prefix, parent in (('', 'Character Options'), ('/pt-br', 'Opções de personagem')):
            with self.subTest(prefix=prefix):
                index_url = prefix + '/classes/'
                index = self.client.get(index_url)
                self.assertContains(index, f'<a href="{index_url}" aria-current="page">Classes</a>', html=True)
                self.assertContains(index, f'<a href="{index_url}">{parent}</a>', html=True)

                detail = self.client.get(index_url + 'psychic-warrior/')
                section = f'<a href="{index_url}" aria-current="location">Classes</a>'
                self.assertContains(detail, section, html=True)
                self.assertNotContains(self.client.get(prefix + '/reference/psionics/'), section, html=True)

    def test_search_is_accent_insensitive_and_suggests_real_urls(self):
        spell = Spell.objects.create(
            rulebook=self.spell.rulebook, school=self.spell.school,
            name='Árcane Flame', slug='arcane-flame', description='A second flame.',
            verbal_component=True, somatic_component=False, material_component=False,
            arcane_focus_component=False, divine_focus_component=False, xp_component=False,
            meta_breath_component=False, true_name_component=False,
        )
        result = self.client.get(reverse('search'), {'q': 'arcane', 'category': 'spells'})
        self.assertContains(result, spell.get_absolute_url())
        self.assertContains(result, 'Test Handbook')
        suggestions = self.client.get(reverse('search_suggest'), {'q': 'arcane'})
        self.assertEqual(suggestions.status_code, 200)
        self.assertIn(spell.get_absolute_url(), [item['url'] for item in suggestions.json()['results']])
        self.assertEqual(self.client.get(reverse('search_suggest'), {'q': 'a'}).json(), {'results': []})
        self.assertEqual(self.client.get(reverse('search'), {'q': 'arcane', 'category': 'bogus'}).status_code, 400)

    def test_public_suggestions_are_small_and_expose_no_record_body(self):
        for index in range(10):
            Spell.objects.create(
                rulebook=self.spell.rulebook, school=self.spell.school,
                name=f'Arcane Test {index}', slug=f'arcane-test-{index}',
                description='Private body is not part of suggestions.',
                verbal_component=False, somatic_component=False,
                material_component=False, arcane_focus_component=False,
                divine_focus_component=False, xp_component=False,
                meta_breath_component=False, true_name_component=False,
            )
        response = self.client.get(reverse('search_suggest'), {'q': 'arcane'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], 'private, no-store')
        self.assertEqual(len(response.json()['results']), 3)
        self.assertEqual(set(response.json()['results'][0]),
                         {'title', 'original_title', 'url', 'category', 'book', 'edition'})
        self.assertNotIn('Private body', response.content.decode())

    def test_crawlers_can_discover_catalog_without_legacy_feed(self):
        robots = self.client.get('/robots.txt')
        self.assertEqual(robots.status_code, 200)
        self.assertIn('text/plain', robots['Content-Type'])
        self.assertContains(robots, 'Allow: /')
        self.assertContains(robots, 'Sitemap: https://dndtools.quest/sitemap.xml')
        self.assertEqual(self.client.get('/rss.xml').status_code, 404)
        sitemap = self.client.get('/sitemap.xml')
        self.assertEqual(sitemap.status_code, 200)
        self.assertContains(sitemap, self.spell.get_absolute_url())

    def test_rulebook_filters_and_large_html_page_size(self):
        book = self.spell.rulebook
        book.description = 'Rules for an arcane library.'
        book.publication_type = 'core'
        book.year = '2004'
        book.save(update_fields=['description', 'publication_type', 'year'])
        other = Rulebook.objects.create(
            dnd_edition=book.dnd_edition, name='Other Guide', abbr='OG',
            slug='other-guide', publication_type='sourcebook', year='2005')
        response = self.client.get('/rulebooks/', {
            'description': 'LIBRARY', 'publication_type': 'core',
            'publication_year': '2004', 'content': 'spells', 'page_size': '5000',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['paginator'].page_size, 5000)
        self.assertEqual(response.context['paginator'].count(), 1)
        self.assertContains(response, book.get_absolute_url())
        self.assertNotContains(response, other.get_absolute_url())
        self.assertContains(response, '<option value="5000" selected="selected">5000</option>', html=True)
        no_spells = self.client.get('/rulebooks/', {'publication_type': 'sourcebook',
                                                      'content': 'spells'})
        self.assertEqual(no_spells.context['paginator'].count(), 0)
        self.assertEqual(self.client.get('/spells/', {'page_size': '5001'}).context[
            'paginator'].page_size, 5000)

    def test_web_catalog_source_does_not_show_a_book_cover_placeholder(self):
        web = Rulebook.objects.create(
            dnd_edition=self.spell.rulebook.dnd_edition, name='Web', abbr='Web',
            slug='web', publication_type='periodical')
        listing = self.client.get('/rulebooks/')
        self.assertContains(listing, 'rulebook-card--text-only')
        self.assertContains(listing, web.get_absolute_url())
        detail = self.client.get(web.get_absolute_url())
        self.assertContains(detail, 'rulebook-detail-grid--text-only')
        self.assertNotContains(detail, 'Cover unavailable')
        self.assertNotContains(detail, 'rulebook-detail-cover')

    def test_spell_class_and_level_use_the_same_link(self):
        wizard = CharacterClass.objects.create(name='Wizard', slug='wizard', prestige=False)
        cleric = CharacterClass.objects.create(name='Cleric', slug='cleric', prestige=False)
        SpellClassLevel.objects.create(spell=self.spell, character_class=wizard, level=0)
        SpellClassLevel.objects.create(spell=self.spell, character_class=cleric, level=1)
        params = {'name': 'Arcane Ember', 'class_levels__slug': 'wizard'}
        self.assertContains(self.client.get('/spells/', {**params, 'spellclasslevel__level': '0'}),
                            '1 spell found.')
        self.assertContains(self.client.get('/spells/', {**params, 'spellclasslevel__level': '1'}),
                            '0 spells found.')
        self.assertContains(self.client.get('/spells/', {'class_levels__slug': '__missing__'}),
                            '0 spells found.')
        invalid = self.client.get('/spells/', {'class_levels__slug': 'not-a-class'})
        self.assertEqual(invalid.status_code, 400)
        self.assertContains(invalid, 'could not be applied', status_code=400)

    def test_spell_filter_preserves_legacy_boolean_values(self):
        positive = self.client.get('/spells/', {'verbal_component': 'True'})
        self.assertContains(positive, '1 spell found.')
        negative = self.client.get('/spells/', {'verbal_component': 'False'})
        self.assertContains(negative, '0 spells found.')

    def test_missing_spell_metadata_and_domain_level(self):
        self.assertContains(self.client.get('/spells/', {'sub_school__slug': '__missing__'}),
                            '1 spell found.')
        self.assertContains(self.client.get('/spells/', {'descriptors__slug': '__missing__'}),
                            '1 spell found.')
        self.assertContains(self.client.get('/spells/', {'spellclasslevel__level': '__missing__'}),
                            '1 spell found.')
        fire = Domain.objects.create(name='Fire', slug='fire')
        sun = Domain.objects.create(name='Sun', slug='sun')
        SpellDomainLevel.objects.create(spell=self.spell, domain=fire, level=0)
        SpellDomainLevel.objects.create(spell=self.spell, domain=sun, level=1)
        self.assertContains(self.client.get('/spells/', {
            'domain_levels__slug': 'fire', 'spelldomainlevel__level': '0'}), '1 spell found.')
        self.assertContains(self.client.get('/spells/', {
            'domain_levels__slug': 'fire', 'spelldomainlevel__level': '1'}), '0 spells found.')

    def test_invalid_legacy_filter_reports_error_without_partial_application(self):
        response = self.client.get('/rulebooks/', {
            'name': 'not-a-book', 'dnd_edition__slug': 'unknown-edition'})
        self.assertContains(response, 'could not be applied')
        self.assertContains(response, 'Test Handbook')

    def test_multiselect_category_counts_each_feat_once(self):
        general = FeatCategory.objects.create(name='General', slug='general')
        combat = FeatCategory.objects.create(name='Combat', slug='combat')
        feat = Feat.objects.create(rulebook=self.spell.rulebook, name='Quick Study',
                                   slug='quick-study', description='Study quickly.', benefit='Learn.')
        feat.feat_categories.add(general, combat)
        response = self.client.get('/feats/', {
            'feat_categories__slug': ['general', 'combat']})
        self.assertContains(response, '1 result found.')
        self.assertEqual(response.context['paginator'].count(), 1)

    def test_catalog_text_filters_ignore_case(self):
        feat = Feat.objects.create(rulebook=self.spell.rulebook, name='Power Attack',
                                   slug='power-attack', description='A stronger blow.',
                                   benefit='Trade accuracy for damage.')
        TextFeatPrerequisite.objects.create(feat=feat, text='Strength 13')
        for term in ('Power', 'power', 'POWER'):
            response = self.client.get('/feats/', {'name': term})
            self.assertContains(response, feat.get_absolute_url())
            self.assertEqual(response.context['paginator'].count(), 1)
        for term in ('Strength', 'strength', 'STRENGTH'):
            response = self.client.get('/feats/', {'prerequisite': term})
            self.assertContains(response, feat.get_absolute_url())
            self.assertEqual(response.context['paginator'].count(), 1)
        accented = Feat.objects.create(rulebook=self.spell.rulebook, name='Ágil Mind',
                                       slug='agil-mind', description='Think quickly.', benefit='Focus.')
        self.assertContains(self.client.get('/feats/', {'name': 'agil'}),
                            accented.get_absolute_url())
        for term in ('Test', 'test', 'TEST'):
            response = self.client.get('/rulebooks/', {'name': term})
            self.assertContains(response, self.spell.rulebook.get_absolute_url())
            self.assertEqual(response.context['paginator'].count(), 1)

    def test_race_image_upload_uses_supported_pillow_resampling(self):
        size = RaceSize.objects.create(name='Medium', order=1)
        buffer = BytesIO()
        Image.new('RGB', (600, 600), color='blue').save(buffer, format='JPEG')
        upload = SimpleUploadedFile('portrait.jpg', buffer.getvalue(), content_type='image/jpeg')
        with TemporaryDirectory() as media_dir, override_settings(MEDIA_ROOT=media_dir), \
                patch.object(project_settings, 'MEDIA_ROOT', media_dir):
            race = Race.objects.create(
                rulebook=self.spell.rulebook, size=size, name='Test Race', slug='test-race',
                space=5, reach=5, image=upload)
            self.assertEqual(race.image.name, f'race/{race.pk}.jpg')
            with Image.open(race.image.path) as saved:
                self.assertEqual(saved.size, (500, 500))
            detail = self.client.get(race.get_absolute_url())
            self.assertContains(detail, 'class="race-profile race-profile-illustrated"')
            self.assertContains(detail, '<figure class="race-portrait">')
            self.assertContains(detail, 'class="race-details"')
            self.assertContains(detail, f'data-theme-src="/media/race/{race.pk}.jpg"')
            self.assertContains(detail, 'Illustration hidden in Simple')
            self.assertContains(detail, f'<noscript><img src="/media/race/{race.pk}.jpg"')
            replacement = BytesIO()
            Image.new('RGB', (800, 400), color='red').save(replacement, format='JPEG')
            race.image = SimpleUploadedFile('replacement.jpg', replacement.getvalue(), content_type='image/jpeg')
            race.save()
            with Image.open(race.image.path) as saved:
                self.assertEqual(saved.size, (500, 250))

    def test_race_text_update_does_not_require_or_rewrite_existing_image(self):
        size = RaceSize.objects.create(name='Medium', order=1)
        race = Race.objects.create(rulebook=self.spell.rulebook, size=size,
                                   name='Text Race', slug='text-race', space=5, reach=5)
        # Legacy rows can retain an image path whose file is no longer deployed.
        Race.objects.filter(pk=race.pk).update(image='race/missing.jpg')
        race.refresh_from_db()
        race.racial_traits = 'Corrected racial rule.'
        with patch('dnd.catalog_images.Image.open', side_effect=AssertionError('Text update touched image')):
            race.save()
        race.refresh_from_db()
        self.assertEqual(race.image.name, 'race/missing.jpg')
        self.assertIn('Corrected racial rule.', race.racial_traits_html)

    def test_monster_image_upload_uses_supported_pillow_resampling(self):
        size = RaceSize.objects.create(name='Medium', order=1)
        monster_type = MonsterType.objects.create(name='Outsider', slug='outsider')
        buffer = BytesIO()
        Image.new('RGB', (600, 600), color='green').save(buffer, format='JPEG')
        upload = SimpleUploadedFile('portrait.jpg', buffer.getvalue(), content_type='image/jpeg')
        with TemporaryDirectory() as media_dir, override_settings(MEDIA_ROOT=media_dir), \
                patch.object(project_settings, 'MEDIA_ROOT', media_dir):
            monster = Monster.objects.create(
                rulebook=self.spell.rulebook, size=size, type=monster_type,
                name='Test Monster', slug='test-monster', hit_dice='1d8+0 (4 hp)',
                initiative=0, armor_class='10', base_attack=0, grapple=0,
                attack='slam +0 melee (1d4)', full_attack='slam +0 melee (1d4)',
                space=5, reach=5, fort_save=0, reflex_save=0, will_save=0,
                str=10, dex=10, con=10, int=10, wis=10, cha=10, challenge_rating=1,
                image=upload)
            self.assertEqual(monster.image.name, f'monster/{monster.pk}.jpg')
            with Image.open(monster.image.path) as saved:
                self.assertEqual(saved.size, (500, 500))
            detail = self.client.get(monster.get_absolute_url())
            self.assertContains(detail, 'class="monster-profile monster-profile-illustrated"')
            self.assertContains(detail, '<figure class="monster-portrait">')
            self.assertContains(detail, 'class="monster-details"')
            self.assertContains(detail, f'data-theme-src="/media/monster/{monster.pk}.jpg"')
            self.assertContains(detail, 'Illustration hidden in Simple')
            self.assertContains(detail, f'<noscript><img src="/media/monster/{monster.pk}.jpg"')
            replacement = BytesIO()
            Image.new('RGB', (800, 400), color='orange').save(replacement, format='JPEG')
            monster.image = SimpleUploadedFile('replacement.jpg', replacement.getvalue(), content_type='image/jpeg')
            monster.save()
            with Image.open(monster.image.path) as saved:
                self.assertEqual(saved.size, (500, 250))

    def test_monster_text_update_does_not_require_or_rewrite_existing_image(self):
        size = RaceSize.objects.create(name='Medium', order=1)
        monster_type = MonsterType.objects.create(name='Undead', slug='undead')
        monster = Monster.objects.create(
            rulebook=self.spell.rulebook, size=size, type=monster_type,
            name='Text Monster', slug='text-monster', hit_dice='1d12 (6 hp)',
            initiative=0, armor_class='10', base_attack=0, grapple=0,
            attack='slam +0 melee (1d4)', full_attack='slam +0 melee (1d4)',
            space=5, reach=5, fort_save=0, reflex_save=0, will_save=0,
            str=10, dex=10, int=10, wis=10, cha=10, challenge_rating=1)
        Monster.objects.filter(pk=monster.pk).update(image='monster/missing.jpg')
        monster.refresh_from_db()
        monster.description = 'Corrected monster lore.'
        with patch('dnd.catalog_images.Image.open', side_effect=AssertionError('Text update touched image')):
            monster.save()
        monster.refresh_from_db()
        self.assertEqual(monster.image.name, 'monster/missing.jpg')
        self.assertIn('Corrected monster lore.', monster.description_html)
