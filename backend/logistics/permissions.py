from rest_framework.permissions import BasePermission

from common.permissions import IsAdminRole, IsBuyer, IsTransporter, is_admin  # noqa: F401


class IsDeliveryParticipantOrAdmin(BasePermission):
    """Buyer, farmer, assigned transporter or admin can see a delivery."""

    def has_object_permission(self, request, view, obj):
        u = request.user
        return u.id in (obj.buyer_id, obj.farmer_id, obj.transporter_id) or is_admin(u)
