"""Domain values for expenses and inclusive date periods."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Despesa:
    id: str
    amount: Decimal
    description: str
    category: str
    date: date


@dataclass(frozen=True)
class Periodo:
    start_date: date
    end_date: date
