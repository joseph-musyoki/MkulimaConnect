from django.conf import settings
from django.db import models
from django.db.models import Q

ESCROW_DISCLAIMER = (
    "Prototype workflow only: this records payment verification and delivery confirmation. "
    "It does NOT hold or release M-Pesa funds. Real escrow custody needs a regulated arrangement."
)


class Payment(models.Model):
    class Status(models.TextChoices):
        INITIATED = "initiated", "Initiated"
        PENDING = "pending", "Pending"
        SUCCESSFUL = "successful", "Successful"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"
        RECONCILIATION_PENDING = "reconciliation_pending", "Reconciliation pending"

    class Method(models.TextChoices):
        MPESA = "mpesa", "M-Pesa"

    ACTIVE_STATUSES = (Status.INITIATED, Status.PENDING, Status.RECONCILIATION_PENDING)
    FINAL_STATUSES = (Status.SUCCESSFUL, Status.FAILED, Status.CANCELLED)

    order = models.ForeignKey("orders.Order", on_delete=models.PROTECT, related_name="payments")
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=14, decimal_places=2, help_text="Whole shillings actually charged")
    phone_number = models.CharField(max_length=12)
    method = models.CharField(max_length=10, choices=Method.choices, default=Method.MPESA)
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.INITIATED, db_index=True)

    mpesa_receipt_number = models.CharField(max_length=30, blank=True)
    merchant_request_id = models.CharField(max_length=60, blank=True)
    checkout_request_id = models.CharField(max_length=80, blank=True, null=True, unique=True)
    result_code = models.CharField(max_length=10, blank=True)
    result_description = models.CharField(max_length=255, blank=True)
    response_metadata = models.JSONField(default=dict, blank=True)

    initiated_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-initiated_at"]
        constraints = [
            # At most ONE in-flight payment per order...
            models.UniqueConstraint(
                fields=["order"], condition=Q(status__in=["initiated", "pending", "reconciliation_pending"]),
                name="one_active_payment_per_order",
            ),
            # ...and at most ONE successful payment per order (no double charging).
            models.UniqueConstraint(fields=["order"], condition=Q(status="successful"), name="one_successful_payment_per_order"),
            # An M-Pesa receipt can only ever be used once.
            models.UniqueConstraint(
                fields=["mpesa_receipt_number"], condition=~Q(mpesa_receipt_number=""), name="unique_mpesa_receipt"
            ),
        ]

    def __str__(self):
        return f"Payment #{self.pk} {self.status} KSh {self.amount}"


class PaymentEvent(models.Model):
    """Append-only audit log of everything that happens to a payment."""

    class Type(models.TextChoices):
        INITIATION_REQUEST = "initiation_request", "Initiation request"
        INITIATION_RESPONSE = "initiation_response", "Initiation response"
        INITIATION_ERROR = "initiation_error", "Initiation error"
        CALLBACK_RECEIVED = "callback_received", "Callback received"
        CALLBACK_DUPLICATE = "callback_duplicate", "Duplicate callback ignored"
        CALLBACK_REJECTED = "callback_rejected", "Callback rejected"
        STATUS_QUERY = "status_query", "Status query"
        STATUS_CHANGE = "status_change", "Status change"
        RECONCILIATION = "reconciliation", "Reconciliation"
        ESCROW = "escrow", "Escrow workflow"

    payment = models.ForeignKey(Payment, null=True, blank=True, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=30, choices=Type.choices)
    checkout_request_id = models.CharField(max_length=80, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]


class EscrowRecord(models.Model):
    """Records the payment-verified -> delivery-confirmed -> release-recorded workflow."""

    class Status(models.TextChoices):
        PAYMENT_VERIFIED = "payment_verified", "Payment verified"
        DELIVERY_CONFIRMED = "delivery_confirmed", "Delivery confirmed (release eligible)"
        RELEASE_RECORDED = "release_recorded", "Release recorded"

    order = models.OneToOneField("orders.Order", on_delete=models.PROTECT, related_name="escrow")
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name="escrow_records")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.PAYMENT_VERIFIED)
    payment_verified_at = models.DateTimeField(auto_now_add=True)
    delivery_confirmed_at = models.DateTimeField(null=True, blank=True)
    release_recorded_at = models.DateTimeField(null=True, blank=True)
    released_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    release_reference = models.CharField(max_length=60, blank=True, help_text="e.g. B2C / bank payout reference")
    notes = models.TextField(blank=True)
