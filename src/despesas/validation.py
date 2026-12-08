"""Input parsing and validation for expense fields."""

from datetime import date
from decimal import Decimal, InvalidOperation

from .models import Periodo


class ValidationError(ValueError):
    """Raised when an expense field does not meet its domain constraints."""


def parse_amount(value: str | Decimal) -> Decimal:
    if isinstance(value, Decimal):
        amount = value
    else:
        try:
            amount = Decimal(value.strip())
        except (AttributeError, InvalidOperation, TypeError, ValueError):
            raise ValidationError("amount must be a valid BRL number") from None

    if not amount.is_finite():
        raise ValidationError("amount must be finite")
    if amount <= 0:
        raise ValidationError("amount must be greater than zero")
    if amount.as_tuple().exponent < -2:
        raise ValidationError("amount must have at most two decimal places")
    return amount


def validate_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} must not be empty")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValidationError(f"{field} must contain valid Unicode") from None
    return value


def validate_description(value: str) -> str:
    return validate_text(value, "description")


def validate_category(value: str) -> str:
    return validate_text(value, "category")


def parse_date(value: str | date) -> date:
    if type(value) is date:
        return value
    if not isinstance(value, str):
        raise ValidationError("date must use YYYY-MM-DD format")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValidationError("date must be a valid YYYY-MM-DD calendar date") from None
    if parsed.isoformat() != value:
        raise ValidationError("date must use YYYY-MM-DD format")
    return parsed


def parse_period(start_date: str | date, end_date: str | date) -> Periodo:
    start = parse_date(start_date)
    end = parse_date(end_date)
    if start > end:
        raise ValidationError("period start date must be on or before end date")
    return Periodo(start, end)


def category_key(category: str) -> str:
    return category.strip().casefold()
