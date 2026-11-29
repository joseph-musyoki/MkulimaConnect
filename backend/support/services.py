from django.db import transaction
from rest_framework.exceptions import PermissionDenied

from notifications import services as notify
from notifications.models import Notification as N
from orders.services import orders_for_user
from common.exceptions import BusinessRuleError
from common.permissions import is_admin

from .models import SupportTicket, TicketMessage


def tickets_for_user(user):
    qs = SupportTicket.objects.select_related("user", "order")
    return qs if is_admin(user) else qs.filter(user=user)


@transaction.atomic
def open_ticket(*, user, subject, description, category="other", order=None):
    if order is not None and not orders_for_user(user).filter(pk=order.pk).exists():
        raise PermissionDenied("You can only raise tickets about your own orders.")
    ticket = SupportTicket.objects.create(user=user, subject=subject, description=description, category=category, order=order)
    TicketMessage.objects.create(ticket=ticket, sender=user, message=description)
    notify.notify_admins(title="New support ticket", message=f"#{ticket.pk}: {subject}", notification_type=N.Type.SUPPORT,
                         related_object_type="ticket", related_object_id=ticket.pk)
    return ticket


@transaction.atomic
def add_message(*, ticket, sender, message):
    if ticket.status == SupportTicket.Status.CLOSED:
        raise BusinessRuleError("This ticket is closed.")
    msg = TicketMessage.objects.create(ticket=ticket, sender=sender, message=message)
    if is_admin(sender) and ticket.user_id != sender.id:
        notify.create_notification(recipient=ticket.user, notification_type=N.Type.SUPPORT, title="Support replied",
                                   message=f"New reply on ticket #{ticket.pk}.", related_object_type="ticket",
                                   related_object_id=ticket.pk)
    return msg


@transaction.atomic
def update_status(*, ticket, admin, status, resolution_notes=""):
    if not is_admin(admin):
        raise PermissionDenied("Administrator access is required.")
    ticket.status = status
    ticket.assigned_to = ticket.assigned_to or admin
    if resolution_notes:
        ticket.resolution_notes = resolution_notes
    ticket.save()
    return ticket
