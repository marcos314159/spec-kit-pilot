import unittest
from datetime import date
from decimal import Decimal

from despesas.models import Periodo
from despesas.validation import (
    ValidationError,
    category_key,
    parse_amount,
    parse_date,
    parse_period,
    validate_category,
    validate_description,
)


class ValidationTests(unittest.TestCase):
    def test_accepts_positive_brl_amounts_with_at_most_two_decimal_places(self):
        self.assertEqual(parse_amount("0.01"), Decimal("0.01"))
        self.assertEqual(parse_amount("123.4"), Decimal("123.4"))

    def test_rejects_invalid_brl_amounts_without_rounding(self):
        for value in ("", "abc", "NaN", "Infinity", "0", "-1", "1.001"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                parse_amount(value)

    def test_rejects_blank_description_and_category(self):
        for validator in (validate_description, validate_category):
            with self.subTest(validator=validator.__name__):
                with self.assertRaises(ValidationError):
                    validator("  \t")

    def test_preserves_nonblank_description_and_category_labels(self):
        self.assertEqual(validate_description(" Coffee "), " Coffee ")
        self.assertEqual(validate_category(" Food "), " Food ")
        self.assertEqual(category_key(" Food "), "food")

    def test_parses_only_valid_iso_calendar_dates(self):
        self.assertEqual(parse_date("2024-02-29"), date(2024, 2, 29))
        for value in ("2023-02-29", "2024-2-09", "20240209"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                parse_date(value)

    def test_period_bounds_are_inclusive_and_ordered(self):
        start, end = parse_period("2024-01-01", "2024-01-01")
        self.assertEqual(start, end)
        self.assertEqual(Periodo(start, end).start_date, start)
        with self.assertRaisesRegex(ValidationError, "on or before"):
            parse_period("2024-01-02", "2024-01-01")


if __name__ == "__main__":
    unittest.main()
