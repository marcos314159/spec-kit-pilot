"""Expense operations and exact BRL summaries."""

from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import uuid4

from .models import Despesa
from .repository import ExpenseRepository
from .validation import (
    ValidationError,
    category_key,
    parse_amount,
    parse_date,
    parse_period,
    validate_category,
    validate_description,
)


class ExpenseNotFoundError(LookupError):
    """Raised when an operation targets an unknown expense identifier."""


@dataclass(frozen=True)
class CategoryTotal:
    category: str
    amount_cents: int


@dataclass(frozen=True)
class ExpenseSummary:
    count: int
    total_cents: int
    category_totals: tuple[CategoryTotal, ...]


def amount_to_cents(amount: Decimal) -> int:
    sign, digits, exponent = amount.as_tuple()
    coefficient = 0
    for digit in digits:
        coefficient = coefficient * 10 + digit
    cents = coefficient * (10 ** (exponent + 2))
    return -cents if sign else cents


def format_brl_cents(amount_cents: int) -> str:
    sign = "-" if amount_cents < 0 else ""
    whole, cents = divmod(abs(amount_cents), 100)
    # Decimal converts an int exactly without Python's decimal int-to-str limit.
    whole_text = format(Decimal(whole), ",f").replace(",", ".")
    return f"{sign}R$ {whole_text},{cents:02d}"


class ExpenseService:
    def __init__(self, repository: ExpenseRepository):
        self.repository = repository

    def create_expense(
        self,
        amount: str | Decimal,
        description: str,
        category: str,
        expense_date: str | date,
    ) -> Despesa:
        candidate = Despesa(
            id=uuid4().hex,
            amount=parse_amount(amount),
            description=validate_description(description),
            category=validate_category(category),
            date=parse_date(expense_date),
        )
        with self.repository.transaction():
            expenses = self.repository.load()
            expenses.append(candidate)
            self.repository.save(expenses)
        return candidate

    def list_expenses(
        self,
        category: Optional[str] = None,
        from_date: Optional[str | date] = None,
        to_date: Optional[str | date] = None,
    ) -> list[Despesa]:
        if (from_date is None) != (to_date is None):
            raise ValidationError("both period start and end dates are required")

        wanted_category = None
        if category is not None:
            wanted_category = category_key(validate_category(category))

        bounds = None
        if from_date is not None and to_date is not None:
            bounds = parse_period(from_date, to_date)

        expenses = self.repository.load()
        return [
            expense
            for expense in expenses
            if (wanted_category is None or category_key(expense.category) == wanted_category)
            and (bounds is None or bounds.start_date <= expense.date <= bounds.end_date)
        ]

    def summarize(
        self,
        category: Optional[str] = None,
        from_date: Optional[str | date] = None,
        to_date: Optional[str | date] = None,
    ) -> ExpenseSummary:
        expenses = self.list_expenses(category, from_date, to_date)
        total_cents = 0
        grouped: dict[str, CategoryTotal] = {}
        for expense in expenses:
            cents = amount_to_cents(expense.amount)
            total_cents += cents
            key = category_key(expense.category)
            current = grouped.get(key)
            if current is None:
                grouped[key] = CategoryTotal(expense.category, cents)
            else:
                grouped[key] = CategoryTotal(current.category, current.amount_cents + cents)
        return ExpenseSummary(len(expenses), total_cents, tuple(grouped.values()))

    def edit_expense(
        self,
        identifier: str,
        amount: Optional[str | Decimal] = None,
        description: Optional[str] = None,
        category: Optional[str] = None,
        expense_date: Optional[str | date] = None,
    ) -> Despesa:
        if all(value is None for value in (amount, description, category, expense_date)):
            raise ValidationError("at least one field must be provided for editing")

        with self.repository.transaction():
            expenses = self.repository.load()
            for index, expense in enumerate(expenses):
                if expense.id != identifier:
                    continue
                candidate = replace(
                    expense,
                    amount=expense.amount if amount is None else parse_amount(amount),
                    description=(
                        expense.description
                        if description is None
                        else validate_description(description)
                    ),
                    category=(
                        expense.category if category is None else validate_category(category)
                    ),
                    date=expense.date if expense_date is None else parse_date(expense_date),
                )
                expenses[index] = candidate
                self.repository.save(expenses)
                return candidate
        raise ExpenseNotFoundError(f"expense with id '{identifier}' was not found")

    def delete_expense(self, identifier: str) -> None:
        with self.repository.transaction():
            expenses = self.repository.load()
            remaining = [expense for expense in expenses if expense.id != identifier]
            if len(remaining) == len(expenses):
                raise ExpenseNotFoundError(f"expense with id '{identifier}' was not found")
            self.repository.save(remaining)
