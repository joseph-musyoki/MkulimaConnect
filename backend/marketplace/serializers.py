
from rest_framework import serializers

from .models import Category, ProduceListing


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description"]


class ListingSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(is_active=True)
    )
    category_name = serializers.CharField(
        source="category.name",
        read_only=True
    )
    farmer_name = serializers.CharField(
        source="farmer.full_name",
        read_only=True
    )
    quantity_free = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = ProduceListing
        fields = [
            "id",
            "farmer",
            "farmer_name",
            "name",
            "category",
            "category_name",
            "description",
            "image",
            "quantity_available",
            "quantity_reserved",
            "quantity_free",
            "unit",
            "price_per_unit",
            "available_from",
            "expires_on",
            "county",
            "collection_location",
            "status",
            "created_at",
            "updated_at",
        ]

        # Stock reservation and status are controlled by the backend.
        read_only_fields = [
            "id",
            "farmer",
            "quantity_reserved",
            "status",
            "created_at",
            "updated_at",
        ]

        extra_kwargs = {
            "county": {"required": False},
            "collection_location": {"required": False},
        }

    def validate_price_per_unit(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Price must be greater than zero."
            )
        return value

    def validate_quantity_available(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Quantity cannot be negative."
            )

        if self.instance and value < self.instance.quantity_reserved:
            raise serializers.ValidationError(
                "Available quantity cannot be less than reserved quantity."
            )

        return value

    def validate(self, attrs):
        if self.instance is None and attrs.get("quantity_available", 0) <= 0:
            raise serializers.ValidationError({
                "quantity_available": "Quantity must be greater than zero."
            })

        start = attrs.get("available_from") or (
            self.instance.available_from if self.instance else None
        )

        end = attrs.get(
            "expires_on",
            self.instance.expires_on if self.instance else None
        )

        if start and end and end < start:
            raise serializers.ValidationError({
                "expires_on": (
                    "Expiry date cannot be before the availability date."
                )
            })

        return attrs
