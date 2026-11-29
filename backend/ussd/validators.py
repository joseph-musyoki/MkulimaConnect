"""Validation of free-text USSD input."""
from decimal import Decimal, InvalidOperation


def parse_positive_decimal(text):
    """Returns a Decimal > 0 or None when the input is not a valid positive number."""
    try:
        value = Decimal(text.strip().replace(",", ""))
    except (InvalidOperation, AttributeError):
        return None
    return value if value > 0 and value < Decimal("100000000") else None


def clean_name(text, min_len=2, max_len=60):
    text = " ".join((text or "").split())
    return text if min_len <= len(text) <= max_len and not text.isdigit() else None
