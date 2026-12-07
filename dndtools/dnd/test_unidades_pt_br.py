from decimal import Decimal
from django.test import SimpleTestCase

from dnd.unidades_pt_br import (
    feet_inches_to_metres, feet_to_metres, format_kilograms, format_metres,
    pounds_to_kg, validate_metric_distances,
)


class UnidadesPtBrTests(SimpleTestCase):
    def test_five_feet_is_one_and_a_half_metres(self):
        self.assertEqual(feet_to_metres('5'), Decimal('1.5'))
        self.assertEqual(format_metres(feet_inches_to_metres(4, 10)), '1,45 m')
        self.assertEqual(format_kilograms(pounds_to_kg(120)), '54 kg')

    def test_portuguese_copy_must_use_metric_distances(self):
        validate_metric_distances('A burst with a 20-ft. radius.', 'Uma explosão com raio de 6 m.')
        with self.assertRaises(ValueError):
            validate_metric_distances('A burst with a 20-ft. radius.', 'Uma explosão com raio de 20 pés.')
