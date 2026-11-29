from rest_framework import serializers

from common.validators import validate_positive_decimal

from .models import Order, OrderItem, OrderStatusHistory


class OrderItemInputSerializer(serializers.Serializer):
    listing_id = serializers.IntegerField(min_value=1)
    quantity = serializers.DecimalField(max_digits=12, decimal_places=2, validators=[validate_positive_decimal])


class CreateOrderSerializer(serializers.Serializer):
    items = OrderItemInputSerializer(many=True, allow_empty=False)
    delivery_address = serializers.CharField(max_length=255)
    delivery_county = serializers.CharField(max_length=60, required=False, allow_blank=True)
    delivery_instructions = serializers.CharField(required=False, allow_blank=True)
    buyer_notes = serializers.CharField(required=False, allow_blank=True)


class ReasonSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "listing", "produce_name", "unit", "quantity", "unit_price", "line_total"]


class StatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusHistory
        fields = ["from_status", "to_status", "note", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    history = StatusHistorySerializer(many=True, read_only=True)
    buyer_name = serializers.CharField(source="buyer.full_name", read_only=True)
    farmer_name = serializers.CharField(source="farmer.full_name", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id", "reference", "status", "buyer", "buyer_name", "farmer", "farmer_name", "items",
            "subtotal", "delivery_charge", "total_amount", "delivery_address", "delivery_county",
            "delivery_instructions", "buyer_notes", "rejection_reason", "cancellation_reason",
            "created_at", "accepted_at", "completed_at", "history",
        ]
        read_only_fields = fields  # orders are only changed through workflow endpoints
