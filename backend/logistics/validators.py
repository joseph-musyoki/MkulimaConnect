from django.core.exceptions import ValidationError


def validate_latitude(v):
    if v is not None and not -90 <= v <= 90:
        raise ValidationError("Latitude must be between -90 and 90.")


def validate_longitude(v):
    if v is not None and not -180 <= v <= 180:
        raise ValidationError("Longitude must be between -180 and 180.")
