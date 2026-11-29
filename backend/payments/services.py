"""Payment workflow: initiation, applying results, and the escrow-style records."""
import logging
from datetime import timedelta

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from notifications import services as notify
from notifications.models import Notification as N
from orders import services as order_services
from orders.models import Order
from common.constants import CURRENCY
from common.exceptions import BusinessRuleError, ConflictError
from common.permissions import is_admin
from common.utilities import whole_shillings_ceiling

from .integrations.daraja import DarajaError, get_daraja_client
from .models import EscrowRecord, Payment, PaymentEvent

logger = logging.getLogger(__name__)
E = PaymentEvent.Type
S = Payment.Status


def log_event(event_type, *, payment=None, payload=None, note="", checkout_request_id=""):
    return PaymentEvent.objects.create(
        payment=payment, event_type=event_type, payload=payload or {}, note=note[:255],
        checkout_request_id=checkout_request_id or (payment.checkout_request_id if payment and payment.checkout_request_id else ""),
    )


# --------------------------------------------------------------------------
def initiate_payment(*, order, user, phone_number=None) -> Payment:
    """Steps: eligibility -> verify amount -> create record -> call Daraja -> record response."""
    from . import reconciliation  # lazy import (reconciliation imports this module)

    if order.buyer_id != user.id:
        raise PermissionDenied("You can only pay for your own orders.")
    if order.status != Order.Status.AWAITING_PAYMENT:
        raise BusinessRuleError(f"This order is '{order.status}' and is not awaiting payment.")

    # An unfinished earlier attempt blocks a new one (DB constraint also enforces this).
    active = Payment.objects.filter(order=order, status__in=Payment.ACTIVE_STATUSES).first()
    if active:
        stale_after = timedelta(minutes=settings.PAYMENT_STALE_AFTER_MINUTES)
        if timezone.now() - active.initiated_at < stale_after:
            raise ConflictError("A payment for this order is already in progress. Check your phone.")
        reconciliation.reconcile_payment(active)  # settle the old attempt first
        if Payment.objects.filter(order=order, status__in=Payment.ACTIVE_STATUSES).exists():
            raise ConflictError("An earlier payment is still being verified. Please try again shortly.")
        if Payment.objects.filter(order=order, status=S.SUCCESSFUL).exists():
            raise ConflictError("This order has already been paid.")

    amount = whole_shillings_ceiling(order.total_amount)
    phone = phone_number or user.phone_number
    try:
        payment = Payment.objects.create(order=order, buyer=user, amount=amount, phone_number=phone)
    except IntegrityError as exc:  # lost a race with a parallel request
        raise ConflictError("A payment for this order is already in progress.") from exc

    log_event(E.INITIATION_REQUEST, payment=payment, payload={"amount": str(amount), "phone": phone})
    try:
        data = get_daraja_client().stk_push(
            phone_number=phone, amount=amount, account_reference=order.reference,
            description="MkulimaConnect",
        )
    except DarajaError as exc:
        payment.status = S.FAILED
        payment.result_description = str(exc)[:255]
        payment.response_metadata = exc.response_data
        payment.save()
        log_event(E.INITIATION_ERROR, payment=payment, payload=exc.response_data, note=str(exc))
        raise BusinessRuleError("The payment request could not be sent to M-Pesa. Please try again.") from exc

    payment.merchant_request_id = data.get("MerchantRequestID", "")
    payment.checkout_request_id = data.get("CheckoutRequestID")
    payment.status = S.PENDING
    payment.response_metadata = data
    payment.save()
    log_event(E.INITIATION_RESPONSE, payment=payment, payload=data)
    return payment


