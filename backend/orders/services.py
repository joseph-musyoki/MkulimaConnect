"""
Order workflow. Every status change goes through _transition() so the state
machine and the audit history are always applied.
"""
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from marketplace import services as marketplace
from notifications import services as notify
from notifications.models import Notification as N
from common.constants import ROLE_ADMIN, ROLE_BUYER, CURRENCY
from common.exceptions import BusinessRuleError
from common.permissions import is_admin
from common.utilities import money

from . import state_machine
from .models import Order, OrderItem, OrderStatusHistory

S = Order.Status


def calculate_delivery_charge(order_subtotal: Decimal) -> Decimal:
    """Flat charge from settings. Replace with distance/weight based pricing later."""
    return money(settings.DELIVERY_FLAT_CHARGE)


def orders_for_user(user):
    """Queryset of orders the user is allowed to see (object-level security)."""
    qs = Order.objects.select_related("buyer", "farmer").prefetch_related("items", "history")
    if is_admin(user):
        return qs
    return qs.filter(Q(buyer=user) | Q(farmer=user))


def _lock(order) -> Order:
    return Order.objects.select_for_update().get(pk=order.pk)


def _transition(order, new_status, *, actor=None, note="", **fields) -> Order:
    state_machine.assert_transition(order.status, new_status)
    old = order.status
    order.status = new_status
    for k, v in fields.items():
        setattr(order, k, v)
    order.save()
    OrderStatusHistory.objects.create(order=order, from_status=old, to_status=new_status, changed_by=actor, note=note)
    return order


# --------------------------------------------------------------------------
@transaction.atomic
def create_order(*, buyer, items, delivery_address, delivery_county="", delivery_instructions="", buyer_notes=""):
    """
    items: list of {"listing_id": int, "quantity": Decimal}
    Validates everything, reserves stock under row locks, calculates totals.
    """
    if buyer.role != ROLE_BUYER:
        raise PermissionDenied("Only buyers can place orders.")
    if not items:
        raise BusinessRuleError("An order must contain at least one item.")

    # Merge duplicate lines for the same listing
    wanted = {}
    for item in items:
        wanted[item["listing_id"]] = wanted.get(item["listing_id"], Decimal("0")) + Decimal(item["quantity"])

    listings = marketplace.lock_listings(wanted.keys())  # row locks => no overselling
    farmer_ids = {l.farmer_id for l in listings.values()}
    if len(farmer_ids) > 1:
        raise BusinessRuleError("An order can only contain produce from a single farmer.")

    lines, subtotal = [], Decimal("0")
    for listing_id, qty in wanted.items():
        listing = listings[listing_id]
        marketplace.reserve_stock(listing, qty)  # validates availability + reserves
        line_total = money(qty * listing.price_per_unit)
        subtotal += line_total
        lines.append((listing, qty, line_total))

    subtotal = money(subtotal)
    delivery = calculate_delivery_charge(subtotal)
    order = Order.objects.create(
        buyer=buyer, farmer_id=farmer_ids.pop(), subtotal=subtotal, delivery_charge=delivery,
        total_amount=money(subtotal + delivery), delivery_address=delivery_address,
        delivery_county=delivery_county, delivery_instructions=delivery_instructions, buyer_notes=buyer_notes,
    )
    OrderItem.objects.bulk_create([
        OrderItem(order=order, listing=l, produce_name=l.name, unit=l.unit, quantity=q, unit_price=l.price_per_unit, line_total=t)
        for l, q, t in lines
    ])
    OrderStatusHistory.objects.create(order=order, to_status=S.PENDING, changed_by=buyer, note="Order placed")
    notify.create_notification(
        recipient=order.farmer, notification_type=N.Type.ORDER_CREATED, title="New order received",
        message=f"New order {order.reference} worth {CURRENCY} {order.total_amount}. Please accept or reject it.",
        related_object_type="order", related_object_id=order.pk, send_sms=True,
    )
    return order


def _assert_farmer_of(order, farmer):
    if order.farmer_id != farmer.id:
        raise PermissionDenied("This order does not belong to you.")


