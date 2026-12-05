import contextlib
import io
import unittest
from pathlib import Path

from despesas.cli import main, resolve_data_path
from despesas.validation import ValidationError
from tests import temporary_directory


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.data_path = Path(self.temp.name) / "despesas.json"

    def run_cli(self, *arguments):
        output = io.StringIO()
        errors = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            status = main(["--data-file", str(self.data_path), *arguments])
        return status, output.getvalue(), errors.getvalue()

    def test_registers_and_lists_expense_with_brl_amount_and_fields(self):
        status, added, errors = self.run_cli(
            "add",
            "--amount",
            "12.30",
            "--description",
            "Coffee",
            "--category",
            "Food",
            "--date",
            "2024-01-02",
        )
        self.assertEqual(status, 0)
        self.assertIn("ID:", added)
        self.assertEqual(errors, "")

        status, listing, errors = self.run_cli("list")
        self.assertEqual(status, 0)
        self.assertIn("12,30", listing)
        self.assertIn("Coffee", listing)
        self.assertIn("Food", listing)
        self.assertIn("2024-01-02", listing)
        self.assertIn(added.split("ID: ", 1)[1].strip(), listing)
        self.assertEqual(errors, "")

    def test_validation_error_is_explained_and_does_not_change_data(self):
        self.run_cli(
            "add",
            "--amount",
            "12.30",
            "--description",
            "Coffee",
            "--category",
            "Food",
            "--date",
            "2024-01-02",
        )
        previous_content = self.data_path.read_text(encoding="utf-8")
        status, _, errors = self.run_cli(
            "add",
            "--amount",
            "1.001",
            "--description",
            "Invalid",
            "--category",
            "Other",
            "--date",
            "2024-01-03",
        )
        self.assertEqual(status, 2)
        self.assertIn("amount", errors)
        self.assertEqual(self.data_path.read_text(encoding="utf-8"), previous_content)

    def test_empty_list_has_clear_output(self):
        status, output, errors = self.run_cli("list")
        self.assertEqual(status, 0)
        self.assertIn("Nenhuma despesa", output)
        self.assertEqual(errors, "")

    def test_list_applies_combined_category_and_inclusive_period_filters(self):
        self.add_expense("1.00", "Included", "Food", "2024-01-02")
        self.add_expense("2.00", "Wrong category", "Travel", "2024-01-02")
        self.add_expense("3.00", "Wrong period", "Food", "2024-01-04")
        status, output, errors = self.run_cli(
            "list",
            "--category",
            " food ",
            "--from-date",
            "2024-01-01",
            "--to-date",
            "2024-01-03",
        )
        self.assertEqual(status, 0)
        self.assertIn("Included", output)
        self.assertNotIn("Wrong category", output)
        self.assertNotIn("Wrong period", output)
        self.assertEqual(errors, "")

    def test_summary_displays_total_and_normalized_category_subtotal(self):
        self.add_expense("10.01", "First", " Food ", "2024-01-01")
        self.add_expense("20.02", "Second", "food", "2024-01-02")
        status, output, errors = self.run_cli("summary")
        self.assertEqual(status, 0)
        self.assertIn("Total: R$ 30,03", output)
        self.assertIn(" Food : R$ 30,03", output)
        self.assertEqual(output.count("R$ 30,03"), 2)
        self.assertEqual(errors, "")

    def test_empty_summary_displays_zero_total(self):
        status, output, errors = self.run_cli("summary", "--category", "No match")
        self.assertEqual(status, 0)
        self.assertIn("Nenhuma despesa encontrada.", output)
        self.assertIn("Total: R$ 0,00", output)
        self.assertEqual(errors, "")

    def test_edit_changes_only_supplied_field(self):
        identifier = self.add_expense("3.45", "Lunch", "Food", "2024-02-03")
        status, output, errors = self.run_cli("edit", identifier, "--description", "Dinner")
        self.assertEqual(status, 0)
        self.assertIn("atualizada", output)
        self.assertEqual(errors, "")

        status, listing, errors = self.run_cli("list")
        self.assertEqual(status, 0)
        self.assertIn(identifier, listing)
        self.assertIn("Dinner", listing)
        self.assertIn("3,45", listing)
        self.assertIn("Food", listing)
        self.assertIn("2024-02-03", listing)
        self.assertNotIn("Lunch", listing)
        self.assertEqual(errors, "")

    def test_invalid_edit_is_reported_without_mutating_data(self):
        identifier = self.add_expense("3.45", "Lunch", "Food", "2024-02-03")
        previous_content = self.data_path.read_text(encoding="utf-8")
        status, _, errors = self.run_cli("edit", identifier, "--amount", "0")
        self.assertEqual(status, 2)
        self.assertIn("amount", errors)
        self.assertEqual(self.data_path.read_text(encoding="utf-8"), previous_content)

    def test_delete_isolates_target_record(self):
        first = self.add_expense("1.00", "First", "Other", "2024-01-01")
        second = self.add_expense("2.00", "Second", "Other", "2024-01-02")
        status, output, errors = self.run_cli("delete", first)
        self.assertEqual(status, 0)
        self.assertIn(first, output)
        self.assertEqual(errors, "")

        status, listing, errors = self.run_cli("list")
        self.assertEqual(status, 0)
        self.assertNotIn(first, listing)
        self.assertIn(second, listing)
        self.assertIn("Second", listing)
        self.assertEqual(errors, "")

    def test_unknown_identifiers_are_reported_for_edit_and_delete(self):
        for operation in (("edit", "missing", "--description", "Unused"), ("delete", "missing")):
            with self.subTest(operation=operation):
                status, _, errors = self.run_cli(*operation)
                self.assertEqual(status, 2)
                self.assertIn("was not found", errors)

    def test_data_file_outside_workspace_is_rejected(self):
        with self.assertRaisesRegex(ValidationError, "inside the workspace"):
            resolve_data_path("..\\..\\outside.json")

    def add_expense(self, amount, description, category, expense_date):
        status, output, errors = self.run_cli(
            "add",
            "--amount",
            amount,
            "--description",
            description,
            "--category",
            category,
            "--date",
            expense_date,
        )
        self.assertEqual(status, 0, errors)
        return output.split("ID: ", 1)[1].strip()


if __name__ == "__main__":
    unittest.main()
