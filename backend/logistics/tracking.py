"""Tracking timeline helpers."""
from .models import Delivery, TrackingEvent


def record_event(delivery: Delivery, status: str, user=None, *, latitude=None, longitude=None,
                 location_note="", notes="") -> TrackingEvent:
    return TrackingEvent.objects.create(
        delivery=delivery, status=status, recorded_by=user, latitude=latitude, longitude=longitude,
        location_note=location_note, notes=notes,
    )


def get_timeline(delivery: Delivery):
    """Chronological list of events (oldest first)."""
    return delivery.events.select_related("recorded_by").order_by("created_at", "id")
