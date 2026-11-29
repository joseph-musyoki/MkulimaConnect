from django.contrib.auth import get_user_model
from rest_framework import serializers

from common.constants import ROLE_TRANSPORTER

from .models import Delivery, TrackingEvent

User = get_user_model()


class TrackingEventSerializer(serializers.ModelSerializer):
    recorded_by_name = serializers.CharField(source="recorded_by.full_name", read_only=True, default="")

    class Meta:
        model = TrackingEvent
        fields = ["id", "status", "recorded_by_name", "latitude", "longitude", "location_note", "notes", "created_at"]


class DeliverySerializer(serializers.ModelSerializer):
    order_reference = serializers.CharField(source="order.reference", read_only=True)
    transporter_name = serializers.CharField(source="transporter.full_name", read_only=True, default="")

    class Meta:
        model = Delivery
        fields = [
            "id", "order", "order_reference", "farmer", "buyer", "transporter", "transporter_name",
            "collection_location", "destination", "delivery_instructions", "status",
            "assigned_at", "accepted_at", "picked_up_at", "delivered_at", "created_at",
        ]
        read_only_fields = fields  # verification code hash is never exposed


class CreateDeliverySerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)


class AssignSerializer(serializers.Serializer):
    transporter_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=ROLE_TRANSPORTER, is_active=True), source="transporter")


class UpdateStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Delivery.Status.choices)
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6, required=False, min_value=-90, max_value=90)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6, required=False, min_value=-180, max_value=180)
    location_note = serializers.CharField(required=False, allow_blank=True, max_length=200)
    notes = serializers.CharField(required=False, allow_blank=True)


class ConfirmSerializer(serializers.Serializer):
    verification_code = serializers.CharField(max_length=10)
