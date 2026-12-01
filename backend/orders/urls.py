from django.urls import path

from . import views

urlpatterns = [
    path("", views.OrderListCreateView.as_view(), name="order-list"),
    path("my-orders/", views.MyOrdersView.as_view(), name="my-orders"),
    path("<int:pk>/", views.OrderDetailView.as_view(), name="order-detail"),
    path("<int:pk>/accept/", views.AcceptOrderView.as_view(), name="order-accept"),
    path("<int:pk>/reject/", views.RejectOrderView.as_view(), name="order-reject"),
    path("<int:pk>/cancel/", views.CancelOrderView.as_view(), name="order-cancel"),
    path("<int:pk>/process/", views.ProcessOrderView.as_view(), name="order-process"),
    path("<int:pk>/ready-for-pickup/", views.ReadyForPickupView.as_view(), name="order-ready-for-pickup"),
]
