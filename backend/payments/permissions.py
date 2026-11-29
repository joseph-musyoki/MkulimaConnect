from rest_framework.permissions import BasePermission

from common.permissions import IsAdminRole, IsBuyer, is_admin  # noqa: F401


class IsPaymentOwnerOrAdmin(BasePermission):
    """The buyer who paid, the farmer receiving the order, or an admin."""

    def has_object_permission(self, request, view, obj):
        return request.user.id in (obj.buyer_id, obj.order.farmer_id) or is_admin(request.user)
