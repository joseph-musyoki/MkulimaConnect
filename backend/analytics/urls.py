from django.urls import path

from . import views

urlpatterns = [
    path("dashboard/", views.DashboardView.as_view(), name="analytics-dashboard"),
    path("orders/", views.OrderSummaryView.as_view(), name="analytics-orders"),
    path("payments/", views.PaymentSummaryView.as_view(), name="analytics-payments"),
    path("logistics/", views.LogisticsSummaryView.as_view(), name="analytics-logistics"),
    path("marketplace/", views.MarketplaceStatsView.as_view(), name="analytics-marketplace"),
]
