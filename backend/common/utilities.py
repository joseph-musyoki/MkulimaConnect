"""Small helpers used across the backend."""
import re
import secrets
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from django.utils import timezone

# Kenyan mobile numbers in international format: 2547XXXXXXXX or 2541XXXXXXXX
_KE_PHONE_RE = re.compile(r"^254[17]\d{8}$")


def normalize_kenyan_phone(raw) -> str:
    
    if raw is None:
        raise ValueError("Phone number is required.")

    digits = re.sub(r"[\s\-()]", "", str(raw))

    if digits.startswith("+"):
        digits = digits[1:]

    if digits.startswith("0"):
        digits = "254" + digits[1:]

    elif re.fullmatch(r"[17]\d{8}", digits):
        digits = "254" + digits

    if not _KE_PHONE_RE.fullmatch(digits):
        raise ValueError(
            "Enter a valid Kenyan phone number, "
            "e.g. 0712345678 or +254712345678."
        )

    return digits
   
    if raw is None:
        raise ValueError("Phone number is required.")
    digits = re.sub(r"[\s\-()]", "", str(raw))
    if digits.startswith("+"):
        digits = digits[1:]
    if digits.startswith("0"):
        digits = "254" + digits[1:]
    elif re.match(r"^[17]\d{8}$", digits):
        digits = "254" + digits
    if not _KE_PHONE_RE.match(digits):
        raise ValueError("Enter a valid Kenyan phone number, e.g. 0712345678 or +254712345678.")
    return digits


def money(value) -> Decimal:
    """Round to 2 decimal places using normal commercial rounding."""
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def whole_shillings_ceiling(value) -> Decimal:
    """M-Pesa STK push only accepts whole shillings, so round UP to the next KSh."""
    return Decimal(value).quantize(Decimal("1"), rounding=ROUND_CEILING)


def generate_reference(prefix: str) -> str:
    """Human-friendly unique-ish reference, e.g. MK-20260315-9F2A1C."""
    return f"{prefix}-{timezone.localdate():%Y%m%d}-{secrets.token_hex(3).upper()}"


def generate_numeric_code(length: int = 6) -> str:
    """Cryptographically secure numeric code (used for delivery verification)."""
    return "".join(secrets.choice("0123456789") for _ in range(length))
