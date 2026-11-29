"""Custom serializer fields."""
from rest_framework import serializers

from .utilities import normalize_kenyan_phone


class KenyanPhoneField(serializers.CharField):
    """Accepts 07.., +254.. or 254.. and always stores 2547XXXXXXXX."""

    default_error_messages = {"invalid_phone": "Enter a valid Kenyan phone number, e.g. 0712345678."}

    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        try:
            return normalize_kenyan_phone(value)
        except ValueError:
            self.fail("invalid_phone")
