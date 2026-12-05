import json
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from despesas.models import Despesa
from despesas.repository import ExpenseRepository, RepositoryError
from tests import temporary_directory


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.data_path = Path(self.temp.name) / "despesas.json"
        self.repository = ExpenseRepository(self.data_path)

    def test_missing_data_file_loads_as_empty(self):
        self.assertEqual(self.repository.load(), [])

    def test_round_trips_validated_expense_records(self):
        original = Despesa("expense-1", Decimal("12.30"), "Coffee", "Food", date(2024, 1, 2))
        self.repository.save([original])
        self.assertEqual(self.repository.load(), [original])

    def test_malformed_json_is_reported_without_replacing_file(self):
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        self.data_path.write_text("{", encoding="utf-8")
        with self.assertRaisesRegex(RepositoryError, "could not read expense data"):
            self.repository.load()
        self.assertEqual(self.data_path.read_text(encoding="utf-8"), "{")

    def test_invalid_records_are_reported(self):
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        self.data_path.write_text(json.dumps([{"id": "missing-fields"}]), encoding="utf-8")
        with self.assertRaisesRegex(RepositoryError, "invalid expense at index 0"):
            self.repository.load()

    def test_failed_replace_preserves_existing_data(self):
        original = Despesa("expense-1", Decimal("12.30"), "Coffee", "Food", date(2024, 1, 2))
        replacement = Despesa("expense-2", Decimal("5.00"), "Tea", "Food", date(2024, 1, 3))
        self.repository.save([original])
        previous_content = self.data_path.read_text(encoding="utf-8")

        with patch("despesas.repository.os.replace", side_effect=OSError("simulated failure")):
            with self.assertRaisesRegex(RepositoryError, "could not save expense data"):
                self.repository.save([replacement])

        self.assertEqual(self.data_path.read_text(encoding="utf-8"), previous_content)
        self.assertEqual(self.repository.load(), [original])


if __name__ == "__main__":
    unittest.main()
