from decimal import Decimal

from django.core.exceptions import ValidationError


def validate_payment_amount(value):
    if Decimal(value) < 1:
        raise ValidationError("M-Pesa payments must be at least KSh 1.")
