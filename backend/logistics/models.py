from django.conf import settings
from django.db import models


class Delivery(models.Model):
    class Status(models.TextChoices):
        UNASSIGNED = "unassigned", "Awaiting transporter"
        ASSIGNED = "assigned", "Assigned"
        ACCEPTED = "accepted", "Accepted"
        PICKUP_CONFIRMED = "pickup_confirmed", "Pickup confirmed"
        IN_TRANSIT = "in_transit", "In transit"
        DELIVERED = "delivered", "Delivered"
        FAILED_DELIVERY = "failed_delivery", "Failed delivery"
        RETURNED = "returned", "Returned"

    order = models.OneToOneField("orders.Order", on_delete=models.PROTECT, related_name="delivery")
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="deliveries_as_farmer")
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="deliveries_as_buyer")
    transporter = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name="assigned_deliveries")
    collection_location = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    delivery_instructions = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNASSIGNED, db_index=True)

    # The delivery code is stored HASHED; the plain code is only sent to the buyer once.
    verification_code_hash = models.CharField(max_length=128, blank=True)
    confirmation_attempts = models.PositiveSmallIntegerField(default=0)
    failure_reason = models.TextField(blank=True)

    assigned_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "deliveries"

    def __str__(self):
        return f"Delivery #{self.pk} for {self.order.reference} ({self.status})"


class TrackingEvent(models.Model):
    """One row in the delivery timeline (event-based tracking, not continuous GPS)."""

    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name="events")
    status = models.CharField(max_length=20, choices=Delivery.Status.choices)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_note = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
