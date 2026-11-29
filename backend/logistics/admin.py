from django.contrib import admin

from .models import Delivery, TrackingEvent


class EventInline(admin.TabularInline):
    model = TrackingEvent
    extra = 0
    readonly_fields = ["status", "recorded_by", "location_note", "notes", "created_at"]


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "transporter", "status", "created_at"]
    list_filter = ["status"]
    readonly_fields = ["verification_code_hash"]
    inlines = [EventInline]
