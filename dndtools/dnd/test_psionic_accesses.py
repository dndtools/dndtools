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
from dnd.models import (CharacterClass, CharacterClassVariant, DndEdition, EditorialProposal,
                        PublishedTranslation, Rulebook, Skill, SupplementalEntry)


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
