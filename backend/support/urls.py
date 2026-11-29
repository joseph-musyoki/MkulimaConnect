from django.urls import path

from . import views

urlpatterns = [
    path("tickets/", views.TicketListCreateView.as_view(), name="ticket-list"),
    path("tickets/<int:pk>/", views.TicketDetailView.as_view(), name="ticket-detail"),
    path("tickets/<int:pk>/messages/", views.TicketMessageView.as_view(), name="ticket-message"),
    path("tickets/<int:pk>/status/", views.TicketStatusView.as_view(), name="ticket-status"),
]
