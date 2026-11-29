from decimal import Decimal

from django.core.exceptions import ValidationError


def validate_order_quantity(value):
    if Decimal(value) <= 0:
        raise ValidationError("Quantity must be greater than zero.")
