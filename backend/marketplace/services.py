"""
Marketplace business rules, including the stock-reservation logic used by orders.

Locking strategy: every function that changes stock locks the listing row with
SELECT ... FOR UPDATE inside a transaction, so two simultaneous orders for the
same listing are processed one after the other and the stock can never be
sold twice.
"""
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from common.constants import DEFAULT_CATEGORIES, ROLE_FARMER
from common.exceptions import BusinessRuleError
from common.permissions import is_admin

from .models import Category, ProduceListing

S = ProduceListing.Status


# --------------------------------------------------------------------------
# Status calculation
# --------------------------------------------------------------------------
def compute_status(listing: ProduceListing) -> str:
    """Work out the correct status from the stock numbers and dates."""
    if listing.status == S.DEACTIVATED:
        return S.DEACTIVATED  # only changed by an explicit action
    if listing.expires_on and listing.expires_on < timezone.localdate():
        return S.EXPIRED
    if listing.available_from > timezone.localdate():
        return S.UNAVAILABLE    
    if listing.manually_unavailable or listing.quantity_available <= 0:
        return S.UNAVAILABLE
    if listing.quantity_reserved <= 0:
        return S.AVAILABLE
    if listing.quantity_available > listing.quantity_reserved:
        return S.PARTIALLY_RESERVED
    return S.RESERVED


def apply_status(listing: ProduceListing) -> None:
    """Set listing.status (caller saves)."""
    listing.status = compute_status(listing)


# --------------------------------------------------------------------------
# Farmer operations
# --------------------------------------------------------------------------
def _assert_can_manage(listing, actor):
    if listing.farmer_id != actor.id and not is_admin(actor):
        raise PermissionDenied("You can only manage your own listings.")


def create_listing(*, farmer, **data) -> ProduceListing:
    if farmer.role != ROLE_FARMER:
        raise PermissionDenied("Only farmers can create listings.")
    profile = getattr(farmer, "farmer_profile", None)
    if profile:  # default location details from the farmer profile
        data.setdefault("county", profile.county)
        data.setdefault("collection_location", profile.farm_location or profile.location)
    if not data.get("county") or not data.get("collection_location"):
        raise BusinessRuleError("County and collection location are required.")
    listing = ProduceListing(farmer=farmer, **data)
    apply_status(listing)
    listing.save()
    return listing


@transaction.atomic
def update_listing(*, listing, actor, data) -> ProduceListing:
    listing = ProduceListing.objects.select_for_update().get(pk=listing.pk)
    _assert_can_manage(listing, actor)
    if listing.status == S.DEACTIVATED:
        raise BusinessRuleError("Deactivated listings cannot be edited.")
    new_qty = data.get("quantity_available", listing.quantity_available)
    if new_qty < listing.quantity_reserved:
        raise BusinessRuleError(
            f"Quantity cannot be lower than the {listing.quantity_reserved} {listing.unit} "
            "already reserved by active orders."
        )
    for field, value in data.items():
        setattr(listing, field, value)
    apply_status(listing)
    listing.save()
    return listing


@transaction.atomic
def deactivate_listing(*, listing, actor) -> ProduceListing:
    listing = ProduceListing.objects.select_for_update().get(pk=listing.pk)
    _assert_can_manage(listing, actor)
    if listing.quantity_reserved > 0:
        raise BusinessRuleError("This listing has active orders and cannot be removed until they are completed.")
    listing.status = S.DEACTIVATED
    listing.save(update_fields=["status", "updated_at"])
    return listing


@transaction.atomic
def set_availability(*, listing, actor, available: bool) -> ProduceListing:
    """Mark produce unavailable (or available again) without touching stock."""
    listing = ProduceListing.objects.select_for_update().get(pk=listing.pk)
    _assert_can_manage(listing, actor)
    if listing.status == S.DEACTIVATED:
        raise BusinessRuleError("Deactivated listings cannot be changed.")
    listing.manually_unavailable = not available
    if available:
        today = timezone.localdate()
        listing.available_from = today
        if listing.expires_on and listing.expires_on < today:
            listing.expires_on = None
    apply_status(listing)
    listing.save(update_fields=[
        "manually_unavailable",
        "available_from",
        "expires_on",
        "status",
        "updated_at",
    ])
    return listing


