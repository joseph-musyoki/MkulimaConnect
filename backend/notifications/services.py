"""
Notification creation. Other apps call create_notification()/notify_admins()
from their service functions - users never create notifications directly.
This module must NOT import other business apps (prevents circular imports).
"""
import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from common.constants import ROLE_ADMIN

from .models import Notification
from .providers import get_sms_provider

logger = logging.getLogger(__name__)


def _send_sms(notification_id, phone_number, message):
    try:
        get_sms_provider().send(phone_number, message)
        Notification.objects.filter(pk=notification_id).update(sms_sent=True)
    except Exception:  # an SMS failure must never break the business transaction
        logger.exception("SMS delivery failed for notification %s", notification_id)


def create_notification(*, recipient, notification_type, title, message, related_object_type="",
                        related_object_id=None, send_sms=False):
    notification = Notification.objects.create(
        recipient=recipient, notification_type=notification_type, title=title, message=message,
        related_object_type=related_object_type, related_object_id=related_object_id,
    )
    if send_sms and settings.SMS_ENABLED:
        # Only send after the surrounding DB transaction has committed.
        transaction.on_commit(lambda: _send_sms(notification.pk, recipient.phone_number, message))
    return notification


def notify_admins(*, title, message, notification_type=Notification.Type.ADMIN_ALERT,
                  related_object_type="", related_object_id=None):
    User = get_user_model()
    return [
        create_notification(recipient=a, notification_type=notification_type, title=title, message=message,
                            related_object_type=related_object_type, related_object_id=related_object_id)
        for a in User.objects.filter(role=ROLE_ADMIN, is_active=True)
    ]


def mark_as_read(notification):
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save(update_fields=["is_read", "read_at"])
    return notification


def unread_count(user) -> int:
    return Notification.objects.filter(recipient=user, is_read=False).count()
