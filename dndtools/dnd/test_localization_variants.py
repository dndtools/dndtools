"""Translations must cover the selected source text, not only its catalog name."""
from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils.crypto import get_random_string
from django.utils import translation

from dnd.editorial import source_digest
from dnd.models import (CharacterClass, CharacterClassVariant, DndEdition, Feat, Item,
                        Race, RaceSize, RaceSpeed, RaceSpeedType, PublishedTranslation,
                        Rulebook, Skill, SkillVariant,
                        TextFeatPrerequisite)


class VariantTranslationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_superuser(
            settings.ADMINS[0][0], settings.ADMINS[0][1], get_random_string(20))
        edition = DndEdition.objects.create(name='Core 3.5', slug='core-35', system='DnD 3.5', core=True)
        cls.book = Rulebook.objects.create(name='Test Handbook', slug='test-handbook', dnd_edition=edition)

    def translate(self, obj, payload):
        return PublishedTranslation.objects.create(
            resource=obj._meta.object_name, target_pk=obj.pk, locale='pt-br', payload=payload,
            source_digest=source_digest(obj, translation=True), author=self.owner, reviewer=self.owner)

    def test_proficiency_reference_uses_published_name_edition_and_language(self):
        core = Rulebook.objects.create(name="Player's Handbook v.3.5", slug='players-handbook-v35',
                                       dnd_edition=self.book.dnd_edition)
        dagger = Item.objects.create(name='Dagger', slug='dagger', type=Item.ItemType.MUNDANE,
                                     rulebook=core, description='A simple weapon.')
        self.translate(dagger, {'name': 'Adaga'})
        psion = CharacterClass.objects.create(name='Psion', slug='psion', prestige=False)
        variant = CharacterClassVariant.objects.create(character_class=psion, rulebook=self.book,
            class_features='*Weapon and Armor Proficiency*: Psions are proficient with the club, dagger, and shortspear.')
        self.translate(variant, {'class_features': '*Usar armas e armaduras*: Psiônicos sabem usar clava, adaga e lança curta.'})
        initial_digest = source_digest(variant, translation=True)
        for lang, word in [('en-us', 'dagger'), ('pt-br', 'adaga')]:
            with translation.override(lang):
                dest = dagger.get_absolute_url()
                for path in (psion.get_absolute_url(), psion.get_absolute_url_mobile()):
                    response = self.client.get(path, follow=True)
                    self.assertContains(response, f'<a class="catalog-auto-link" href="{dest}">{word}</a>', html=True)
                self.assertEqual(self.client.get(dest, follow=True).status_code, 200)
        variant.refresh_from_db()
        self.assertEqual(initial_digest, source_digest(variant, translation=True))
        self.assertNotIn('catalog-auto-link', variant.class_features_html)
        # A second plausible source must not win by insertion order.
        duplicate = Item.objects.create(name='Dagger', slug='another-dagger', type=Item.ItemType.MUNDANE,
                                        rulebook=self.book, description='Another version.')
        for prefix in ('', '/pt-br'):
            self.assertNotContains(self.client.get(prefix + '/classes/psion/'), 'class="catalog-auto-link"')
        duplicate.delete()
        dagger.description = 'A revised source description.'
        dagger.save()
        self.assertNotContains(self.client.get('/pt-br/classes/psion/'), 'class="catalog-auto-link"')

    def test_selected_variant_controls_fallback_on_desktop_and_mobile(self):
        skill = Skill.objects.create(name='Focus', slug='focus', base_skill='INT', trained_only=False, armor_check_penalty=False)
        skill_variant = SkillVariant.objects.create(skill=skill, rulebook=self.book, description='English skill text.')
        character_class = CharacterClass.objects.create(name='Thinker', slug='thinker', prestige=False)
        class_variant = CharacterClassVariant.objects.create(
            character_class=character_class, rulebook=self.book, class_features='English class text.')
        for base, variant, field in ((skill, skill_variant, 'description'),
                                     (character_class, class_variant, 'class_features')):
            self.translate(base, {'name': 'Nome traduzido', **({'base_skill': 'Int'} if base == skill else {})})
            paths = [base.get_absolute_url(), base.get_absolute_url_mobile()]
            for path in paths:
                with self.subTest(path=path, state='base only'):
                    response = self.client.get('/pt-br' + path, follow=True)
                    self.assertContains(response, 'Nome traduzido')
                    self.assertTrue(response.context['translation_fallback'])
            row = self.translate(variant, {field: 'Texto da variante traduzido.'})
            for path in paths:
                with self.subTest(path=path, state='both translated'):
                    response = self.client.get('/pt-br' + path, follow=True)
                    self.assertContains(response, 'Texto da variante traduzido.')
                    self.assertFalse(response.context['translation_fallback'])
                    self.assertNotContains(self.client.get(path, follow=True), 'Texto da variante traduzido.')
            setattr(variant, field, 'Updated English text.')
            variant.save()
            for path in paths:
                with self.subTest(path=path, state='stale variant'):
                    response = self.client.get('/pt-br' + path, follow=True)
                    self.assertTrue(response.context['translation_fallback'])
                    self.assertContains(response, 'Updated English text.')
                    self.assertNotContains(response, 'Texto da variante traduzido.')
            row.delete()

    def test_skill_check_translation_renders_table_and_preserves_english(self):
        skill = Skill.objects.create(name='Study', slug='study', base_skill='INT', trained_only=False, armor_check_penalty=False)
        variant = SkillVariant.objects.create(skill=skill, rulebook=self.book,
            check_text='English check.\n\n|_. Task|_. DC|\n|English task|20|')
        original = source_digest(variant)
        self.translate(skill, {'name': 'Estudo', 'base_skill': 'Int'})
        self.translate(variant, {'check_text': 'Teste traduzido.\n\n|_. Tarefa|_. CD|\n|Tarefa traduzida|20|'})
        for path in (skill.get_absolute_url(), skill.get_absolute_url_mobile()):
            with self.subTest(path=path):
                portuguese = self.client.get('/pt-br' + path, follow=True)
                self.assertContains(portuguese, 'Teste traduzido.')
                self.assertContains(portuguese, '<td>Tarefa traduzida</td>', html=True)
                self.assertNotContains(portuguese, 'English check.')
                english = self.client.get(path, follow=True)
                self.assertContains(english, 'English check.')
                self.assertNotContains(english, 'Teste traduzido.')
        variant.refresh_from_db()
        self.assertEqual(source_digest(variant), original)

    def test_feat_text_prerequisite_uses_current_translation_and_keeps_english(self):
        feat = Feat.objects.create(rulebook=self.book, name='Focused Study',
                                   slug='focused-study', description='Study.', benefit='Learn.')
        prerequisite = TextFeatPrerequisite.objects.create(feat=feat, text='1st level only or special training')
        self.translate(prerequisite, {'text': 'Apenas no 1º nível ou treinamento especial'})
        for path in (feat.get_absolute_url(), feat.get_absolute_url_mobile()):
            self.assertContains(self.client.get('/pt-br' + path, follow=True),
                                'Apenas no 1º nível ou treinamento especial')
            self.assertContains(self.client.get(path, follow=True), '1st level only or special training')
        prerequisite.text = 'Updated original requirement'
        prerequisite.save()
        self.assertContains(self.client.get('/pt-br' + feat.get_absolute_url()), prerequisite.text)
        self.assertNotContains(self.client.get('/pt-br' + feat.get_absolute_url()),
                               'Apenas no 1º nível ou treinamento especial')

    def test_race_localizes_size_speed_and_distinct_space_and_reach(self):
        size = RaceSize.objects.create(name='Medium', order=1)
        land = RaceSpeedType.objects.create(name='Land')
        race = Race.objects.create(rulebook=self.book, size=size, name='Test Folk',
                                   slug='test-folk', space=5, reach=10)
        speed = RaceSpeed.objects.create(race=race, type=land, speed=30)
        self.translate(size, {'name': 'Médio'})
        self.translate(land, {'name': 'Terrestre'})
        for path in (race.get_absolute_url(), race.get_absolute_url_mobile()):
            pt = self.client.get('/pt-br' + path, follow=True)
            for text in ('Médio', 'Terrestre 9 m', '1,5 m', '3 m'):
                self.assertContains(pt, text)
            en = self.client.get(path, follow=True)
            for text in ('Medium', 'Land 30 ft.', '5 ft.', '10 ft.'):
                self.assertContains(en, text)
        race.refresh_from_db()
        speed.refresh_from_db()
        self.assertEqual((race.space, race.reach, speed.speed), (5, 10, 30))

    def test_distance_display_preserves_zero_and_missing_values(self):
        from dnd.templatetags.custom_filters import catalog_distance_feet, catalog_weight_pounds
        with translation.override('pt-br'):
            self.assertEqual(catalog_distance_feet(0), '0 m')
            self.assertEqual(catalog_distance_feet(5), '1,5 m')
            self.assertEqual(catalog_distance_feet(None), '—')
            self.assertEqual(catalog_weight_pounds(0), '0 kg')
            self.assertEqual(catalog_weight_pounds(3), '1,35 kg')
            self.assertEqual(catalog_weight_pounds(120), '54 kg')
            self.assertEqual(catalog_weight_pounds(None), '—')
        with translation.override('en-us'):
            self.assertEqual(catalog_distance_feet(0), '0 ft.')
            self.assertEqual(catalog_distance_feet(5), '5 ft.')
            self.assertEqual(catalog_weight_pounds(3), '3 lb.')
            self.assertEqual(catalog_weight_pounds(3.0), '3 lb.')
