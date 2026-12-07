"""Convert SRD imperial measures to the Brazilian edition's decimal scale."""

from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import re


_FEET = re.compile(
    r"(?<![\w.,])(?P<length>\d+(?:\.\d+|/\d+)?(?:[ -]\d+/\d+)?)"
    r"(?:-by-(?P<other>\d+(?:\.\d+)?))?"
    r"[-\s]+(?:ft\.?|foot|feet)\b",
    re.IGNORECASE,
)
_METRES = re.compile(r"(?<![\d,.])(\d+(?:[.,]\d+)?)\s+m\b")
_PT_FEET = re.compile(r"\d\s*(?:-\s*)?(?:pé|pés|ft\.?|foot|feet)\b", re.IGNORECASE)

# 5 feet = 1.5 metres in the Brazilian PHB scale.
INCH_TO_CM = Decimal('2.5')
POUND_TO_KG = Decimal('0.45')


def feet_to_metres(value):
    """Use the Brazilian edition's scale, where 5 feet is 1.5 metres."""
    feet = sum(Fraction(term) for term in re.split(r"[ -]", value))
    length = feet * Fraction(3, 10)
    return Decimal(length.numerator) / Decimal(length.denominator)


def feet_inches_to_metres(feet, inches=0):
    """Convert a height such as 4'10\" using 1 inch = 2.5 cm."""
    centimetres = (Decimal(feet) * 12 + Decimal(inches)) * INCH_TO_CM
    metres = centimetres / Decimal(100)
    return metres.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def pounds_to_kg(pounds):
    """Convert pounds with the Brazilian edition's 0.45 kg per pound scale."""
    kilograms = Decimal(pounds) * POUND_TO_KG
    return kilograms.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def format_metres(value):
    text = format(value, 'f').rstrip('0').rstrip('.')
    return text.replace('.', ',') + ' m'


def format_kilograms(value):
    text = format(value, 'f').rstrip('0').rstrip('.')
    return text.replace('.', ',') + ' kg'


def height_modifier_label(dice):
    return '+%s × 2,5 cm' % dice


def weight_modifier_label(dice=None):
    if dice is None:
        return '× 0,45 kg'
    return '× (%s) × 0,45 kg' % dice


def validate_metric_distances(english, portuguese):
    """Return EN with equivalent metric numbers for the numeric comparison."""
    if _PT_FEET.search(portuguese):
        raise ValueError("Medida em pés residual no PT-BR.")
    expected = Counter()

    def equivalent(match):
        lengths = [feet_to_metres(match["length"])]
        if match["other"] is not None:
            lengths.append(feet_to_metres(match["other"]))
        expected.update(lengths)
        return " ".join(f"{value:f} m" for value in lengths)

    metric_source = _FEET.sub(equivalent, english)
    found = Counter(Decimal(value.replace(",", ".")) for value in _METRES.findall(portuguese))
    if expected != found:
        raise ValueError(
            f"Metros esperados: {sorted(expected.elements())}; encontrados: {sorted(found.elements())}."
        )
    return metric_source
