from django.urls import path

from . import views

urlpatterns = [
    path("deliveries/", views.DeliveryListCreateView.as_view(), name="delivery-list"),
    path("deliveries/<int:pk>/", views.DeliveryDetailView.as_view(), name="delivery-detail"),
    path("deliveries/<int:pk>/assign/", views.AssignView.as_view(), name="delivery-assign"),
    path("deliveries/<int:pk>/accept/", views.AcceptView.as_view(), name="delivery-accept"),
    path("deliveries/<int:pk>/update-status/", views.UpdateStatusView.as_view(), name="delivery-update-status"),
    path("deliveries/<int:pk>/confirm/", views.ConfirmView.as_view(), name="delivery-confirm"),
    path("deliveries/<int:pk>/tracking/", views.TrackingView.as_view(), name="delivery-tracking"),
]