@transaction.atomic
def accept_order(order, farmer) -> Order:
    order = _lock(order)
    _assert_farmer_of(order, farmer)
    _transition(order, S.ACCEPTED, actor=farmer, accepted_at=timezone.now())
    # Acceptance immediately opens the payment step.
    _transition(order, S.AWAITING_PAYMENT, actor=farmer, note="Awaiting buyer payment")
    notify.create_notification(
        recipient=order.buyer, notification_type=N.Type.ORDER_ACCEPTED, title="Order accepted",
        message=f"Order {order.reference} was accepted. Please pay {CURRENCY} {order.total_amount} to proceed.",
        related_object_type="order", related_object_id=order.pk, send_sms=True,
    )
    return order


def _release_all(order):
    for item in order.items.all():
        marketplace.release_stock(item.listing_id, item.quantity)


@transaction.atomic
def reject_order(order, farmer, reason="") -> Order:
    order = _lock(order)
    _assert_farmer_of(order, farmer)
    _transition(order, S.REJECTED, actor=farmer, note=reason, rejection_reason=reason)
    _release_all(order)
    notify.create_notification(
        recipient=order.buyer, notification_type=N.Type.ORDER_REJECTED, title="Order rejected",
        message=f"Order {order.reference} was rejected by the farmer. {reason}".strip(),
        related_object_type="order", related_object_id=order.pk, send_sms=True,
    )
    return order


@transaction.atomic
def cancel_order(order, user, reason="") -> Order:
    order = _lock(order)
    if user.id not in (order.buyer_id, order.farmer_id) and not is_admin(user):
        raise PermissionDenied("You cannot cancel this order.")
    role = ROLE_ADMIN if is_admin(user) else user.role
    if not state_machine.can_cancel(order.status, role):
        raise BusinessRuleError(f"An order that is '{order.status}' can no longer be cancelled by you. Contact support.")
    was_paid = order.status in (S.PAID, S.PROCESSING, S.READY_FOR_PICKUP)
    note = reason + (" [REFUND REVIEW REQUIRED]" if was_paid else "")
    _transition(order, S.CANCELLED, actor=user, note=note, cancellation_reason=reason, cancelled_by=user)
    _release_all(order)
    other = order.farmer if user.id == order.buyer_id else order.buyer
    notify.create_notification(
        recipient=other, notification_type=N.Type.ORDER_CANCELLED, title="Order cancelled",
        message=f"Order {order.reference} was cancelled. {reason}".strip(),
        related_object_type="order", related_object_id=order.pk,
    )
    if was_paid:
        notify.notify_admins(title="Refund review needed",
                             message=f"Paid order {order.reference} was cancelled; review the payment for refund.",
                             related_object_type="order", related_object_id=order.pk)
    return order


# ---- Transitions driven by other apps / the farmer ------------------------
@transaction.atomic
def mark_paid(order, actor=None) -> Order:
    """Called by the payments app once a payment is verified."""
    return _transition(_lock(order), S.PAID, actor=actor, note="Payment verified")


@transaction.atomic
def start_processing(order, farmer) -> Order:
    order = _lock(order)
    _assert_farmer_of(order, farmer)
    return _transition(order, S.PROCESSING, actor=farmer, note="Farmer is preparing the produce")


@transaction.atomic
def mark_ready_for_pickup(order, farmer) -> Order:
    order = _lock(order)
    _assert_farmer_of(order, farmer)
    return _transition(order, S.READY_FOR_PICKUP, actor=farmer, note="Produce is prepared and ready for pickup")


@transaction.atomic
def mark_dispatched(order, actor=None) -> Order:
    return _transition(_lock(order), S.DISPATCHED, actor=actor, note="Produce collected by transporter")


@transaction.atomic
def mark_delivered(order, actor=None) -> Order:
    return _transition(_lock(order), S.DELIVERED, actor=actor, note="Delivery confirmed")


@transaction.atomic
def complete_order(order, actor=None) -> Order:
    """Final step: stock is permanently deducted and the order is locked from edits."""
    order = _lock(order)
    _transition(order, S.COMPLETED, actor=actor, completed_at=timezone.now())
    for item in order.items.all():
        marketplace.consume_stock(item.listing_id, item.quantity)
    return order
