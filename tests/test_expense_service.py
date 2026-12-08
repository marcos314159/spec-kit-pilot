import unittest
from datetime import date
from pathlib import Path
from decimal import Decimal

from despesas.repository import ExpenseRepository
from despesas.service import ExpenseNotFoundError, ExpenseService
from despesas.validation import ValidationError
from tests import temporary_directory


class ExpenseServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.data_path = Path(self.temp.name) / "despesas.json"
        self.service = ExpenseService(ExpenseRepository(self.data_path))

    # T007 follows data-model.md: Despesa.id, amount, description, category, and date.
    def test_create_and_list_expenses_with_all_fields(self):
        expense = self.service.create_expense(
            "12.30", "Coffee", "Food", "2024-01-02"
        )
        self.assertEqual(expense.amount, Decimal("12.30"))
        self.assertEqual(expense.description, "Coffee")
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.date, date(2024, 1, 2))
        self.assertEqual(self.service.list_expenses(), [expense])

    def test_generated_identifiers_are_unique(self):
        first = self.service.create_expense("1.00", "First", "Other", "2024-01-01")
        second = self.service.create_expense("2.00", "Second", "Other", "2024-01-02")
        self.assertNotEqual(first.id, second.id)

    def test_expenses_persist_when_service_is_recreated(self):
        original = self.service.create_expense("3.45", "Lunch", "Food", "2024-02-03")
        restarted = ExpenseService(ExpenseRepository(self.data_path))
        self.assertEqual(restarted.list_expenses(), [original])

    def test_rejected_input_does_not_mutate_saved_expenses(self):
        original = self.service.create_expense("3.45", "Lunch", "Food", "2024-02-03")
        previous_content = self.data_path.read_text(encoding="utf-8")
        with self.assertRaises(ValidationError):
            self.service.create_expense("0", "Invalid", "Other", "2024-02-04")
        self.assertEqual(self.data_path.read_text(encoding="utf-8"), previous_content)
        self.assertEqual(self.service.list_expenses(), [original])

    # T012 follows data-model.md: Despesa.amount, category, date and Período.start_date/end_date.
    def test_date_filters_include_both_period_boundaries(self):
        before = self.service.create_expense("1.00", "Before", "Other", "2024-01-01")
        first = self.service.create_expense("2.00", "First", "Other", "2024-01-02")
        last = self.service.create_expense("3.00", "Last", "Other", "2024-01-04")
        after = self.service.create_expense("4.00", "After", "Other", "2024-01-05")

        result = self.service.list_expenses(from_date="2024-01-02", to_date="2024-01-04")
        self.assertEqual(result, [first, last])
        self.assertNotIn(before, result)
        self.assertNotIn(after, result)

    def test_category_and_period_filters_can_be_combined(self):
        match = self.service.create_expense("1.00", "Match", "Food", "2024-01-02")
        self.service.create_expense("2.00", "Wrong category", "Travel", "2024-01-02")
        self.service.create_expense("3.00", "Wrong period", "Food", "2024-01-04")

        self.assertEqual(
            self.service.list_expenses(
                category=" food ",
                from_date="2024-01-01",
                to_date="2024-01-03",
            ),
            [match],
        )

    def test_category_matching_and_summary_grouping_ignore_case_and_edge_spaces(self):
        first = self.service.create_expense("10.01", "First", " Food ", "2024-01-01")
        second = self.service.create_expense("20.02", "Second", "food", "2024-01-02")

        self.assertEqual(self.service.list_expenses(category="FOOD"), [first, second])
        summary = self.service.summarize()
        self.assertEqual(summary.total_cents, 3003)
        self.assertEqual(len(summary.category_totals), 1)
        self.assertEqual(summary.category_totals[0].category, " Food ")
        self.assertEqual(summary.category_totals[0].amount_cents, 3003)

    def test_empty_filter_returns_zero_total_summary(self):
        self.service.create_expense("1.00", "Existing", "Food", "2024-01-01")
        self.assertEqual(
            self.service.list_expenses(category="No match"),
            [],
        )
        summary = self.service.summarize(category="No match")
        self.assertEqual(summary.count, 0)
        self.assertEqual(summary.total_cents, 0)
        self.assertEqual(summary.category_totals, ())

    def test_aggregation_is_exact_for_values_larger_than_decimal_context_precision(self):
        large = "999999999999999999999999999999.99"
        self.service.create_expense(large, "First", "Food", "2024-01-01")
        self.service.create_expense(large, "Second", "food", "2024-01-02")

        summary = self.service.summarize()
        expected_cents = 199999999999999999999999999999998
        self.assertEqual(summary.total_cents, expected_cents)
        self.assertEqual(summary.category_totals[0].amount_cents, expected_cents)

    # T016 follows the Despesa fields and lifecycle rules in data-model.md.
    def test_partial_edit_preserves_other_fields_and_stable_identifier(self):
        original = self.service.create_expense(
            "3.45", "Lunch", "Food", "2024-02-03"
        )
        edited = self.service.edit_expense(original.id, description="Dinner")

        self.assertEqual(edited.id, original.id)
        self.assertEqual(edited.amount, original.amount)
        self.assertEqual(edited.description, "Dinner")
        self.assertEqual(edited.category, original.category)
        self.assertEqual(edited.date, original.date)
        self.assertEqual(self.service.list_expenses(), [edited])

    def test_rejected_edit_does_not_mutate_saved_expenses(self):
        original = self.service.create_expense(
            "3.45", "Lunch", "Food", "2024-02-03"
        )
        previous_content = self.data_path.read_text(encoding="utf-8")
        with self.assertRaises(ValidationError):
            self.service.edit_expense(original.id, amount="0", description="Dinner")
        self.assertEqual(self.data_path.read_text(encoding="utf-8"), previous_content)
        self.assertEqual(self.service.list_expenses(), [original])

    def test_delete_removes_only_target_expense(self):
        first = self.service.create_expense("1.00", "First", "Other", "2024-01-01")
        second = self.service.create_expense("2.00", "Second", "Other", "2024-01-02")
        self.service.delete_expense(first.id)
        self.assertEqual(self.service.list_expenses(), [second])

    def test_edit_and_delete_report_missing_identifiers(self):
        with self.assertRaises(ExpenseNotFoundError):
            self.service.edit_expense("missing", description="No record")
        with self.assertRaises(ExpenseNotFoundError):
            self.service.delete_expense("missing")


if __name__ == "__main__":
    unittest.main()
