"""JSON persistence for confirmed expenses."""

import json
import os
import tempfile
from decimal import Decimal
from pathlib import Path
from typing import Iterable

from .models import Despesa
from .validation import ValidationError, parse_amount, parse_date, validate_category, validate_description


class RepositoryError(Exception):
    """Raised when expense data cannot be loaded or saved safely."""


class ExpenseRepository:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def load(self) -> list[Despesa]:
        try:
            with self.path.open("r", encoding="utf-8") as data_file:
                data = json.load(data_file)
        except FileNotFoundError:
            return []
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise RepositoryError(f"could not read expense data from {self.path}: {error}") from error

        if not isinstance(data, list):
            raise RepositoryError(f"expense data in {self.path} must be a JSON array")

        expenses = []
        identifiers = set()
        for index, record in enumerate(data):
            try:
                expense = self._decode_record(record)
                if expense.id in identifiers:
                    raise ValidationError("id must be unique")
                identifiers.add(expense.id)
            except ValidationError as error:
                raise RepositoryError(
                    f"invalid expense at index {index} in {self.path}: {error}"
                ) from error
            expenses.append(expense)
        return expenses

    def save(self, expenses: Iterable[Despesa]) -> None:
        records = list(expenses)
        identifiers = set()
        for index, expense in enumerate(records):
            if not isinstance(expense, Despesa):
                raise RepositoryError(f"item at index {index} is not an expense")
            try:
                self._validate_expense(expense)
                if expense.id in identifiers:
                    raise ValidationError("id must be unique")
                identifiers.add(expense.id)
            except ValidationError as error:
                raise RepositoryError(f"invalid expense at index {index}: {error}") from error

        try:
            serialized = json.dumps(
                [self._encode_record(expense) for expense in records],
                ensure_ascii=False,
                indent=2,
            )
        except (TypeError, ValueError) as error:
            raise RepositoryError(f"could not serialize expense data: {error}") from error

        temporary_path = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(serialized)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            os.replace(temporary_path, self.path)
        except OSError as error:
            if temporary_path is not None:
                try:
                    temporary_path.unlink()
                except FileNotFoundError:
                    pass
                except OSError:
                    pass
            raise RepositoryError(f"could not save expense data to {self.path}: {error}") from error

    @staticmethod
    def _decode_record(record: object) -> Despesa:
        if not isinstance(record, dict):
            raise ValidationError("record must be a JSON object")
        expected_fields = {"id", "amount", "description", "category", "date"}
        if set(record) != expected_fields:
            raise ValidationError("record must contain id, amount, description, category, and date")

        identifier = record["id"]
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValidationError("id must not be empty")
        amount_value = record["amount"]
        if not isinstance(amount_value, str):
            raise ValidationError("amount must be a decimal string")

        return Despesa(
            id=identifier,
            amount=parse_amount(amount_value),
            description=validate_description(record["description"]),
            category=validate_category(record["category"]),
            date=parse_date(record["date"]),
        )

    @staticmethod
    def _validate_expense(expense: Despesa) -> None:
        if not isinstance(expense.id, str) or not expense.id.strip():
            raise ValidationError("id must not be empty")
        if not isinstance(expense.amount, Decimal):
            raise ValidationError("amount must be a Decimal")
        parse_amount(expense.amount)
        validate_description(expense.description)
        validate_category(expense.category)
        parse_date(expense.date)

    @staticmethod
    def _encode_record(expense: Despesa) -> dict[str, str]:
        return {
            "id": expense.id,
            "amount": format(expense.amount, "f"),
            "description": expense.description,
            "category": expense.category,
            "date": expense.date.isoformat(),
        }
