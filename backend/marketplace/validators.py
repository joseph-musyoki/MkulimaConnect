from datetime import date

from django.core.exceptions import ValidationError

from common.validators import validate_non_negative_decimal, validate_positive_decimal  # noqa: F401


def validate_not_in_past(value: date):
    from django.utils import timezone

    if value < timezone.localdate():
        raise ValidationError("Date cannot be in the past.")
