from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(generics.ListAPIView):
    """GET /api/v1/notifications/"""
    serializer_class = NotificationSerializer
    filterset_fields = ["notification_type", "is_read"]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


class UnreadNotificationListView(NotificationListView):
    """GET /api/v1/notifications/unread/"""

    def get_queryset(self):
        return super().get_queryset().filter(is_read=False)


class MarkReadView(APIView):
    """POST /api/v1/notifications/{id}/read/"""

    def post(self, request, pk):
        notification = generics.get_object_or_404(Notification, pk=pk, recipient=request.user)
        services.mark_as_read(notification)
        return Response(NotificationSerializer(notification).data, status=status.HTTP_200_OK)
