from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import IsAdminRole

from . import services
from .serializers import TicketMessageSerializer, TicketSerializer, TicketStatusSerializer


class TicketListCreateView(generics.ListCreateAPIView):
    serializer_class = TicketSerializer
    filterset_fields = ["status", "category"]

    def get_queryset(self):
        return services.tickets_for_user(self.request.user).prefetch_related("messages")

    def perform_create(self, serializer):
        serializer.instance = services.open_ticket(user=self.request.user, **serializer.validated_data)


class TicketDetailView(generics.RetrieveAPIView):
    serializer_class = TicketSerializer

    def get_queryset(self):
        return services.tickets_for_user(self.request.user).prefetch_related("messages")


class TicketMessageView(APIView):
    def post(self, request, pk):
        ticket = get_object_or_404(services.tickets_for_user(request.user), pk=pk)
        s = TicketMessageSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        msg = services.add_message(ticket=ticket, sender=request.user, message=s.validated_data["message"])
        return Response(TicketMessageSerializer(msg).data, status=status.HTTP_201_CREATED)


class TicketStatusView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        ticket = get_object_or_404(services.tickets_for_user(request.user), pk=pk)
        s = TicketStatusSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        ticket = services.update_status(ticket=ticket, admin=request.user, **s.validated_data)
        return Response(TicketSerializer(ticket).data)
