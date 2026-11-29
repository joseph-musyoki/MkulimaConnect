from rest_framework import serializers

from common.fields import KenyanPhoneField

from .models import EscrowRecord, Payment, PaymentEvent


class InitiatePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)
    # Optional: pay from a different M-Pesa number than the account phone.
    phone_number = KenyanPhoneField(required=False)


class PaymentSerializer(serializers.ModelSerializer):
    order_reference = serializers.CharField(source="order.reference", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id", "order", "order_reference", "buyer", "amount", "method", "phone_number", "status",
            "mpesa_receipt_number", "checkout_request_id", "result_description", "initiated_at", "confirmed_at",
        ]
        read_only_fields = fields


class PaymentEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentEvent
        fields = ["id", "event_type", "note", "created_at"]


class AdminPaymentSerializer(PaymentSerializer):
    events = PaymentEventSerializer(many=True, read_only=True)

    class Meta(PaymentSerializer.Meta):
        fields = PaymentSerializer.Meta.fields + ["merchant_request_id", "result_code", "response_metadata", "events"]
        read_only_fields = fields


class EscrowRecordSerializer(serializers.ModelSerializer):
    disclaimer = serializers.SerializerMethodField()

    class Meta:
        model = EscrowRecord
        fields = ["id", "order", "payment", "amount", "status", "payment_verified_at", "delivery_confirmed_at",
                  "release_recorded_at", "release_reference", "notes", "disclaimer"]
        read_only_fields = fields

    def get_disclaimer(self, obj):
        from .models import ESCROW_DISCLAIMER

        return ESCROW_DISCLAIMER


class ReleaseSerializer(serializers.Serializer):
    release_reference = serializers.CharField(max_length=60)
    notes = serializers.CharField(required=False, allow_blank=True)
