import json
import unittest
from dataclasses import replace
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

    def test_rejects_corrupt_json_without_overwriting_it(self):
        record = '{"id":"one","amount":"1.00","description":"Coffee","category":"Food","date":"2024-01-02"}'
        cases = {
            "duplicate JSON key": ('[' + record.replace('"id":"one"', '"id":"one","id":"one"') + ']').encode(),
            "could not read expense data": b"[" * 10000 + b"]" * 10000,
            "invalid expense": ('[' + record.replace('"1.00"', '9' * 5000) + ']').encode(),
            "UTF-8": b'["\xff"]',
        }
        for message, content in cases.items():
            with self.subTest(message=message):
                self.data_path.write_bytes(content)
                # Some supported Python builds reject the integer before schema validation.
                if message == "invalid expense":
                    message = "invalid expense|could not read expense data"
                with self.assertRaisesRegex(RepositoryError, "(?i)" + message):
                    self.repository.load()
                self.assertEqual(self.data_path.read_bytes(), content)

    def test_rejects_unpaired_surrogates_on_load_and_save(self):
        original = Despesa("one", Decimal("1.00"), "Coffee \u2615", "Food", date(2024, 1, 2))
        self.repository.save([original])
        valid = self.data_path.read_bytes()
        record = json.loads(valid)[0]
        for field in ("id", "description", "category"):
            with self.subTest(field=field):
                invalid = json.dumps([{**record, field: "\ud800"}]).encode()
                self.data_path.write_bytes(invalid)
                with self.assertRaisesRegex(RepositoryError, field + " must contain valid Unicode"):
                    self.repository.load()
                self.assertEqual(self.data_path.read_bytes(), invalid)
                self.data_path.write_bytes(valid)
                with self.assertRaisesRegex(RepositoryError, field + " must contain valid Unicode"):
                    self.repository.save([replace(original, **{field: "\ud800"})])
                self.assertEqual(self.data_path.read_bytes(), valid)
                self.assertEqual(self.repository.load(), [original])
        self.assertEqual(list(self.data_path.parent.glob("*.tmp")), [])

    def test_failed_save_preserves_existing_data_and_cleans_temporary_file(self):
        original = Despesa("expense-1", Decimal("12.30"), "Coffee", "Food", date(2024, 1, 2))
        replacement = Despesa("expense-2", Decimal("5.00"), "Tea", "Food", date(2024, 1, 3))
        self.repository.save([original])
        previous_content = self.data_path.read_text(encoding="utf-8")

        failures = (
            ("json.dumps", {"side_effect": ValueError("serialization failed")}, "could not serialize"),
            ("tempfile.NamedTemporaryFile", {"side_effect": OSError("cannot create temp file")}, "could not save"),
            ("json.dumps", {"return_value": "\ud800"}, "could not save"),
            ("os.fsync", {"side_effect": OSError("could not sync temp file")}, "could not save"),
            ("os.replace", {"side_effect": OSError("could not replace snapshot")}, "could not save"),
        )
        for target, options, message in failures:
            with self.subTest(target=target, options=options):
                with patch("despesas.repository." + target, **options):
                    with self.assertRaisesRegex(RepositoryError, message):
                        self.repository.save([replacement])
                self.assertEqual(self.data_path.read_text(encoding="utf-8"), previous_content)
                self.assertEqual(self.repository.load(), [original])
                self.assertEqual(list(self.data_path.parent.glob("*.tmp")), [])

        self.repository.save([replacement])
        self.assertEqual(self.repository.load(), [replacement])

    def test_reports_save_and_temporary_cleanup_failures_together(self):
        original = Despesa("expense-1", Decimal("12.30"), "Coffee", "Food", date(2024, 1, 2))
        replacement = Despesa("expense-2", Decimal("5.00"), "Tea", "Food", date(2024, 1, 3))
        self.repository.save([original])
        previous_content = self.data_path.read_bytes()

        with patch("despesas.repository.os.replace", side_effect=OSError("replace failed")):
            with patch.object(Path, "unlink", side_effect=OSError("cleanup failed")):
                with self.assertRaises(RepositoryError) as caught:
                    self.repository.save([replacement])

        message = str(caught.exception)
        self.assertIn("replace failed", message)
        self.assertIn("cleanup failed", message)
        self.assertEqual(self.data_path.read_bytes(), previous_content)
        self.assertEqual(len(list(self.data_path.parent.glob("*.tmp"))), 1)


if __name__ == "__main__":
    unittest.main()