def expire_outdated_listings() -> int:
    """Mark listings past their expiry date as expired. Run daily (cron / management command)."""
    qs = ProduceListing.objects.filter(expires_on__lt=timezone.localdate()).exclude(status__in=[S.EXPIRED, S.DEACTIVATED])
    return qs.update(status=S.EXPIRED)


def get_or_create_category(name: str) -> Category:
    """Used by USSD, which has no category picker. Falls back to 'Other Produce'."""
    category = Category.objects.filter(name__iexact=name).first()
    if category:
        return category
    desc = dict(DEFAULT_CATEGORIES).get(name, "")
    return Category.objects.create(name=name, description=desc)


# --------------------------------------------------------------------------
# Stock functions used by the orders app
# --------------------------------------------------------------------------
def lock_listings(ids):
    """Lock listing rows (ordered by id to avoid deadlocks). Must run inside a transaction."""
    ids = sorted(set(ids))
    listings = {l.pk: l for l in ProduceListing.objects.select_for_update().filter(pk__in=ids).order_by("pk")}
    missing = set(ids) - set(listings)
    if missing:
        raise BusinessRuleError(f"Listing(s) not found: {sorted(missing)}")
    return listings


def reserve_stock(listing: ProduceListing, quantity: Decimal) -> None:
    """Reserve stock for an order. `listing` MUST already be locked via lock_listings()."""
    if quantity <= 0:
        raise BusinessRuleError("Quantity must be greater than zero.")
    if compute_status(listing) not in (S.AVAILABLE, S.PARTIALLY_RESERVED):
        raise BusinessRuleError(f"'{listing.name}' is not currently available for ordering.")
    if quantity > listing.quantity_free:
        raise BusinessRuleError(f"Only {listing.quantity_free} {listing.unit} of '{listing.name}' is available.")
    if not listing.category.is_active:
        raise BusinessRuleError(
        "This produce category is currently unavailable."
    )
    if listing.available_from > timezone.localdate():
        raise BusinessRuleError(
        "This listing is not yet available for ordering."
    )    
    listing.quantity_reserved += quantity
    apply_status(listing)
    listing.save(update_fields=["quantity_reserved", "status", "updated_at"])


@transaction.atomic
def release_stock(listing_id, quantity: Decimal) -> None:
    """Return reserved stock after an order is cancelled or rejected."""
    if quantity <= 0:
        raise BusinessRuleError("Quantity must be greater than zero.")
    listing = ProduceListing.objects.select_for_update().get(
        pk=listing_id
    )
    if quantity > listing.quantity_reserved:
        raise BusinessRuleError(
            "Cannot release more stock than the quantity reserved."
        )
    listing.quantity_reserved -= quantity
    apply_status(listing)
    listing.save(
        update_fields=["quantity_reserved", "status", "updated_at"]
    )

@transaction.atomic
def consume_stock(listing_id, quantity: Decimal) -> None:
    """Permanently deduct stock after an order is completed."""

    if quantity <= 0:
        raise BusinessRuleError("Quantity must be greater than zero.")
    listing = ProduceListing.objects.select_for_update().get(
        pk=listing_id
    )
    if quantity > listing.quantity_reserved:
        raise BusinessRuleError(
            "Cannot consume more stock than the reserved quantity."
        )
    if quantity > listing.quantity_available:
        raise BusinessRuleError(
            "Cannot consume more stock than the available quantity."
        )
    listing.quantity_reserved -= quantity
    listing.quantity_available -= quantity
    apply_status(listing)
    listing.save(
        update_fields=[
            "quantity_reserved",
            "quantity_available",
            "status",
            "updated_at",
        ]
    )