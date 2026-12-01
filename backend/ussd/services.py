"""
USSD -> core services bridge. It deliberately REUSES the marketplace/orders
services so no business rules are duplicated here.
"""
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model

from accounts import services as account_services
from logistics.models import Delivery
from marketplace import services as marketplace
from orders import services as order_services
from orders.models import Order
from payments.models import Payment
from common.constants import ROLE_FARMER

User = get_user_model()

# Menu choice -> (produce name, category)
QUICK_PRODUCE = {"1": ("Tomatoes", "Vegetables"), "2": ("Potatoes", "Vegetables"), "3": ("Onions", "Vegetables")}


def find_farmer(phone_number):
    return User.objects.filter(phone_number=phone_number, role=ROLE_FARMER, is_active=True).first()


def register_farmer(phone_number, full_name, county, location):
    return account_services.register_user(
        email=account_services.ussd_placeholder_email(phone_number), phone_number=phone_number,
        full_name=full_name, password=None, role=ROLE_FARMER,
        profile_data={"county": county, "location": location, "farm_location": location},
    )


def create_listing(farmer, produce_name, category_name, quantity: Decimal, price: Decimal):
    """Calls the SAME service the web API uses."""
    return marketplace.create_listing(
        farmer=farmer, name=produce_name, category=marketplace.get_or_create_category(category_name),
        quantity_available=quantity, unit="kg", price_per_unit=price, available_from=date.today(),
    )


def recent_orders(farmer, limit=4):
    return list(Order.objects.filter(farmer=farmer).order_by("-created_at")[:limit])


def pending_orders(farmer, limit=5):
    return list(Order.objects.filter(farmer=farmer, status=Order.Status.PENDING).order_by("-created_at")[:limit])


def orders_to_prepare(farmer, limit=5):
    return list(Order.objects.filter(farmer=farmer, status=Order.Status.PAID).order_by("-created_at")[:limit])


def orders_to_mark_ready(farmer, limit=5):
    return list(Order.objects.filter(farmer=farmer, status=Order.Status.PROCESSING).order_by("-created_at")[:limit])


def accept_order(farmer, order_id):
    order = Order.objects.get(pk=order_id, farmer=farmer)
    return order_services.accept_order(order, farmer)


def prepare_order(farmer, order_id):
    order = Order.objects.get(pk=order_id, farmer=farmer)
    return order_services.start_processing(order, farmer)


def mark_ready_for_pickup(farmer, order_id):
    order = Order.objects.get(pk=order_id, farmer=farmer)
    return order_services.mark_ready_for_pickup(order, farmer)


def recent_deliveries(farmer, limit=4):
    return list(Delivery.objects.filter(farmer=farmer).select_related("order").order_by("-created_at")[:limit])


def payment_lines(farmer, limit=4):
    out = []
    for order in recent_orders(farmer, limit):
        p = order.payments.order_by("-initiated_at").first()
        out.append((order.reference, p.get_status_display() if p else "Not paid yet"))
    return out
