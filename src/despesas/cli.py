"""Argument parsing and human-readable command output."""

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

from .repository import ExpenseRepository, RepositoryError
from .service import (
    ExpenseNotFoundError,
    ExpenseService,
    amount_to_cents,
    format_brl_cents,
)
from .validation import ValidationError


WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = Path(".data") / "despesas.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="despesas")
    parser.add_argument("--data-file", help="JSON file path (defaults to .data/despesas.json)")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="register an expense")
    add.add_argument("--amount", required=True)
    add.add_argument("--description", required=True)
    add.add_argument("--category", required=True)
    add.add_argument("--date", required=True, dest="expense_date")

    for command in ("list", "summary"):
        query = commands.add_parser(command, help=f"{command} expenses")
        query.add_argument("--category")
        query.add_argument("--from-date")
        query.add_argument("--to-date")

    edit = commands.add_parser("edit", help="edit an expense")
    edit.add_argument("id")
    edit.add_argument("--amount")
    edit.add_argument("--description")
    edit.add_argument("--category")
    edit.add_argument("--date", dest="expense_date")

    delete = commands.add_parser("delete", help="delete an expense")
    delete.add_argument("id")
    return parser


def resolve_data_path(value: Optional[str]) -> Path:
    candidate = DEFAULT_DATA_PATH if value is None else Path(value)
    try:
        resolved = (WORKSPACE_ROOT / candidate).resolve()
    except (OSError, RuntimeError, ValueError) as error:
        raise ValidationError(f"could not resolve data file path: {error}") from error
    try:
        resolved.relative_to(WORKSPACE_ROOT)
    except ValueError:
        raise ValidationError("data file path must be inside the workspace") from None
    if resolved == WORKSPACE_ROOT or resolved.is_dir():
        raise ValidationError("data file path must name a file, not a workspace root or directory")
    name = resolved.name.casefold()
    if name.startswith(".") and name.endswith(".lock"):
        raise ValidationError("data file path uses a reserved lock file name")
    return resolved


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    arguments = parser.parse_args(argv)
    try:
        data_path = resolve_data_path(arguments.data_file)
        service = ExpenseService(ExpenseRepository(data_path))
        if arguments.command == "add":
            expense = service.create_expense(
                arguments.amount,
                arguments.description,
                arguments.category,
                arguments.expense_date,
            )
            print(f"Despesa registrada com sucesso. ID: {expense.id}")
        elif arguments.command == "list":
            expenses = service.list_expenses(
                arguments.category, arguments.from_date, arguments.to_date
            )
            if not expenses:
                print("Nenhuma despesa encontrada.")
                return 0
            for index, expense in enumerate(expenses):
                if index:
                    print()
                print(f"ID: {expense.id}")
                print(f"Valor: {format_brl_cents(amount_to_cents(expense.amount))}")
                print(f"Descrição: {expense.description}")
                print(f"Categoria: {expense.category}")
                print(f"Data: {expense.date.isoformat()}")
        elif arguments.command == "summary":
            summary = service.summarize(
                arguments.category, arguments.from_date, arguments.to_date
            )
            if summary.count == 0:
                print("Nenhuma despesa encontrada.")
            print(f"Total: {format_brl_cents(summary.total_cents)}")
            for category_total in summary.category_totals:
                print(
                    f"{category_total.category}: "
                    f"{format_brl_cents(category_total.amount_cents)}"
                )
        elif arguments.command == "edit":
            expense = service.edit_expense(
                arguments.id,
                amount=arguments.amount,
                description=arguments.description,
                category=arguments.category,
                expense_date=arguments.expense_date,
            )
            print(f"Despesa {expense.id} atualizada com sucesso.")
        elif arguments.command == "delete":
            service.delete_expense(arguments.id)
            print(f"Despesa {arguments.id} excluída com sucesso.")
        return 0
    except (ValidationError, RepositoryError, ExpenseNotFoundError) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 2
