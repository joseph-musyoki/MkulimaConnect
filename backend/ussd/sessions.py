"""Session lifecycle: new sessions, state changes, timeouts, termination."""

from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import USSDSession


def get_or_start(req):
    """Return (session, is_new). Expired sessions are reset to a fresh start."""

    session, created = USSDSession.objects.get_or_create(
        session_id=req.session_id,
        defaults={
            "phone_number": req.phone_number,
            "service_code": req.service_code,
        },
    )

    if not created:
        # A session must belong to the phone number that initiated it.
        if session.phone_number != req.phone_number:
            raise ValueError("Session phone number mismatch.")

        expired = (
            timezone.now() - session.updated_at
            > timedelta(seconds=settings.USSD_SESSION_TIMEOUT_SECONDS)
        )

        if expired or not session.is_active:
            session.state = "MAIN_MENU"
            session.data = {}
            session.is_active = True
            session.phone_number = req.phone_number
            session.service_code = req.service_code
            session.save()
            return session, True

    return session, created


def set_state(session, state, **data):
    session.state = state
    session.data = {**session.data, **data}
    session.save(update_fields=["state", "data", "updated_at"])


def reset(session):
    session.state = "MAIN_MENU"
    session.data = {}
    session.save(update_fields=["state", "data", "updated_at"])


def terminate(session):
    session.is_active = False
    session.save(update_fields=["is_active", "updated_at"])