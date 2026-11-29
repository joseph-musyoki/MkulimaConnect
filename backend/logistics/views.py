from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from common.permissions import IsAdminRole, IsTransporter

from . import services, tracking
from .models import Delivery
from .permissions import IsDeliveryParticipantOrAdmin
from .serializers import (
    AssignSerializer, ConfirmSerializer, CreateDeliverySerializer, DeliverySerializer,
    TrackingEventSerializer, UpdateStatusSerializer,
)


class DeliveryListCreateView(generics.ListCreateAPIView):
    """GET (authorised deliveries) / POST (admin creates a delivery for a paid order)."""
    serializer_class = DeliverySerializer
    filterset_fields = ["status"]

    def get_permissions(self):
        return [IsAdminRole()] if self.request.method == "POST" else super().get_permissions()

    def get_queryset(self):
        return services.deliveries_for_user(self.request.user)

    def create(self, request, *args, **kwargs):
        s = CreateDeliverySerializer(data=request.data)
        s.is_valid(raise_exception=True)
        order = get_object_or_404(Order, pk=s.validated_data["order_id"])
        delivery = services.create_delivery_for_order(order, actor=request.user)
        return Response(DeliverySerializer(delivery).data, status=status.HTTP_201_CREATED)


class DeliveryDetailView(generics.RetrieveAPIView):
    serializer_class = DeliverySerializer
    permission_classes = [IsDeliveryParticipantOrAdmin]

    def get_queryset(self):
        return services.deliveries_for_user(self.request.user)


class _DeliveryAction(APIView):
    def get_delivery(self, request, pk):
        return get_object_or_404(services.deliveries_for_user(request.user), pk=pk)


class AssignView(_DeliveryAction):
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        s = AssignSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = services.assign_transporter(get_object_or_404(Delivery, pk=pk), s.validated_data["transporter"], request.user)
        return Response(DeliverySerializer(d).data)


class AcceptView(_DeliveryAction):
    permission_classes = [IsTransporter]

    def post(self, request, pk):
        return Response(DeliverySerializer(services.accept_assignment(self.get_delivery(request, pk), request.user)).data)


class UpdateStatusView(_DeliveryAction):
    def post(self, request, pk):
        s = UpdateStatusSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = dict(s.validated_data)
        d = services.update_status(self.get_delivery(request, pk), request.user, data.pop("status"), **data)
        return Response(DeliverySerializer(d).data)


class ConfirmView(_DeliveryAction):
    throttle_scope = "delivery_confirm"

    def post(self, request, pk):
        s = ConfirmSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = services.confirm_delivery(self.get_delivery(request, pk), request.user, s.validated_data["verification_code"])
        return Response(DeliverySerializer(d).data)


class TrackingView(generics.ListAPIView):
    """GET /deliveries/{id}/tracking/ - chronological timeline."""
    serializer_class = TrackingEventSerializer
    pagination_class = None

    def get_queryset(self):
        d = get_object_or_404(services.deliveries_for_user(self.request.user), pk=self.kwargs["pk"])
        return tracking.get_timeline(d)
