from rest_framework.permissions import SAFE_METHODS, BasePermission

from common.permissions import IsFarmer, is_admin  # noqa: F401


class IsListingOwnerOrReadOnly(BasePermission):
    """Only the farmer who created a listing (or an admin) can change it."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.farmer_id == request.user.id or is_admin(request.user)
