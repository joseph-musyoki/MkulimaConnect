"""Delivery workflow, assignment and confirmation."""
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from notifications import services as notify
from notifications.models import Notification as N
from orders import services as order_services
from orders.models import Order
from payments import services as payment_services
from common.constants import ROLE_TRANSPORTER
from common.exceptions import BusinessRuleError
from common.permissions import is_admin
from common.utilities import generate_numeric_code

from . import tracking
from .models import Delivery

S = Delivery.Status
MAX_CODE_ATTEMPTS = 5

# Allowed delivery status transitions (state machine for logistics)
ALLOWED_TRANSITIONS = {
    S.UNASSIGNED: {S.ASSIGNED},
    S.ASSIGNED: {S.ACCEPTED, S.ASSIGNED},  # ASSIGNED -> ASSIGNED = re-assignment
    S.ACCEPTED: {S.PICKUP_CONFIRMED},
    S.PICKUP_CONFIRMED: {S.IN_TRANSIT},
    S.IN_TRANSIT: {S.DELIVERED, S.FAILED_DELIVERY},
    S.FAILED_DELIVERY: {S.IN_TRANSIT, S.RETURNED},
    S.DELIVERED: set(),
    S.RETURNED: set(),
}
# Statuses a transporter may set through the generic update-status endpoint.
TRANSPORTER_SETTABLE = {S.PICKUP_CONFIRMED, S.IN_TRANSIT, S.FAILED_DELIVERY, S.RETURNED}


def deliveries_for_user(user):
    qs = Delivery.objects.select_related("order", "farmer", "buyer", "transporter")
    if is_admin(user):
        return qs
    if user.role == ROLE_TRANSPORTER:
        return qs.filter(transporter=user)  # transporters only see authorised deliveries
    return qs.filter(Q(buyer=user) | Q(farmer=user))


def _assert_transition(delivery, new):
    if new not in ALLOWED_TRANSITIONS.get(delivery.status, set()):
        raise BusinessRuleError(f"A delivery that is '{delivery.status}' cannot change to '{new}'.")


def _lock(delivery):
    return Delivery.objects.select_for_update().select_related("order", "buyer", "farmer").get(pk=delivery.pk)


# --------------------------------------------------------------------------
@transaction.atomic
def create_delivery_for_order(order, *, actor=None) -> Delivery:
    """Create the delivery once an order is paid. Safe to call twice."""
    existing = Delivery.objects.filter(order=order).first()
    if existing:
        return existing
    if order.status not in (Order.Status.PAID, Order.Status.PROCESSING, Order.Status.READY_FOR_PICKUP):
        raise BusinessRuleError("A delivery can only be created for a paid order.")
    first_listing = order.items.select_related("listing").first().listing
    code = generate_numeric_code(6)
    delivery = Delivery.objects.create(
        order=order, farmer=order.farmer, buyer=order.buyer,
        collection_location=f"{first_listing.collection_location}, {first_listing.county}",
        destination=order.delivery_address, delivery_instructions=order.delivery_instructions,
        verification_code_hash=make_password(code),
    )
    tracking.record_event(delivery, S.UNASSIGNED, actor, notes="Delivery created")
    # The buyer gets the plain code (in-app / SMS); it is never stored in plain text.
    notify.create_notification(
        recipient=order.buyer, notification_type=N.Type.DELIVERY_ASSIGNED, title="Delivery code",
        message=f"Order {order.reference}: give code {code} to the transporter ONLY when you receive your produce.",
        related_object_type="delivery", related_object_id=delivery.pk, send_sms=True,
    )
    notify.notify_admins(title="Delivery needs a transporter",
                         message=f"Assign a transporter to order {order.reference}.",
                         related_object_type="delivery", related_object_id=delivery.pk)
    return delivery


@transaction.atomic
def assign_transporter(delivery, transporter, admin) -> Delivery:
    if not is_admin(admin):
        raise PermissionDenied("Only administrators can assign transporters.")
    if transporter.role != ROLE_TRANSPORTER or not transporter.is_active:
        raise BusinessRuleError("The selected user is not an active transporter.")
    delivery = _lock(delivery)
    _assert_transition(delivery, S.ASSIGNED)
    delivery.transporter = transporter
    delivery.status = S.ASSIGNED
    delivery.assigned_at = timezone.now()
    delivery.save()
    tracking.record_event(delivery, S.ASSIGNED, admin, notes=f"Assigned to {transporter.full_name}")
    notify.create_notification(
        recipient=transporter, notification_type=N.Type.DELIVERY_ASSIGNED, title="New delivery assigned",
        message=f"Pick up at {delivery.collection_location} and deliver to {delivery.destination}.",
        related_object_type="delivery", related_object_id=delivery.pk, send_sms=True,
    )
    return delivery


