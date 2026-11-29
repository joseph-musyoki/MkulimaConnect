"""Reconciliation of pending / uncertain payments via the Daraja STK status query."""
import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from . import services
from .integrations.daraja import DarajaError, get_daraja_client
from .models import Payment, PaymentEvent

logger = logging.getLogger(__name__)
S = Payment.Status
STILL_PROCESSING_CODE = "500.001.1001"  # Daraja: "request is being processed"


def payments_needing_reconciliation():
    """Pending payments older than the stale threshold + anything already flagged."""
    cutoff = timezone.now() - timedelta(minutes=settings.PAYMENT_STALE_AFTER_MINUTES)
    from django.db.models import Q

    return Payment.objects.filter(
        Q(status=S.RECONCILIATION_PENDING) | Q(status__in=[S.INITIATED, S.PENDING], initiated_at__lt=cutoff)
    ).select_related("order", "buyer")


@transaction.atomic
def reconcile_payment(payment, actor=None) -> Payment:
    """Ask Daraja what really happened and update our record accordingly."""
    payment = Payment.objects.select_for_update().select_related("order", "buyer").get(pk=payment.pk)
    if payment.status in Payment.FINAL_STATUSES or not payment.checkout_request_id:
        return payment
    try:
        data = get_daraja_client().stk_query(payment.checkout_request_id)
    except DarajaError as exc:
        if exc.error_code == STILL_PROCESSING_CODE:
            services.log_event(PaymentEvent.Type.STATUS_QUERY, payment=payment, note="Still processing")
            return payment
        services.log_event(PaymentEvent.Type.STATUS_QUERY, payment=payment, payload=exc.response_data, note=f"Query failed: {exc}")
        return payment

    services.log_event(PaymentEvent.Type.STATUS_QUERY, payment=payment, payload=data)
    code = str(data.get("ResultCode", ""))
    desc = data.get("ResultDesc", "")
    if code == "":
        return payment
    if code == "0":
        # The query does not return the receipt number; it stays blank until an admin adds it.
        services.apply_payment_result(payment, status=S.SUCCESSFUL, result_code=code, result_description=desc,
                                      metadata=data, source="reconciliation")
    else:
        status = S.CANCELLED if code == "1032" else S.FAILED
        services.apply_payment_result(payment, status=status, result_code=code, result_description=desc,
                                      metadata=data, source="reconciliation")
    services.log_event(PaymentEvent.Type.RECONCILIATION, payment=payment,
                       note=f"Reconciled by {actor.email if actor else 'system'}")
    return payment
