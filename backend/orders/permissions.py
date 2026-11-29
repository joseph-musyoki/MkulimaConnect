from rest_framework.permissions import BasePermission

from common.permissions import IsBuyer, IsFarmer, is_admin  # noqa: F401


class IsOrderParticipantOrAdmin(BasePermission):
    """Object-level: only the buyer, the farmer of the order, or an admin."""

    def has_object_permission(self, request, view, obj):
        return request.user.id in (obj.buyer_id, obj.farmer_id) or is_admin(request.user)
