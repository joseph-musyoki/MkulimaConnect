"""Reusable validators (usable on model fields and serializer fields)."""
from decimal import Decimal

from django.core.exceptions import ValidationError

from .utilities import normalize_kenyan_phone


def validate_kenyan_phone(value):
    """Accepts any common Kenyan format; the value is only validated here."""
    try:
        normalize_kenyan_phone(value)
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc


def validate_positive_decimal(value):
    if value is None or Decimal(value) <= 0:
        raise ValidationError("Value must be greater than zero.")


def validate_non_negative_decimal(value):
    if value is None or Decimal(value) < 0:
        raise ValidationError("Value cannot be negative.")
