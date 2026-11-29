"""Small factories used by the test-suites of every app."""
import itertools
from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from common.constants import ROLE_BUYER, ROLE_FARMER

_counter = itertools.count(1)
DEFAULT_PASSWORD = "Str0ng-Passw0rd!"


def make_user(role=ROLE_BUYER, **kwargs):
    """Create a user of the given role with unique email/phone numbers."""
    from accounts import services as account_services

    n = next(_counter)
    return account_services.register_user(
        email=kwargs.pop("email", f"user{n}@example.com"),
        phone_number=kwargs.pop("phone_number", f"07{10000000 + n}"),
        full_name=kwargs.pop("full_name", f"Test {role.title()} {n}"),
        password=kwargs.pop("password", DEFAULT_PASSWORD),
        role=role,
        profile_data=kwargs.pop("profile_data", {"county": "Machakos", "location": "Machakos Town"}),
    )


def make_admin():
    n = next(_counter)
    return get_user_model().objects.create_superuser(
        email=f"admin{n}@example.com", phone_number=f"07{20000000 + n}",
        password=DEFAULT_PASSWORD, full_name="Admin User",
    )


def make_category(name="Vegetables"):
    from marketplace.models import Category

    return Category.objects.get_or_create(name=name)[0]


def make_listing(farmer=None, **kwargs):
    from marketplace import services

    farmer = farmer or make_user(ROLE_FARMER)
    data = {
        "name": "Tomatoes",
        "category": make_category(),
        "quantity_available": Decimal("500"),
        "unit": "kg",
        "price_per_unit": Decimal("45"),
        "county": "Machakos",
        "collection_location": "Machakos Town",
    }
    data.update(kwargs)
    for key in ("quantity_available", "price_per_unit"):
        data[key] = Decimal(str(data[key]))
    return services.create_listing(farmer=farmer, **data)


def api_client(user=None):
    client = APIClient()
    if user:
        client.force_authenticate(user=user)
    return client


def make_order(buyer=None, listing=None, quantity="200", accept=False):
    """Create an order through the service layer (optionally accepted -> awaiting payment)."""
    from decimal import Decimal

    from orders import services

    buyer = buyer or make_user(ROLE_BUYER)
    listing = listing or make_listing()
    order = services.create_order(buyer=buyer, items=[{"listing_id": listing.pk, "quantity": Decimal(quantity)}],
                                  delivery_address="Westlands, Nairobi")
    if accept:
        order = services.accept_order(order, order.farmer)
    return order


def make_paid_order(**kw):
    """Order that has been accepted AND paid (delivery + escrow record created)."""
    from payments.models import Payment
    from payments import services as pay

    order = make_order(accept=True, **kw)
    payment = Payment.objects.create(order=order, buyer=order.buyer, amount=order.total_amount,
                                     phone_number=order.buyer.phone_number, status="pending", checkout_request_id="ws_CO_TEST")
    pay.apply_payment_result(payment, status="successful", receipt="QWE123ABC", result_code=0)
    order.refresh_from_db()
    return order
