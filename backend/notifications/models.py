from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        ORDER_CREATED = "order_created", "Order created"
        ORDER_ACCEPTED = "order_accepted", "Order accepted"
        ORDER_REJECTED = "order_rejected", "Order rejected"
        ORDER_CANCELLED = "order_cancelled", "Order cancelled"
        PAYMENT_CONFIRMED = "payment_confirmed", "Payment confirmed"
        PAYMENT_FAILED = "payment_failed", "Payment failed"
        DELIVERY_ASSIGNED = "delivery_assigned", "Delivery assigned"
        PICKUP_CONFIRMED = "pickup_confirmed", "Pickup confirmed"
        DELIVERY_PROGRESS = "delivery_progress", "Delivery progress"
        DELIVERY_COMPLETED = "delivery_completed", "Delivery completed"
        ADMIN_ALERT = "admin_alert", "Administrative alert"
        SUPPORT = "support", "Support"
        GENERAL = "general", "General"

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    notification_type = models.CharField(max_length=30, choices=Type.choices, default=Type.GENERAL)
    title = models.CharField(max_length=150)
    message = models.TextField()
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    # Loose reference to the object the notification is about (no hard dependency on other apps)
    related_object_type = models.CharField(max_length=40, blank=True)
    related_object_id = models.PositiveBigIntegerField(null=True, blank=True)
    sms_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.recipient_id}: {self.title}"
