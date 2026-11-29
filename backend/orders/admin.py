from django.contrib import admin

from .models import Order, OrderItem, OrderStatusHistory


class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ["listing", "produce_name", "unit", "quantity", "unit_price", "line_total"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["reference", "buyer", "farmer", "status", "total_amount", "created_at"]
    list_filter = ["status"]
    search_fields = ["reference", "buyer__email", "farmer__email"]
    # Status is changed by the workflow, never by hand, to keep the state machine intact.
    readonly_fields = ["reference", "status", "subtotal", "delivery_charge", "total_amount"]
    inlines = [ItemInline]


admin.site.register(OrderStatusHistory)
