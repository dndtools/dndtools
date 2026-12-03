from html.parser import HTMLParser
from unittest.mock import Mock

from django.test import SimpleTestCase

from dnd.inline_references import enrich_class_features
from dnd.templatetags.catalog_html import safe_catalog_html


class Fragment(HTMLParser):
    def __init__(self, value):
        super().__init__()
        self.anchors = []
        self.text = []
        self.feed(str(value))

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.anchors.append(dict(attrs))

    def handle_data(self, data):
        self.text.append(data)


class InlineReferenceTests(SimpleTestCase):
    def test_equipment_matches_whole_names_once_and_preserves_visible_text(self):
        value = ('<p><strong>Usar armas e armaduras</strong>: Psiônicos sabem usar clava, adaga, '
                 'adaga de veneno, <em>bestá pesada</em>, punhal e borda\u0303o. '
                 'Não sabem usar escudo. A adaga está aqui.</p>'
                 '<p><strong>Usar armas e armaduras</strong>: A classe sabe usar adaga.</p>')
        resolve = Mock(return_value={'adaga': '/items/dagger/', 'punhal': '/items/dagger/',
                                     'bordão': '/items/quarterstaff/', 'bestá pesada': '/items/heavy/',
                                     'clava': None, 'escudo': '/items/shield/'})
        result = enrich_class_features(value, resolve)
        resolve.assert_called_once_with('equipment')
        original, enriched = Fragment(safe_catalog_html(value)), Fragment(result)
        self.assertEqual(''.join(original.text), ''.join(enriched.text))
        self.assertEqual([a['href'] for a in enriched.anchors], [
            '/items/dagger/', '/items/heavy/', '/items/quarterstaff/', '/items/dagger/'])
        self.assertIn('adaga de veneno,', str(result))
        self.assertIn('<em><a ', str(result))

    def test_skills_use_complete_entries_and_preserve_manual_anchor_precedence(self):
        value = ('<p><strong>Class Skills</strong>: Skills for each specialty.<br>'
                 '<em>Seer (Clairsentience)</em>: Listen (Wis), <a href="/skills/spot/">Spot</a> (Wis), '
                 'and Gather Information (Cha).<br><em>Egoist</em>: Autohypnosis* (Wis), '
                 'Balance (Dex) and Heal (Wis).<br>Spot (Wis).</p>'
                 '<p>Heal (Wis) and the term Hear in free prose.</p>')
        terms = {'spot': '/pt-br/skills/spot/', 'listen': '/skills/listen/', 'autohypnosis': '/skills/autohypnosis/',
                 'seer': '/skills/seer/', 'gather information': None, 'information': '/skills/info/',
                 'balance': '/skills/balance/', 'heal': '/skills/heal/'}
        resolve = Mock(return_value=terms)
        result = enrich_class_features(value, resolve)
        resolve.assert_called_once_with('skill')
        anchors = Fragment(result).anchors
        self.assertEqual([a.get('href') for a in anchors], [
            '/skills/listen/', '/skills/spot/', '/skills/autohypnosis/', '/skills/balance/', '/skills/heal/'])
        self.assertNotIn('class', anchors[1])

    def test_other_contexts_and_parts_of_compounds_are_left_alone(self):
        value = ('<p><strong>Other heading</strong>: dagger, club.</p>'
                 '<h4>Weapon and Armor Proficiency</h4><p>dagger</p>'
                 '<p><strong>Weapon and Armor Proficiency</strong>: A psion is proficient with '
                 'the <em>silver</em> dagger, <em>dagger</em> of venom, greatclub, and <code>club</code>.</p>')
        result = enrich_class_features(value, lambda kind: {'club': '/items/club/', 'dagger': '/items/dagger/'})
        self.assertFalse(Fragment(result).anchors)

    def test_only_internal_destinations_are_inserted_after_sanitizing(self):
        value = ('<p><strong>Weapon and Armor Proficiency</strong>: dagger, club, shortspear, '
                 '<em onclick="bad()">quarterstaff</em>, heavy crossbow.</p><script>bad()</script>')
        terms = {'dagger': '//example.org/offsite/', 'club': 'outside/', 'shortspear': 'javascript:bad',
                 'quarterstaff': '/items/x/" onclick="bad/', 'heavy crossbow': '/items/heavy-crossbow/'}
        result = enrich_class_features(value, lambda kind: terms)
        self.assertEqual([a['href'] for a in Fragment(result).anchors], ['/items/heavy-crossbow/'])
        self.assertNotIn('onclick', str(result))
        self.assertNotIn('<script', str(result))

    def test_unrelated_text_does_not_load_any_index(self):
        resolve = Mock(side_effect=AssertionError)
        value = '<p>Before</p><ul><li>After &amp; test</li></ul>'
        self.assertEqual(str(enrich_class_features(value, resolve)), str(safe_catalog_html(value)))
        resolve.assert_not_called()

    def test_unicode_equivalent_aliases_with_different_targets_are_ambiguous(self):
        value = '<p><strong>Usar armas e armaduras</strong>: bordão.</p>'
        terms = {'bordão': '/items/one/', 'borda\u0303o': '/items/two/'}
        self.assertFalse(Fragment(enrich_class_features(value, lambda kind: terms)).anchors)
