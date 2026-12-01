from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from common.permissions import IsBuyer, IsFarmer

from . import services
from .permissions import IsOrderParticipantOrAdmin
from .serializers import CreateOrderSerializer, OrderSerializer, ReasonSerializer


class OrderListCreateView(generics.ListCreateAPIView):
    """GET /orders/ (own orders; admins see all) / POST /orders/ (buyers)."""
    filterset_fields = ["status"]
    ordering_fields = ["created_at", "total_amount"]

    def get_permissions(self):
        return [IsBuyer()] if self.request.method == "POST" else super().get_permissions()

    def get_serializer_class(self):
        return CreateOrderSerializer if self.request.method == "POST" else OrderSerializer

    def get_queryset(self):
        return services.orders_for_user(self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        order = services.create_order(
            buyer=request.user,
            items=[{"listing_id": i["listing_id"], "quantity": i["quantity"]} for i in d["items"]],
            delivery_address=d["delivery_address"], delivery_county=d.get("delivery_county", ""),
            delivery_instructions=d.get("delivery_instructions", ""), buyer_notes=d.get("buyer_notes", ""),
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class MyOrdersView(generics.ListAPIView):
    """GET /orders/my-orders/ - orders where I am the buyer or the farmer."""
    serializer_class = OrderSerializer
    filterset_fields = ["status"]

    def get_queryset(self):
        u = self.request.user
        return services.orders_for_user(u).filter(**({"buyer": u} if u.role == "buyer" else {"farmer": u})) \
            if u.role in ("buyer", "farmer") else services.orders_for_user(u)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsOrderParticipantOrAdmin]

    def get_queryset(self):
        return services.orders_for_user(self.request.user)


class _OrderActionView(APIView):
    """Base for POST /orders/{id}/<action>/ endpoints."""

    permission_classes = []

    def get_order(self, request, pk):
        order = get_object_or_404(services.orders_for_user(request.user), pk=pk)
        self.check_object_permissions(request, order)
        return order

    def respond(self, order):
        return Response(OrderSerializer(services.orders_for_user(self.request.user).get(pk=order.pk)).data)


class AcceptOrderView(_OrderActionView):
    permission_classes = [IsFarmer]

    def post(self, request, pk):
        return self.respond(services.accept_order(self.get_order(request, pk), request.user))


class RejectOrderView(_OrderActionView):
    permission_classes = [IsFarmer]

    def post(self, request, pk):
        s = ReasonSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        return self.respond(services.reject_order(self.get_order(request, pk), request.user, s.validated_data.get("reason", "")))


class ProcessOrderView(_OrderActionView):
    """POST /orders/{id}/process/ - farmer starts preparing a paid order."""
    permission_classes = [IsFarmer]

    def post(self, request, pk):
        return self.respond(services.start_processing(self.get_order(request, pk), request.user))


class ReadyForPickupView(_OrderActionView):
    """POST /orders/{id}/ready-for-pickup/ - farmer confirms preparation is complete."""
    permission_classes = [IsFarmer]

    def post(self, request, pk):
        return self.respond(services.mark_ready_for_pickup(self.get_order(request, pk), request.user))


class CancelOrderView(_OrderActionView):
    permission_classes = [IsAuthenticated, IsOrderParticipantOrAdmin]

    def post(self, request, pk):
        s = ReasonSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        return self.respond(services.cancel_order(self.get_order(request, pk), request.user, s.validated_data.get("reason", "")))
