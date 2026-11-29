"""
M-Pesa STK callback processing.

SECURITY: a callback is NOT trusted just because it reaches our endpoint.
We (1) check the secret token embedded in the callback URL (and optionally the
source IP), (2) validate the payload structure, (3) match it to a payment we
created ourselves, (4) verify the amount, (5) ignore duplicates, and (6) log
everything. Anything doubtful goes to RECONCILIATION_PENDING for an admin /
the status-query reconciliation job.
"""
import hmac
import logging
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db import transaction

from . import services
from .models import Payment, PaymentEvent

logger = logging.getLogger(__name__)
E = PaymentEvent.Type
S = Payment.Status

RESULT_CANCELLED_BY_USER = 1032


class InvalidCallback(Exception):
    pass


@dataclass
class ParsedCallback:
    merchant_request_id: str
    checkout_request_id: str
    result_code: int
    result_desc: str
    amount: Decimal | None
    receipt: str
    phone: str


def get_client_ip(request) -> str:
    fwd = request.META.get("HTTP_X_FORWARDED_FOR")
    return fwd.split(",")[0].strip() if fwd else request.META.get("REMOTE_ADDR", "")


def verify_callback_origin(request, token=None) -> bool:
    """Verify the callback token and optional source IP allowlist."""

    expected = settings.MPESA["CALLBACK_TOKEN"]

    # Reject callbacks if the secret has not been configured.
    if not expected:
        return False

    # Reject missing or incorrect tokens.
    if not hmac.compare_digest(str(token or ""), expected):
        return False

    allowed_ips = settings.MPESA["CALLBACK_ALLOWED_IPS"]

    if allowed_ips and get_client_ip(request) not in allowed_ips:
        return False

    return True
  

def parse_stk_callback(payload) -> ParsedCallback:
    try:
        cb = payload["Body"]["stkCallback"]
        checkout_id = str(cb["CheckoutRequestID"])
        result_code = int(cb["ResultCode"])
    except (KeyError, TypeError, ValueError) as exc:
        raise InvalidCallback("Malformed callback structure") from exc

    items = {}
    for item in (cb.get("CallbackMetadata") or {}).get("Item", []):
        if isinstance(item, dict) and "Name" in item:
            items[item["Name"]] = item.get("Value")
    try:
        amount = Decimal(str(items["Amount"])) if "Amount" in items else None
    except InvalidOperation as exc:
        raise InvalidCallback("Invalid amount") from exc
    return ParsedCallback(
        merchant_request_id=str(cb.get("MerchantRequestID", "")), checkout_request_id=checkout_id,
        result_code=result_code, result_desc=str(cb.get("ResultDesc", "")), amount=amount,
        receipt=str(items.get("MpesaReceiptNumber", "") or ""), phone=str(items.get("PhoneNumber", "") or ""),
    )


@transaction.atomic
def process_stk_callback(payload) -> str:
    """Returns one of: 'processed', 'duplicate', 'unknown', 'needs_reconciliation'."""
    parsed = parse_stk_callback(payload)  # raises InvalidCallback

    payment = (
        Payment.objects.select_for_update().select_related("order", "buyer")
        .filter(checkout_request_id=parsed.checkout_request_id).first()
    )
    if payment is None:
        services.log_event(E.CALLBACK_REJECTED, payload=payload, note="Unknown CheckoutRequestID",
                           checkout_request_id=parsed.checkout_request_id)
        return "unknown"

    services.log_event(E.CALLBACK_RECEIVED, payment=payment, payload=payload)

    # Idempotency: a repeated callback must not create a second effect.
    if payment.status in Payment.FINAL_STATUSES:
        services.log_event(E.CALLBACK_DUPLICATE, payment=payment, note="Callback for an already-final payment")
        return "duplicate"

    if parsed.result_code == 0:
        # Verify that what was paid matches what we asked for.
        if parsed.amount is None or parsed.amount != payment.amount or not parsed.receipt:
            payment.status = S.RECONCILIATION_PENDING
            payment.result_code = str(parsed.result_code)
            payment.result_description = "Callback amount/receipt did not match - manual review"
            payment.save()
            services.log_event(E.STATUS_CHANGE, payment=payment, note="Amount or receipt mismatch")
            return "needs_reconciliation"
        services.apply_payment_result(
            payment, status=S.SUCCESSFUL, result_code=parsed.result_code, result_description=parsed.result_desc,
            receipt=parsed.receipt, metadata=payload,
        )
    else:
        new_status = S.CANCELLED if parsed.result_code == RESULT_CANCELLED_BY_USER else S.FAILED
        services.apply_payment_result(
            payment, status=new_status, result_code=parsed.result_code, result_description=parsed.result_desc,
            metadata=payload,
        )
    return "processed"
