"""Business logic for account creation."""
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.exceptions import PermissionDenied

from common.constants import ROLE_ADMIN, ROLE_BUYER, ROLE_FARMER, ROLE_TRANSPORTER
from common.exceptions import BusinessRuleError

from .models import BuyerProfile, FarmerProfile, TransporterProfile

User = get_user_model()

# Which optional profile fields each role may set at registration.
PROFILE_FIELDS = {
    ROLE_FARMER: {"county", "location", "farm_location", "preferred_produce"},
    ROLE_BUYER: {"business_name", "business_type", "county", "location"},
    ROLE_TRANSPORTER: {"company_name", "vehicle_type", "vehicle_registration"},
}
PROFILE_MODELS = {ROLE_FARMER: FarmerProfile, ROLE_BUYER: BuyerProfile, ROLE_TRANSPORTER: TransporterProfile}


@transaction.atomic
def register_user(*, email, phone_number, full_name, password, role, profile_data=None):
    """Create a user and the matching empty/seeded profile. Admins can't self-register."""
    if role == ROLE_ADMIN:
        raise PermissionDenied("Administrator accounts cannot be self-registered.")
    if role not in PROFILE_MODELS:
        raise BusinessRuleError("Invalid role.")
    user = User.objects.create_user(
        email=email, phone_number=phone_number, password=password, full_name=full_name, role=role
    )
    allowed = PROFILE_FIELDS[role]
    data = {k: v for k, v in (profile_data or {}).items() if k in allowed}
    PROFILE_MODELS[role].objects.create(user=user, **data)
    return user


def ussd_placeholder_email(phone_number: str) -> str:
    """USSD farmers have no email, so we generate a unique placeholder login id."""
    return f"{phone_number}@ussd.mkulimaconnect.local"


def get_or_create_profile(user):
    model = PROFILE_MODELS.get(user.role)
    if model is None:
        raise PermissionDenied("This account type has no profile.")
    profile, _ = model.objects.get_or_create(user=user)
    return profile
