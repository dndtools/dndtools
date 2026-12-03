import json
from html import unescape

from django import forms
from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from dnd.editorial import approve, source_digest, translatable_fields
from dnd.editorial_import import preview_digest, publish_rows, validated_rows
from dnd.models import (AuraDetail, CharacterClass, CharacterClassVariant, DndEdition, EditorialProposal,
                        PublishedTranslation, Race, RaceSize, Rule, Rulebook, Skill, SupplementalEntry)


class PsionicAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_superuser(settings.ADMINS[0][0], settings.ADMINS[0][1])
        edition = DndEdition.objects.create(name='Test 3.5', slug='test-35', system='DnD 3.5', core=True)
        cls.book = Rulebook.objects.create(name='Test Psionic Book', slug='psionic-book',
                                          abbr='TPB', dnd_edition=edition)
        cls.other_book = Rulebook.objects.create(name='Another Psionic Book', slug='other-psionic-book',
                                                abbr='APB', dnd_edition=edition)
        cls.psion = CharacterClass.objects.create(name='Psion', slug='psion', prestige=False)
        cls.warrior = CharacterClass.objects.create(name='Psychic Warrior', slug='psychic-warrior', prestige=False)

    def record(self, name, accesses, power_points=None):
        return {
            'resource': 'SupplementalEntry', 'kind': 'psionics', 'name': name,
            'rulebook': self.book.name, 'page': 42, 'source_reference': 'Test Psionic Book, p. 42',
            'mechanics': 'Test effect.', 'detail_discipline': 'Clairsentience',
            'detail_power_points': power_points, 'detail_accesses': accesses,
        }

    def validate(self, records):
        return validated_rows(json.dumps(records), 'SupplementalEntry', 'psionics', json_file=True)

    def publish(self, records, *, digest=None):
        return publish_rows(json.dumps(records), 'SupplementalEntry', 'psionics', self.owner,
                            json_file=True, expected_digest=digest or preview_digest(self.validate(records)))

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                       EDITORIAL_NOTIFY_EMAIL='owner@example.test')
    def test_preview_and_publication_preserve_specialty_mantle_and_cost(self):
        records = [self.record('Remote Sight', 'class | Psion | 4 | Seer', 7),
                   self.record('Mantle Sight', 'mantle | Magic | 6', 11),
                   self.record('Armor Call', 'mantle | Justice | 2 | | 3\nclass | Psychic Warrior | 1 | | 1')]
        self.client.force_login(self.owner)
        url = reverse('editorial_import', args=('SupplementalEntry',)) + '?kind=psionics'
        upload = SimpleUploadedFile('psionics.json', json.dumps(records).encode(), content_type='application/json')
        response = self.client.post(url, {'file': upload})
        self.assertContains(response, 'Mantle Sight')
        self.assertFalse(SupplementalEntry.objects.exists())

        token = self.client.session['editorial_import_preview']['token']
        self.assertEqual(self.client.post(url, {'confirm': '1', 'token': token}).status_code, 302)
        sight = SupplementalEntry.objects.get(name='Remote Sight').psionic_detail
        self.assertEqual(sight.class_levels.values_list('character_class_id', 'specialty', 'level').get(),
                         (self.psion.pk, 'Seer', 4))
        mantle = SupplementalEntry.objects.get(name='Mantle Sight').psionic_detail
        self.assertFalse(mantle.class_levels.exists())
        self.assertEqual(mantle.mantle_levels.values_list('mantle', 'level').get(), ('Magic', 6))
        armor = SupplementalEntry.objects.get(name='Armor Call').psionic_detail
        self.assertIsNone(armor.power_points)
        self.assertEqual(armor.mantle_levels.values_list('mantle', 'level', 'power_points').get(),
                         ('Justice', 2, 3))
        self.assertEqual(armor.class_levels.values_list('character_class_id', 'level', 'power_points').get(),
                         (self.warrior.pk, 1, 1))

    def test_invalid_accesses_and_costs_are_rejected_before_publication(self):
        for accesses, cost in (
                ('', 1), ('class | Seer | 4', 7), ('class | Psychic Warrior | 4 | Seer', 7),
                ('mantle | Unregistered Mantle | 2', 3), ('mantle | Justice | 10', 3),
                ('mantle | Justice | 2 | | -1', None),
                ('mantle | Justice | 2 | | 3\nmantle | Justice | 3 | | 5', None),
                ('mantle | Justice | 2 | | 3\nclass | Psychic Warrior | 1', None),
                ('mantle | Justice | 2 | | 3', 3)):
            with self.subTest(accesses=accesses, cost=cost), self.assertRaises(forms.ValidationError):
                self.validate([self.record('Invalid access', accesses, cost)])
        self.assertFalse(SupplementalEntry.objects.exists())

    def test_guardian_mantle_survives_import_and_language_switch(self):
        record = self.record('Guarded Power', 'mantle | Guardian | 2\nclass | Psion | 2 | Telepath', 3)
        rows = self.validate([record])
        self.assertFalse(SupplementalEntry.objects.exists())
        self.assertEqual(self.publish([record], digest=preview_digest(rows)), 1)
        entry = SupplementalEntry.objects.get()
        detail = entry.psionic_detail
        self.assertEqual(detail.mantle_levels.values_list('mantle', 'level').get(), ('Guardian', 2))
        self.assertEqual(detail.class_levels.values_list('character_class_id', 'level', 'specialty').get(),
                         (self.psion.pk, 2, 'Telepath'))
        self.assertEqual(detail.power_points, 3)
        url = entry.get_absolute_url()
        self.assertContains(self.client.get(url), 'Guardian 2')
        self.assertContains(self.client.get('/pt-br' + url), 'Guardião 2')
        self.assertContains(self.client.get('/pt-br' + url), '(Telepata) 2')
        self.assertContains(self.client.get(url), 'Guardian 2')
        self.assertContains(self.client.get(url), '(Telepath) 2')
        self.assertEqual(detail.mantle_levels.values_list('mantle', flat=True).get(), 'Guardian')
        self.assertEqual(detail.class_levels.values_list('specialty', flat=True).get(), 'Telepath')

    def test_first_level_warrior_import_preserves_mantles_and_translates_labels(self):
        cases = (
            ('Deflection Field', 'Force', 'Força'),
            ('Primal Fear', 'Corruption and Madness', 'Corrupção e Loucura'),
            ('Stygian Discernment', 'Death', 'Morte'),
        )
        records = [self.record(name, f'mantle | {mantle} | 1\nclass | Psychic Warrior | 1', 1)
                   for name, mantle, _ in cases]
        preview = self.validate(records)
        self.assertFalse(SupplementalEntry.objects.exists())
        self.assertEqual(self.publish(records, digest=preview_digest(preview)), len(cases))
        for name, mantle, translation in cases:
            with self.subTest(mantle=mantle):
                entry = SupplementalEntry.objects.get(name=name)
                detail = entry.psionic_detail
                self.assertEqual(detail.class_levels.values_list('character_class_id', 'level').get(),
                                 (self.warrior.pk, 1))
                self.assertEqual(detail.power_points, 1)
                path = entry.get_absolute_url()
                self.assertContains(self.client.get('/pt-br' + path), f'<dd>{translation} 1</dd>', html=True)
                self.assertContains(self.client.get(path), f'<dd>{mantle} 1</dd>', html=True)
                self.assertEqual(detail.mantle_levels.values_list('mantle', 'level').get(), (mantle, 1))

    def test_legacy_class_level_and_book_identity(self):
        record = self.record('Legacy access', '', 1) | {'detail_class_levels': 'Psion | 1'}
        self.assertEqual(self.publish([record]), 1)
        entry = SupplementalEntry.objects.get()
        self.assertEqual(entry.psionic_detail.class_levels.values_list('specialty', 'power_points').get(), ('', None))
        with self.assertRaises(forms.ValidationError):
            self.validate([record | {'page': 43}])
        self.assertEqual(len(self.validate([record | {'rulebook': self.other_book.name}])), 1)

    def test_access_change_requires_a_new_preview(self):
        record = self.record('Remote Sight', 'class | Psion | 4 | Seer', 7)
        digest = preview_digest(self.validate([record]))
        with self.assertRaises(forms.ValidationError):
            self.publish([record | {'detail_accesses': 'class | Psion | 4 | Shaper'}], digest=digest)
        self.assertFalse(SupplementalEntry.objects.exists())

    def test_bilingual_detail_and_matching_class_cost_filter(self):
        en_mechanics = '|_. Check |_. Modifier |\n| Secondhand | –10 |'
        pt_mechanics = '|_. Teste |_. Modificador |\n| Por relato | –10 |'
        record = self.record('Armor Call', 'mantle | Justice | 2 | | 3\nclass | Psychic Warrior | 1 | | 1')
        self.publish([record | {'mechanics': en_mechanics}])
        entry = SupplementalEntry.objects.get()
        self.assertEqual(entry.mechanics, en_mechanics)
        self.assertIn('–10', unescape(entry.mechanics_html))
        proposal = EditorialProposal.objects.create(
            resource='SupplementalEntry', action='translate', target_pk=entry.pk,
            payload={**translatable_fields(entry), 'name': 'Convocar Armadura', 'mechanics': pt_mechanics},
            source_digest=source_digest(entry, translation=True), source_reference='Reviewed translation',
            author=self.owner,
        )
        approve(proposal, self.owner)
        url = entry.get_absolute_url()
        self.assertContains(self.client.get(url), 'Justice 2')
        localized = self.client.get('/pt-br' + url)
        self.assertContains(localized, 'Convocar Armadura')
        self.assertContains(localized, 'Justiça 2')
        self.assertContains(localized, 'Guerreiro Psíquico 1')
        self.assertIn('–10', unescape(localized.content.decode()))
        entry.refresh_from_db()
        self.assertEqual(entry.mechanics, en_mechanics)
        self.assertContains(self.client.get(url), 'Armor Call')

        index = reverse('supplemental_index', args=('psionics',))
        self.assertContains(self.client.get(index, {'power_points': 3}), 'Armor Call')
        self.assertNotContains(self.client.get(index, {'class_levels': self.warrior.pk, 'power_points': 3}), 'Armor Call')
        self.assertContains(self.client.get(index, {'class_levels': self.warrior.pk, 'power_points': 1}), 'Armor Call')

    def test_class_navigation_uses_power_level_in_both_languages_and_on_mobile(self):
        variant = CharacterClassVariant.objects.create(character_class=self.warrior, rulebook=self.book,
                                                     page=24, class_features='Bonus feats.')
        climb = Skill.objects.create(name='Climb', slug='climb', base_skill='STR',
                                     trained_only=False, armor_check_penalty=True)
        variant.class_skills.add(climb)
        PublishedTranslation.objects.create(resource='Skill', target_pk=climb.pk, locale='pt-br',
            author=self.owner, reviewer=self.owner, payload={'name': 'Escalar', 'base_skill': 'For'},
            source_digest=source_digest(climb, translation=True))
        self.publish([self.record('First power', 'class | Psychic Warrior | 1', 1)])
        for prefix, title in (('', 'Psionic powers'), ('/pt-br', 'Poderes psiônicos')):
            target = prefix + '/reference/psionics/?class_levels=%d&power_level=1' % self.warrior.pk
            for route in ('/classes/', '/m/classes/'):
                with self.subTest(prefix=prefix, route=route):
                    base = prefix + route + 'psychic-warrior/'
                    response = self.client.get(base, follow=True)
                    self.assertContains(response, title)
                    ability = 'For' if prefix else 'STR'
                    self.assertContains(response, f'<td>{ability}</td>', html=True)
                    self.assertContains(response, 'href="%s"' % target.replace('&', '&amp;'))
                    self.assertNotContains(response, base + 'spells-level-1/')
                    saved_link = self.client.get(base + 'spells-level-1/', follow=True)
                    self.assertEqual(saved_link.redirect_chain[-1], (target, 301))
                    self.assertContains(saved_link, 'First power')
        other = CharacterClass.objects.create(name='Wizard', slug='wizard', prestige=False)
        self.assertContains(self.client.get(other.get_absolute_url()), '/classes/wizard/spells-level-1/')

    def test_level_class_and_cost_match_the_same_access_and_keep_book_versions(self):
        armor = self.record('Linked power', 'class | Psychic Warrior | 1 | | 1\nclass | Psion | 3 | | 5')
        self.publish([armor, armor | {'rulebook': self.other_book.name},
                      self.record('Other class at first', 'class | Psion | 1\nclass | Psychic Warrior | 2', 1),
                      self.record('Mantle at first', 'mantle | Justice | 1 | | 1\nclass | Psychic Warrior | 3 | | 5')])
        url = reverse('supplemental_index', args=('psionics',))
        filters = {'class_levels': self.warrior.pk, 'power_level': 1}

        def found(**params):
            return {(entry.name, entry.rulebook_id) for entry in self.client.get(url, params).context['entries']}

        both = {('Linked power', self.book.pk), ('Linked power', self.other_book.pk)}
        self.assertEqual(found(**filters), both)
        self.assertEqual(found(**filters, power_points=1), both)
        self.assertEqual(found(**filters, power_points=5), set())
        self.assertIn(('Mantle at first', self.book.pk), found(power_level=1, power_points=1))

    def test_specialty_general_and_mantle_paths_preserve_access_restrictions(self):
        self.publish([
            self.record('General power', 'class | Psion | 1', 1),
            self.record('Specialist power', 'class | Psion | 2 | Seer', 3),
            self.record('First mantle power', 'mantle | Force | 1', 1),
            self.record('High mantle power', 'mantle | Force | 7', 13),
        ])
        for slug in ('ardent', 'divine-mind', 'lurk', 'wilder', 'war-mind', 'zerth-cenobite', 'erudite-variant-psion'):
            CharacterClass.objects.create(name=slug, slug=slug, prestige=slug in ('war-mind', 'zerth-cenobite'))
        for prefix in ('', '/pt-br'):
            index = prefix + '/reference/psionics/'
            def observed(**query):
                return {entry.name for entry in self.client.get(index, query).context['entries']}

            self.assertEqual(observed(specialty='general'), {'General power'})
            self.assertEqual(observed(specialty='Seer', power_level=2), {'Specialist power'})
            self.assertFalse(observed(specialty='Seer', class_levels=self.warrior.pk))
            self.assertEqual(observed(access='divine-mind', mantle='Force'), {'First mantle power'})
            self.assertEqual(observed(access='ardent', mantle='Force'), {'First mantle power', 'High mantle power'})
            self.assertFalse(observed(mantle='Missing'))
            self.assertFalse(observed(access='divine-mind', power_level=7))
            self.assertFalse(observed(access='ardent', class_levels=self.psion.pk))
            for slug, maximum, query in (
                ('lurk', 6, 'class_levels='), ('wilder', 9, 'class_levels='),
                ('war-mind', 5, f'class_levels={self.warrior.pk}'), ('zerth-cenobite', 4, f'class_levels={self.warrior.pk}'),
                ('erudite-variant-psion', 9, f'class_levels={self.psion.pk}&amp;specialty=general'),
                ('ardent', 9, 'access=ardent'), ('divine-mind', 6, 'access=divine-mind'),
            ):
                with self.subTest(slug=slug, prefix=prefix):
                    page = self.client.get(prefix + f'/classes/{slug}/')
                    self.assertContains(page, query)
                    self.assertContains(page, f'power_level={maximum}"')
                    self.assertNotContains(page, f'power_level={maximum + 1}"')
            legacy = self.client.get(prefix + '/classes/war-mind/spells-level-2/')
            self.assertEqual(legacy['Location'], index + f'?class_levels={self.warrior.pk}&power_level=2')
            outside = self.client.get(prefix + '/classes/war-mind/spells-level-6/')
            self.assertEqual(outside['Location'], prefix + '/classes/war-mind/#class-powers')

    def test_race_only_requirement_links_the_translated_record(self):
        variant = CharacterClassVariant.objects.create(character_class=self.warrior, rulebook=self.book)
        race = Race.objects.create(name='Test race', slug='test-race', rulebook=self.book,
                                   size=RaceSize.objects.create(name='Medium', order=1), space=5, reach=5)
        variant.required_races.create(race=race, remove_comma=False)
        PublishedTranslation.objects.create(resource='Race', target_pk=race.pk, locale='pt-br',
            author=self.owner, reviewer=self.owner, payload={'name': 'Raça de teste'},
            source_digest=source_digest(race, translation=True))
        for route in ('/classes/', '/m/classes/'):
            for prefix, label in (('', 'Test race'), ('/pt-br', 'Raça de teste')):
                page = self.client.get(prefix + route + 'psychic-warrior/', follow=True)
                self.assertContains(page, label)
                self.assertContains(page, 'href="' + prefix + race.get_absolute_url() + '"')

    def test_mantle_grant_links_depend_on_the_published_rules_source(self):
        book = Rulebook.objects.create(name='Complete Psionic', slug='complete-psionic',
                                       abbr='CP', dnd_edition=self.book.dnd_edition)
        ardent = CharacterClass.objects.create(name='Ardent', slug='ardent', prestige=False)
        rule = Rule.objects.create(name='Force Mantle — Granted Ability', rulebook=book,
                                   slug='force-mantle-granted-ability', body='Force grant.', page_from=68)
        other = Rule.objects.create(name=rule.name, rulebook=self.other_book,
                                    slug='other-force-grant', body='Another edition.')
        PublishedTranslation.objects.create(resource='Rule', target_pk=rule.pk, locale='pt-br',
            author=self.owner, reviewer=self.owner, payload={'name': 'Manto da Força — Habilidade concedida',
            'body': 'Habilidade do manto.'}, source_digest=source_digest(rule, translation=True))
        for prefix in ('', '/pt-br'):
            path = prefix + rule.get_absolute_url()
            index = prefix + '/reference/psionics/?mantle=Force'
            classes = self.client.get(prefix + ardent.get_absolute_url())
            self.assertContains(classes, f'href="{path}"')
            self.assertNotContains(classes, other.get_absolute_url())
            self.assertNotContains(classes, 'mantle=Force')
            self.assertContains(self.client.get(index), f'href="{path}"')
            for href in (path, prefix + rule.get_absolute_url_mobile()):
                response = self.client.get(href, follow=True)
                self.assertContains(response, f'href="{index}"')
                self.assertContains(response, 'Habilidade do manto.' if prefix else 'Force grant.')
            self.assertNotContains(self.client.get(prefix + other.get_absolute_url()), 'mantle=Force')

    def test_class_features_and_inherited_manifesting_have_rules_and_feat_links(self):
        for name in ('Soulknife', 'Cerebremancer'):
            character_class = CharacterClass.objects.create(name=name, slug=name.lower(), prestige=name == 'Cerebremancer')
            CharacterClassVariant.objects.create(character_class=character_class, rulebook=self.book,
                                                 class_features='Class-specific abilities.')
            path = '/pt-br/classes/' + name.lower() + '/'
            detail = self.client.get(path)
            self.assertContains(detail, 'Talentos deste livro')
            self.assertContains(detail, 'Class-specific abilities.')
            self.assertNotContains(detail, 'spells-level-1/')
            self.assertRedirects(self.client.get(path + 'spells-level-1/'), path + '#class-powers',
                                 status_code=301, fetch_redirect_response=False)

    def test_class_aura_links_follow_the_published_relation_in_both_languages(self):
        mind = CharacterClass.objects.create(name='Divine Mind', slug='divine-mind', prestige=False)
        PublishedTranslation.objects.create(resource='CharacterClass', target_pk=mind.pk, locale='pt-br',
            author=self.owner, reviewer=self.owner, payload={'name': 'Mente Divina'},
            source_digest=source_digest(mind, translation=True))
        aura = SupplementalEntry.objects.create(name='Attack Aura', slug='attack-aura',
            kind='auras', rulebook=self.book, page=10, mechanics='Attack bonus.')
        other = SupplementalEntry.objects.create(name='Another Aura', slug='another-aura',
            kind='auras', rulebook=self.other_book, page=12, mechanics='Another effect.')
        AuraDetail.objects.create(entry=other)
        index = reverse('supplemental_index', args=('auras',))
        filtered = f'{index}?character_class={mind.pk}'
        self.assertNotContains(self.client.get(mind.get_absolute_url()), filtered)
        aura_detail = AuraDetail.objects.create(entry=aura, character_class=mind, radius='5 feet')
        PublishedTranslation.objects.create(resource='SupplementalEntry', target_pk=aura.pk,
            locale='pt-br', author=self.owner, reviewer=self.owner,
            payload={'name': 'Aura de ataque', 'mechanics': 'Bônus de ataque.', 'detail_radius': '1,5 m'},
            source_digest=source_digest(aura, translation=True))
        for locale, label in (('', 'Divine Mind'), ('/pt-br', 'Mente Divina')):
            for device in ('', '/m'):
                with self.subTest(locale=locale, device=device):
                    prefix = locale + device
                    detail = self.client.get(prefix + mind.get_absolute_url(), follow=True)
                    self.assertContains(detail, f'href="{locale}{filtered}"')
                    listing = self.client.get(prefix + filtered, follow=True)
                    self.assertContains(listing, f'href="{locale}{aura.get_absolute_url()}"')
                    self.assertContains(listing, '1,5 m' if locale else '5 feet')
                    self.assertNotContains(listing, '5 feet' if locale else '1,5 m')
                    self.assertNotContains(listing, other.name)
                    class_link = f'<a href="{locale}{mind.get_absolute_url()}">{label}</a>'
                    self.assertContains(listing, class_link, html=True)
                    details = self.client.get(prefix + aura.get_absolute_url(), follow=True)
                    self.assertContains(details, class_link, html=True)
                    self.assertNotContains(self.client.get(prefix + other.get_absolute_url(), follow=True),
                                           class_link, html=True)
        invalid = self.client.get(index, {'character_class': self.warrior.pk})
        self.assertNotContains(invalid, aura.name)
        self.assertNotContains(invalid, other.name)
        aura_detail.radius = '10 feet'
        aura_detail.save(update_fields=['radius'])
        stale = self.client.get('/pt-br' + filtered)
        self.assertContains(stale, '10 feet')
        self.assertNotContains(stale, '1,5 m')