def _assert_assigned_transporter(delivery, user):
    if delivery.transporter_id != user.id:
        raise PermissionDenied("This delivery is not assigned to you.")


@transaction.atomic
def accept_assignment(delivery, transporter) -> Delivery:
    delivery = _lock(delivery)
    _assert_assigned_transporter(delivery, transporter)
    _assert_transition(delivery, S.ACCEPTED)
    delivery.status = S.ACCEPTED
    delivery.accepted_at = timezone.now()
    delivery.save()
    tracking.record_event(delivery, S.ACCEPTED, transporter)
    return delivery


@transaction.atomic
def update_status(delivery, user, new_status, *, latitude=None, longitude=None, location_note="", notes="") -> Delivery:
    delivery = _lock(delivery)
    if not is_admin(user):
        _assert_assigned_transporter(delivery, user)
        if new_status not in TRANSPORTER_SETTABLE:
            raise BusinessRuleError("This status cannot be set here. Use the accept/confirm endpoints.")
    if new_status == S.DELIVERED:
        raise BusinessRuleError("Delivery must be completed through the confirmation endpoint.")
    _assert_transition(delivery, new_status)

    if new_status == S.PICKUP_CONFIRMED:
        if delivery.order.status != Order.Status.READY_FOR_PICKUP:
            raise BusinessRuleError("The farmer has not marked this order as ready for pickup yet.")
        order_services.mark_dispatched(delivery.order, actor=user)
        delivery.picked_up_at = timezone.now()
    if new_status == S.FAILED_DELIVERY:
        delivery.failure_reason = notes

    delivery.status = new_status
    delivery.save()
    tracking.record_event(delivery, new_status, user, latitude=latitude, longitude=longitude,
                          location_note=location_note, notes=notes)

    ntype = N.Type.PICKUP_CONFIRMED if new_status == S.PICKUP_CONFIRMED else N.Type.DELIVERY_PROGRESS
    for recipient in (delivery.buyer, delivery.farmer):
        notify.create_notification(
            recipient=recipient, notification_type=ntype, title="Delivery update",
            message=f"Order {delivery.order.reference}: {delivery.get_status_display()}.",
            related_object_type="delivery", related_object_id=delivery.pk,
        )
    if new_status == S.FAILED_DELIVERY:
        notify.notify_admins(title="Delivery failed", message=f"Delivery for {delivery.order.reference} failed: {notes}",
                             related_object_type="delivery", related_object_id=delivery.pk)
    return delivery


def confirm_delivery(delivery, user, code):
    """
    Delivery is confirmed with the code the buyer received. The buyer or the
    assigned transporter may submit it. After 5 wrong attempts the delivery is
    locked and an admin must intervene.
    """
    error = None
    with transaction.atomic():
        d = _lock(delivery)
        if user.id not in (d.buyer_id, d.transporter_id):
            raise PermissionDenied("Only the buyer or the assigned transporter can confirm delivery.")
        if d.status != S.IN_TRANSIT:
            raise BusinessRuleError("Only deliveries that are in transit can be confirmed.")
        if d.confirmation_attempts >= MAX_CODE_ATTEMPTS:
            raise BusinessRuleError("Too many incorrect codes. Please contact support.")
        if not check_password(str(code), d.verification_code_hash):
            d.confirmation_attempts += 1
            d.save(update_fields=["confirmation_attempts", "updated_at"])
            error = "Incorrect delivery code."  # raised AFTER commit so the attempt counter is kept
        else:
            d.status = S.DELIVERED
            d.delivered_at = timezone.now()
            d.save()
            tracking.record_event(d, S.DELIVERED, user, notes="Delivery confirmed with verification code")
            order_services.mark_delivered(d.order, actor=user)
            payment_services.mark_delivery_confirmed(d.order)
            for recipient in (d.buyer, d.farmer):
                notify.create_notification(
                    recipient=recipient, notification_type=N.Type.DELIVERY_COMPLETED, title="Delivery completed",
                    message=f"Order {d.order.reference} has been delivered.",
                    related_object_type="delivery", related_object_id=d.pk, send_sms=True,
                )
            return d
    raise BusinessRuleError(error)
