"""
Role-based permission classes used by every app.

Roles are plain strings stored on the user (see common/constants.py), so this
module has no dependency on the accounts app (avoids circular imports).
"""
from rest_framework.permissions import BasePermission

from .constants import ROLE_ADMIN, ROLE_BUYER, ROLE_FARMER, ROLE_TRANSPORTER


class RolePermission(BasePermission):
    """Base class: allow only active, authenticated users whose role is listed."""

    allowed_roles: tuple = ()
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and getattr(user, "role", None) in self.allowed_roles
        )


class IsFarmer(RolePermission):
    allowed_roles = (ROLE_FARMER,)
    message = "Only farmers can perform this action."


class IsBuyer(RolePermission):
    allowed_roles = (ROLE_BUYER,)
    message = "Only buyers can perform this action."


class IsTransporter(RolePermission):
    allowed_roles = (ROLE_TRANSPORTER,)
    message = "Only transporters can perform this action."


class IsAdminRole(RolePermission):
    allowed_roles = (ROLE_ADMIN,)
    message = "Administrator access is required."


def is_admin(user) -> bool:
    """Check whether a user has administrator privileges."""
    return bool(
        user
        and user.is_authenticated
        and (
            getattr(user, "role", None) == ROLE_ADMIN
            or user.is_superuser
        )
    )
