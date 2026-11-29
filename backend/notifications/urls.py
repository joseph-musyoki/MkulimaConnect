from django.urls import path

from . import views

urlpatterns = [
    path("", views.NotificationListView.as_view(), name="notification-list"),
    path("unread/", views.UnreadNotificationListView.as_view(), name="notification-unread"),
    path("<int:pk>/read/", views.MarkReadView.as_view(), name="notification-read"),
]
