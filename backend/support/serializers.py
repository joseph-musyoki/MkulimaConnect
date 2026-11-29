from rest_framework import serializers

from .models import SupportTicket, TicketMessage


class TicketMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.full_name", read_only=True)

    class Meta:
        model = TicketMessage
        fields = ["id", "sender", "sender_name", "message", "created_at"]
        read_only_fields = ["id", "sender", "sender_name", "created_at"]


class TicketSerializer(serializers.ModelSerializer):
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta:
        model = SupportTicket
        fields = ["id", "order", "category", "subject", "description", "status", "resolution_notes",
                  "created_at", "updated_at", "messages"]
        read_only_fields = ["id", "status", "resolution_notes", "created_at", "updated_at", "messages"]


class TicketStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=SupportTicket.Status.choices)
    resolution_notes = serializers.CharField(required=False, allow_blank=True)
