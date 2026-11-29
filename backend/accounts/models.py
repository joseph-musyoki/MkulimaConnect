"""Custom user model + role profiles (farmer, buyer, transporter)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone

from common.constants import ROLE_ADMIN, ROLE_BUYER, ROLE_FARMER, ROLE_TRANSPORTER
from common.utilities import normalize_kenyan_phone
from common.validators import validate_kenyan_phone


class UserRole(models.TextChoices):
    FARMER = ROLE_FARMER, "Farmer"
    BUYER = ROLE_BUYER, "Buyer"
    TRANSPORTER = ROLE_TRANSPORTER, "Transporter"
    ADMIN = ROLE_ADMIN, "Administrator"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, phone_number, password, **extra):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, phone_number=normalize_kenyan_phone(phone_number), **extra)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()  # e.g. farmers registered through USSD
        user.save(using=self._db)
        return user

    def create_user(self, email, phone_number, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        extra.setdefault("role", UserRole.BUYER)
        return self._create_user(email, phone_number, password, **extra)

    def create_superuser(self, email, phone_number, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True, role=UserRole.ADMIN)
        return self._create_user(email, phone_number, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    """Identity for every actor. Email is the login field."""

    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=12, unique=True, validators=[validate_kenyan_phone])
    full_name = models.CharField(max_length=150)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.BUYER, db_index=True)
    is_active = models.BooleanField(default=True, help_text="Account status. Untick to suspend.")
    is_staff = models.BooleanField(default=False)  # Django admin site access
    date_joined = models.DateTimeField(default=timezone.now)
    # last_login is provided by AbstractBaseUser

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["phone_number", "full_name"]

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.full_name} ({self.role})"


class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="farmer_profile")
    county = models.CharField(max_length=60, blank=True)
    location = models.CharField(max_length=120, blank=True)
    farm_location = models.CharField(max_length=200, blank=True, help_text="Farm / collection point")
    preferred_produce = models.CharField(max_length=200, blank=True)
    alternate_phone = models.CharField(max_length=12, blank=True)

    def __str__(self):
        return f"Farmer profile: {self.user.full_name}"


class BuyerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="buyer_profile")
    business_name = models.CharField(max_length=150, blank=True)
    business_type = models.CharField(max_length=80, blank=True, help_text="e.g. hotel, supermarket, retailer")
    county = models.CharField(max_length=60, blank=True)
    location = models.CharField(max_length=120, blank=True)
    contact_phone = models.CharField(max_length=12, blank=True)
    procurement_info = models.TextField(blank=True, help_text="Typical volumes, produce needed, frequency")

    def __str__(self):
        return f"Buyer profile: {self.business_name or self.user.full_name}"


class TransporterProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="transporter_profile")
    company_name = models.CharField(max_length=150, blank=True)
    contact_phone = models.CharField(max_length=12, blank=True)
    vehicle_type = models.CharField(max_length=60, blank=True)
    vehicle_registration = models.CharField(max_length=20, blank=True)
    vehicle_capacity_kg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    service_areas = models.CharField(max_length=250, blank=True, help_text="Counties served")
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"Transporter profile: {self.company_name or self.user.full_name}"
