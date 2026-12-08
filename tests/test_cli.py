import contextlib
import io
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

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
        root = self.data_path.parent / "workspace"
        with patch("despesas.cli.WORKSPACE_ROOT", root):
            with self.assertRaisesRegex(ValidationError, "inside the workspace"):
                resolve_data_path(str(Path("..") / "outside.json"))

    def test_rejects_workspace_root_and_existing_directory_before_writes(self):
        root = Path(self.temp.name) / "synthetic-workspace"
        root.mkdir()
        directory = root / "data-directory"
        directory.mkdir()
        with patch("despesas.cli.WORKSPACE_ROOT", root):
            for path in (root, directory):
                with self.subTest(path=path):
                    with self.assertRaisesRegex(ValidationError, "must name a file"):
                        resolve_data_path(str(path))
                    errors = io.StringIO()
                    with contextlib.redirect_stderr(errors):
                        status = main(["--data-file", str(path), "list"])
                    self.assertEqual(status, 2)
                    self.assertIn("must name a file", errors.getvalue())
        self.assertEqual(list(root.rglob("*.lock")), [])
        self.assertEqual(list(root.rglob("*.tmp")), [])

    def test_rejects_a_lock_file_as_a_data_file(self):
        with self.assertRaisesRegex(ValidationError, "reserved lock file name"):
            resolve_data_path(str(self.data_path.with_name(".despesas.json.lock")))

    def test_handles_lock_open_failure_without_mutating_the_snapshot(self):
        identifier = self.add_expense("1.00", "Coffee", "Food", "2024-01-02")
        previous = self.data_path.read_bytes()
        lock = self.data_path.with_name(".despesas.json.lock")
        lock.unlink()
        lock.mkdir()
        status, output, errors = self.run_cli("edit", identifier, "--amount", "2.00")
        self.assertEqual((status, output), (2, ""))
        self.assertIn("could not lock expense data", errors)
        self.assertEqual(self.data_path.read_bytes(), previous)

    def test_reports_failed_replace_and_releases_the_transaction(self):
        identifier = self.add_expense("1.00", "Coffee", "Food", "2024-01-02")
        previous = self.data_path.read_bytes()
        with patch("despesas.repository.os.replace", side_effect=OSError("simulated failure")):
            status, output, errors = self.run_cli("edit", identifier, "--amount", "2.00")
        self.assertEqual((status, output), (2, ""))
        self.assertIn("could not save expense data", errors)
        self.assertIn("simulated failure", errors)
        self.assertEqual(self.data_path.read_bytes(), previous)
        self.assertEqual(list(self.data_path.parent.glob("*.tmp")), [])
        status, _, errors = self.run_cli("edit", identifier, "--amount", "3.00")
        self.assertEqual(status, 0, errors)

    def test_lists_and_sums_amounts_beyond_the_default_int_string_limit(self):
        groups = 1500
        self.add_expense(f"{'9' * (3 * groups)}.99", "Large", "Food", "2024-01-02")
        self.add_expense("0.01", "Cent", "food", "2024-01-03")
        status, listing, errors = self.run_cli("list")
        self.assertEqual(status, 0, errors)
        self.assertIn("Valor: R$ 999" + ".999" * (groups - 1) + ",99", listing)
        status, summary, errors = self.run_cli("summary")
        total = "R$ 1" + ".000" * groups + ",00"
        self.assertEqual(status, 0, errors)
        self.assertEqual(summary.splitlines(), [f"Total: {total}", f"Food: {total}"])

    def test_invalid_unicode_input_does_not_change_saved_data(self):
        identifier = self.add_expense("1.00", "Coffee", "Food", "2024-01-02")
        previous = self.data_path.read_bytes()
        status, output, errors = self.run_cli("edit", identifier, "--description", "\ud800")
        self.assertEqual((status, output), (2, ""))
        self.assertIn("description must contain valid Unicode", errors)
        self.assertEqual(self.data_path.read_bytes(), previous)

    def test_module_lists_unicode_when_stdout_uses_ascii(self):
        self.add_expense("1.00", "Caf\u00e9 \u2615", "Food", "2024-01-02")
        result = subprocess.run(
            [sys.executable, "-B", "-m", "despesas", "--data-file", str(self.data_path), "list"],
            env={**os.environ, "PYTHONIOENCODING": "ascii"},
            capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(r"Caf\xe9 \u2615", result.stdout)

    def test_independent_cli_mutations_lock_before_read_and_through_save(self):
        # Pause one real CLI entry point after reading its snapshot. A second must wait.
        script = """
import runpy
import sys
import os
from pathlib import Path
from despesas.repository import ExpenseRepository

marker, pause = sys.argv[1:3]
del sys.argv[1:3]
original_replace = os.replace

def replace(source, destination):
    if pause == "yes":
        Path(marker).touch()
        if not sys.stdin.readline():
            raise RuntimeError("test did not release writer before replace")
    return original_replace(source, destination)

os.replace = replace
if os.name == "nt":
    import msvcrt
    original_lock = msvcrt.locking
    def locking(*args):
        if pause == "no":
            Path(marker).touch()
        return original_lock(*args)
    msvcrt.locking = locking
else:
    import fcntl
    original_lock = fcntl.flock
    def flock(*args):
        if pause == "no":
            Path(marker).touch()
        return original_lock(*args)
    fcntl.flock = flock
runpy.run_module("despesas", run_name="__main__")
"""
        def start(marker, pause, command):
            process = subprocess.Popen(
                [sys.executable, "-B", "-c", script, str(marker), pause,
                 "--data-file", str(self.data_path), *command],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            self.addCleanup(self.stop_process, process)
            deadline = time.monotonic() + 10
            while not marker.exists():
                if process.poll() is not None:
                    self.fail(process.communicate()[1])
                if time.monotonic() >= deadline:
                    self.fail(f"CLI did not reach {marker.name}")
                time.sleep(0.01)
            return process

        for first_action, second_action in (("add", "edit"), ("edit", "delete"), ("delete", "add")):
            with self.subTest(first=first_action, second=second_action):
                self.data_path.unlink(missing_ok=True)
                first_id = self.add_expense("1.00", "First original", "Food", "2024-01-02")
                second_id = self.add_expense("1.00", "Second original", "Food", "2024-01-02")

                def command(action, identifier, label):
                    if action == "add":
                        return ("add", "--amount", "1.00", "--description", label, "--category",
                                "Food", "--date", "2024-01-02")
                    if action == "edit":
                        return ("edit", identifier, "--description", label)
                    return ("delete", identifier)

                label = f"{first_action}-{second_action}"
                first = start(self.data_path.parent / (label + "-replace"), "yes",
                              command(first_action, first_id, "First change"))
                second = start(
                    self.data_path.parent / (label + "-lock-attempt"),
                    "no",
                    command(second_action, second_id, "Second change"),
                )
                try:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        second.communicate(timeout=0.5)
                    for process, release in ((first, "\n"), (second, None)):
                        _, errors = process.communicate(input=release, timeout=20)
                        self.assertEqual(process.returncode, 0, errors)
                finally:
                    self.stop_process(first)
                    self.stop_process(second)
                status, listing, errors = self.run_cli("list")
                self.assertEqual(status, 0, errors)
                for action, side in ((first_action, "First"), (second_action, "Second")):
                    self.assertEqual(f"{side} original" in listing, action == "add")
                    self.assertEqual(f"{side} change" in listing, action != "delete")

    @staticmethod
    def stop_process(process):
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=10)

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
