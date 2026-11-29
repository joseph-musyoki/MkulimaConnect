"""Produce categories and listings, including the stock fields used to prevent overselling."""
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    """Configurable (not hard-coded) produce categories - manage them in the admin site."""

    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ListingQuerySet(models.QuerySet):
    def _visible_q(self):
        S = self.model.Status
        today = timezone.localdate()
        return (
            Q(status__in=[S.AVAILABLE, S.PARTIALLY_RESERVED])
            & (Q(expires_on__isnull=True) | Q(expires_on__gte=today))
            & Q(quantity_available__gt=F("quantity_reserved"))
            & Q(manually_unavailable=False)
            & Q(category__is_active=True)  # something is still free
        ) 

    def visible(self):
        """Listings buyers are allowed to see and order from."""
        return self.filter(self._visible_q())

    def visible_or_owned_by(self, user):
        """Detail pages: buyers see visible listings; owners see their own; admins see all."""
        if not user or not user.is_authenticated:
            return self.visible()
        if user.role == "admin" or user.is_superuser:
            return self
        return self.filter(self._visible_q() | Q(farmer=user))


class ProduceListing(models.Model):
    class Unit(models.TextChoices):
        KILOGRAM = "kg", "Kilograms"
        TONNE = "tonne", "Tonnes"
        BAG = "bag", "Bags"
        CRATE = "crate", "Crates"
        PIECE = "piece", "Pieces"

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        PARTIALLY_RESERVED = "partially_reserved", "Partially reserved"
        RESERVED = "reserved", "Fully reserved"
        UNAVAILABLE = "unavailable", "Unavailable"
        EXPIRED = "expired", "Expired"
        DEACTIVATED = "deactivated", "Deactivated"

    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="listings")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="listings")
    name = models.CharField(max_length=120, db_index=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="listings/%Y/%m/", null=True, blank=True)

    # Stock: quantity_available is the farmer's total stock; quantity_reserved is the
    # part locked by active orders. Free stock = available - reserved.
    quantity_available = models.DecimalField(max_digits=12, decimal_places=2)
    quantity_reserved = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    unit = models.CharField(max_length=10, choices=Unit.choices, default=Unit.KILOGRAM)
    price_per_unit = models.DecimalField(max_digits=12, decimal_places=2)

    available_from = models.DateField(default=timezone.localdate)
    expires_on = models.DateField(null=True, blank=True)
    county = models.CharField(max_length=60, db_index=True)
    collection_location = models.CharField(max_length=200)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE, db_index=True)
    manually_unavailable = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ListingQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_available__gte=0), name="listing_qty_available_gte_0"),
            models.CheckConstraint(condition=Q(quantity_reserved__gte=0), name="listing_qty_reserved_gte_0"),
            models.CheckConstraint(
                condition=Q(quantity_reserved__lte=F("quantity_available")), name="listing_reserved_lte_available"
            ),
            models.CheckConstraint(condition=Q(price_per_unit__gt=0), name="listing_price_gt_0"),
        ]

    @property
    def quantity_free(self) -> Decimal:
        return self.quantity_available - self.quantity_reserved

    def __str__(self):
        return f"{self.name} - {self.farmer.full_name}"
