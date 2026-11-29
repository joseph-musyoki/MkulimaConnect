from django.contrib import admin

from .models import EscrowRecord, Payment, PaymentEvent


class EventInline(admin.TabularInline):
    model = PaymentEvent
    extra = 0
    readonly_fields = ["event_type", "note", "payload", "created_at"]
    can_delete = False


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "buyer", "amount", "status", "mpesa_receipt_number", "initiated_at"]
    list_filter = ["status", "method"]
    search_fields = ["mpesa_receipt_number", "checkout_request_id", "order__reference"]
    readonly_fields = ["status", "amount", "mpesa_receipt_number", "checkout_request_id", "response_metadata"]
    inlines = [EventInline]


admin.site.register(EscrowRecord)
admin.site.register(PaymentEvent)
