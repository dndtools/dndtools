from django.contrib.auth.models import User
from django.test import TestCase
from django.utils.translation import override

from dnd.editorial import source_digest
from dnd.models import (DndEdition, Feat, FeatRequiresFeat, FeatSpecialFeatPrerequisite, PublishedTranslation,
                        Rulebook, SpecialFeatPrerequisite)


class TypedFeatPrerequisiteTests(TestCase):
    def test_linked_feat_uses_the_reviewed_relationship_text_for_the_selected_language(self):
        edition = DndEdition.objects.create(name='Core', slug='core', core=True, system='DnD 3.5')
        book = Rulebook.objects.create(name='Test Book', slug='test-book', dnd_edition=edition)
        focus = Feat.objects.create(name='Weapon Focus', slug='weapon-focus', rulebook=book)
        greater = Feat.objects.create(name='Greater Weapon Focus', slug='greater-weapon-focus', rulebook=book)
        link = FeatRequiresFeat.objects.create(source_feat=greater, required_feat=focus,
                                               additional_text='with selected weapon')
        user = User.objects.create_user('reviewer')
        PublishedTranslation.objects.create(resource='FeatRequiresFeat', target_pk=link.pk, locale='pt-br',
            author=user, reviewer=user, source_digest=source_digest(link, translation=True),
            payload={'additional_text': 'com a arma escolhida'})
        for route in (greater.get_absolute_url(), greater.get_absolute_url_mobile()):
            with self.subTest(route=route):
                pt = self.client.get('/pt-br' + route, follow=True)
                self.assertContains(pt, '(com a arma escolhida)')
                self.assertNotContains(pt, '(with selected weapon)')
                self.assertContains(self.client.get(route, follow=True), '(with selected weapon)')

    def test_level_is_localized_on_public_routes_without_changing_the_source(self):
        edition = DndEdition.objects.create(name='Core', slug='core', core=True, system='DnD 3.5')
        book = Rulebook.objects.create(name='Test Book', slug='test-book', dnd_edition=edition)
        feat = Feat.objects.create(name='Epic Test', slug='epic-test', rulebook=book)
        level = SpecialFeatPrerequisite.objects.create(name='Character Level', print_format='Character Level %s')
        req = FeatSpecialFeatPrerequisite.objects.create(feat=feat, special_feat_prerequisite=level, value_1='21')
        for path in (feat.get_absolute_url(), feat.get_absolute_url_mobile()):
            with self.subTest(path=path):
                pt = self.client.get('/pt-br' + path, follow=True)
                self.assertContains(pt, 'Nível de personagem 21')
                self.assertNotContains(pt, 'Character Level 21')
                self.assertContains(self.client.get(path, follow=True), 'Character Level 21')
        with override('pt-br'):
            self.assertEqual(req.format_value(), 'Character Level 21')

    def test_formats_without_a_translation_keep_the_source_and_both_values(self):
        with override('pt-br'):
            for pattern, first, second, expected in [
                ('Custom %s / %s', 'A', 'B', 'Custom A / B'),
                ('Custom requirement', '', '', 'Custom requirement'),
            ]:
                with self.subTest(pattern=pattern):
                    definition = SpecialFeatPrerequisite(print_format=pattern)
                    requirement = FeatSpecialFeatPrerequisite(special_feat_prerequisite=definition,
                                                              value_1=first, value_2=second)
                    self.assertEqual(requirement.localized_value(), expected)

    def test_ability_scores_in_psionic_feat_prerequisites_preserve_the_threshold(self):
        for pattern, expected in [('STR %s', 'Força 13'), ('DEX %s', 'Destreza 13'), ('WIS %s', 'Sabedoria 13')]:
            definition = SpecialFeatPrerequisite(print_format=pattern)
            requirement = FeatSpecialFeatPrerequisite(special_feat_prerequisite=definition, value_1='13')
            with self.subTest(pattern=pattern), override('pt-br'):
                self.assertEqual(requirement.localized_value(), expected)
            with override('en-us'):
                self.assertEqual(requirement.localized_value(), pattern % 13)
