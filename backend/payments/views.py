import logging

from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from orders.services import orders_for_user
from common.constants import ROLE_FARMER
from common.permissions import IsAdminRole, IsBuyer, is_admin

from . import callbacks, reconciliation, services
from .models import EscrowRecord, Payment
from .permissions import IsPaymentOwnerOrAdmin
from .serializers import (
    AdminPaymentSerializer, EscrowRecordSerializer, InitiatePaymentSerializer, PaymentSerializer, ReleaseSerializer,
)

logger = logging.getLogger(__name__)


def payments_for_user(user):
    qs = Payment.objects.select_related("order")
    if is_admin(user):
        return qs
    return qs.filter(Q(buyer=user) | Q(order__farmer=user))


class InitiatePaymentView(APIView):
    """POST /api/v1/payments/initiate/  {"order_id": 1, "phone_number": "0712345678"}"""
    permission_classes = [IsBuyer]
    throttle_scope = "payments"

    def post(self, request):
        s = InitiatePaymentSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        order = get_object_or_404(Order, pk=s.validated_data["order_id"], buyer=request.user)
        payment = services.initiate_payment(order=order, user=request.user, phone_number=s.validated_data.get("phone_number"))
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentCallbackView(APIView):
    """
    POST /api/v1/payments/callback/<token>/  - called by Safaricom, NOT by users.
    No JWT, but protected by the URL token (+ optional IP allow-list). Always answers
    200 {"ResultCode": 0} for anything we processed or safely ignored so that Safaricom
    does not keep retrying.
    """
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def post(self, request, token=None):
        if not callbacks.verify_callback_origin(request, token):
            logger.warning("Rejected M-Pesa callback from %s", callbacks.get_client_ip(request))
            return Response({"ResultCode": 1, "ResultDesc": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        try:
            outcome = callbacks.process_stk_callback(request.data)
        except callbacks.InvalidCallback as exc:
            services.log_event(services.E.CALLBACK_REJECTED, payload=request.data if isinstance(request.data, dict) else {}, note=str(exc))
            return Response({"ResultCode": 1, "ResultDesc": "Invalid payload"}, status=status.HTTP_400_BAD_REQUEST)
        logger.info("M-Pesa callback outcome: %s", outcome)
        return Response({"ResultCode": 0, "ResultDesc": "Accepted"})


class PaymentDetailView(generics.RetrieveAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsPaymentOwnerOrAdmin]

    def get_queryset(self):
        return payments_for_user(self.request.user)

    def get_serializer_class(self):
        return AdminPaymentSerializer if is_admin(self.request.user) else PaymentSerializer


class OrderPaymentStatusView(APIView):
    """GET /api/v1/payments/order/{order_id}/ - latest payment for an order I can see."""

    def get(self, request, order_id):
        order = get_object_or_404(orders_for_user(request.user), pk=order_id)
        payment = order.payments.order_by("-initiated_at").first()
        if not payment:
            return Response({"order": order.pk, "order_status": order.status, "payment": None})
        return Response({"order": order.pk, "order_status": order.status, "payment": PaymentSerializer(payment).data})


class MyPaymentsView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    filterset_fields = ["status"]

    def get_queryset(self):
        return payments_for_user(self.request.user)


# ---- Administration -------------------------------------------------------
class ReconciliationListView(generics.ListAPIView):
    """GET /api/v1/payments/reconciliation/ - payments that need a second look."""
    serializer_class = AdminPaymentSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        return reconciliation.payments_needing_reconciliation()


class ReconcilePaymentView(APIView):
    """POST /api/v1/payments/{id}/reconcile/ - re-check one payment with Daraja."""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk)
        payment = reconciliation.reconcile_payment(payment, actor=request.user)
        return Response(AdminPaymentSerializer(payment).data)


class EscrowDetailView(APIView):
    """GET /api/v1/payments/escrow/{order_id}/ - escrow-style workflow record."""

    def get(self, request, order_id):
        order = get_object_or_404(orders_for_user(request.user), pk=order_id)
        escrow = get_object_or_404(EscrowRecord, order=order)
        return Response(EscrowRecordSerializer(escrow).data)


class RecordReleaseView(APIView):
    """POST /api/v1/payments/escrow/{order_id}/record-release/ (admin)."""
    permission_classes = [IsAdminRole]

    def post(self, request, order_id):
        s = ReleaseSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        order = get_object_or_404(Order, pk=order_id)
        escrow = services.record_release(order=order, admin=request.user, **s.validated_data)
        return Response(EscrowRecordSerializer(escrow).data)