@transaction.atomic
def apply_payment_result(payment, *, status, result_code="", result_description="", receipt="", metadata=None, source="callback"):
    """
    Move a payment to a new status (caller should hold a row lock on `payment`).
    On success: mark the order paid, create the escrow record, create the delivery, notify.
    """
    if payment.status in Payment.FINAL_STATUSES:
        return payment  # idempotent: never re-apply a final result

    payment.result_code = str(result_code)
    payment.result_description = result_description[:255]
    if metadata:
        payment.response_metadata = {**(payment.response_metadata or {}), source: metadata}

    if status == S.SUCCESSFUL:
        payment.mpesa_receipt_number = receipt or ""
        payment.confirmed_at = timezone.now()
        try:
            with transaction.atomic():
                order_services.mark_paid(payment.order)
            payment.order.refresh_from_db()  # in-memory copy is stale after the locked update
        except BusinessRuleError:
            # Money arrived but the order can't be paid (e.g. cancelled meanwhile): admin must review.
            payment.status = S.RECONCILIATION_PENDING
            payment.save()
            log_event(E.STATUS_CHANGE, payment=payment, note="Paid order not payable - needs manual review")
            notify.notify_admins(title="Payment needs review",
                                 message=f"Payment #{payment.pk} succeeded but order {payment.order.reference} cannot be marked paid.",
                                 related_object_type="payment", related_object_id=payment.pk)
            return payment
        payment.status = S.SUCCESSFUL
        payment.save()
        EscrowRecord.objects.get_or_create(order=payment.order, defaults={"payment": payment, "amount": payment.amount})
        log_event(E.STATUS_CHANGE, payment=payment, note=f"Payment successful ({source})")
        from logistics import services as logistics  # lazy: logistics imports payments

        logistics.create_delivery_for_order(payment.order)
        notify.create_notification(
            recipient=payment.buyer, notification_type=N.Type.PAYMENT_CONFIRMED, title="Payment confirmed",
            message=f"We received {CURRENCY} {payment.amount} for order {payment.order.reference}. Receipt: {payment.mpesa_receipt_number or 'pending'}.",
            related_object_type="payment", related_object_id=payment.pk, send_sms=True,
        )
        notify.create_notification(
            recipient=payment.order.farmer, notification_type=N.Type.PAYMENT_CONFIRMED, title="Order paid",
            message=f"Order {payment.order.reference} is paid. Please prepare the produce.",
            related_object_type="order", related_object_id=payment.order_id, send_sms=True,
        )
    else:
        payment.status = status
        payment.save()
        log_event(E.STATUS_CHANGE, payment=payment, note=f"Payment {status} ({source}): {result_description}")
        if status in (S.FAILED, S.CANCELLED):
            notify.create_notification(
                recipient=payment.buyer, notification_type=N.Type.PAYMENT_FAILED, title="Payment not completed",
                message=f"Payment for order {payment.order.reference} was not completed. You can try again.",
                related_object_type="payment", related_object_id=payment.pk,
            )
    return payment


# --------------------------------------------------------------------------
# Escrow-style workflow (records only - no real funds are held)
# --------------------------------------------------------------------------
def mark_delivery_confirmed(order) -> None:
    """Called by logistics when delivery is confirmed: the order becomes release-eligible."""
    escrow = EscrowRecord.objects.filter(order=order).first()
    if escrow and escrow.status == EscrowRecord.Status.PAYMENT_VERIFIED:
        escrow.status = EscrowRecord.Status.DELIVERY_CONFIRMED
        escrow.delivery_confirmed_at = timezone.now()
        escrow.save()
        log_event(E.ESCROW, payment=escrow.payment, note="Delivery confirmed - release eligible")
        notify.notify_admins(title="Payout ready to record",
                             message=f"Order {order.reference} was delivered. Record the farmer payout.",
                             related_object_type="order", related_object_id=order.pk)


@transaction.atomic
def record_release(*, order, admin, release_reference, notes="") -> EscrowRecord:
    if not is_admin(admin):
        raise PermissionDenied("Administrator access is required.")
    escrow = EscrowRecord.objects.select_for_update().filter(order=order).first()
    if not escrow:
        raise BusinessRuleError("No verified payment exists for this order.")
    if escrow.status != EscrowRecord.Status.DELIVERY_CONFIRMED:
        raise BusinessRuleError("Release can only be recorded after delivery is confirmed.")
    escrow.status = EscrowRecord.Status.RELEASE_RECORDED
    escrow.release_recorded_at = timezone.now()
    escrow.released_by = admin
    escrow.release_reference = release_reference
    escrow.notes = notes
    escrow.save()
    order_services.complete_order(order, actor=admin)
    log_event(E.ESCROW, payment=escrow.payment, note=f"Release recorded by {admin.email}")
    notify.create_notification(
        recipient=order.farmer, notification_type=N.Type.GENERAL, title="Payout recorded",
        message=f"Payout for order {order.reference} has been recorded (ref {release_reference}).",
        related_object_type="order", related_object_id=order.pk, send_sms=True,
    )
    return escrow
