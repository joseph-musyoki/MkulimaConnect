"""Read-only aggregation across the other apps (no business rules live here)."""
from django.contrib.auth import get_user_model
from django.db.models import Count, F, Sum

from logistics.models import Delivery
from marketplace.models import ProduceListing
from orders.models import Order, OrderItem
from payments.models import Payment

from .filters import apply_range

User = get_user_model()


def _status_counts(qs, choices):
    counts = {row["status"]: row["n"] for row in qs.values("status").annotate(n=Count("id"))}
    return {value: counts.get(value, 0) for value, _ in choices}


def marketplace_statistics():
    roles = {r["role"]: r["n"] for r in User.objects.values("role").annotate(n=Count("id"))}
    return {
        "registered_farmers": roles.get("farmer", 0),
        "buyers": roles.get("buyer", 0),
        "transporters": roles.get("transporter", 0),
        "active_listings": ProduceListing.objects.visible().count(),
        "listings_by_status": _status_counts(ProduceListing.objects.all(), ProduceListing.Status.choices),
    }


def order_summary(date_from=None, date_to=None):
    qs = apply_range(Order.objects.all(), "created_at", date_from, date_to)
    by_status = _status_counts(qs, Order.Status.choices)
    return {
        "total_orders": qs.count(),
        "by_status": by_status,
        "pending_orders": by_status["pending"],
        "accepted_orders": by_status["accepted"] + by_status["awaiting_payment"],
        "completed_orders": by_status["completed"],
        "cancelled_orders": by_status["cancelled"],
        "completed_value": qs.filter(status="completed").aggregate(v=Sum("total_amount"))["v"] or 0,
    }


def payment_summary(date_from=None, date_to=None):
    qs = apply_range(Payment.objects.all(), "initiated_at", date_from, date_to)
    by_status = _status_counts(qs, Payment.Status.choices)
    return {
        "payment_records": qs.count(),
        "by_status": by_status,
        "successful_payments": by_status["successful"],
        "failed_payments": by_status["failed"],
        "pending_payments": by_status["pending"] + by_status["initiated"],
        "total_collected": qs.filter(status="successful").aggregate(v=Sum("amount"))["v"] or 0,
    }


def logistics_summary(date_from=None, date_to=None):
    qs = apply_range(Delivery.objects.all(), "created_at", date_from, date_to)
    by_status = _status_counts(qs, Delivery.Status.choices)
    active = ["assigned", "accepted", "pickup_confirmed", "in_transit"]
    return {
        "by_status": by_status,
        "active_deliveries": sum(by_status[s] for s in active),
        "completed_deliveries": by_status["delivered"],
        "failed_deliveries": by_status["failed_delivery"],
    }


def produce_summary():
    return {
        "listings_by_category": list(ProduceListing.objects.values(category_name=F("category__name")).annotate(n=Count("id")).order_by("-n")),
        "availability_by_category": list(
            ProduceListing.objects.visible().values(category_name=F("category__name"))
            .annotate(total_free=Sum(F("quantity_available") - F("quantity_reserved"))).order_by("-total_free")),
        "orders_by_category": list(
            OrderItem.objects.values(category_name=F("listing__category__name"))
            .annotate(orders=Count("order", distinct=True), quantity=Sum("quantity")).order_by("-orders")),
    }


def dashboard(date_from=None, date_to=None):
    return {
        "marketplace": marketplace_statistics(),
        "orders": order_summary(date_from, date_to),
        "payments": payment_summary(date_from, date_to),
        "logistics": logistics_summary(date_from, date_to),
        "produce": produce_summary(),
    }
def marketplace_report():
    return {
        **marketplace_statistics(),
        **produce_summary(),
    }