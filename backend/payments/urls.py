from django.urls import path

from . import views

urlpatterns = [
    path("initiate/", views.InitiatePaymentView.as_view(), name="payment-initiate"),
    # Callback: with and without the secret token segment (token is required when configured)
    path("callback/", views.PaymentCallbackView.as_view(), name="payment-callback"),
    path("callback/<str:token>/", views.PaymentCallbackView.as_view(), name="payment-callback-token"),
    path("my-payments/", views.MyPaymentsView.as_view(), name="my-payments"),
    path("reconciliation/", views.ReconciliationListView.as_view(), name="payment-reconciliation"),
    path("order/<int:order_id>/", views.OrderPaymentStatusView.as_view(), name="payment-order-status"),
    path("escrow/<int:order_id>/", views.EscrowDetailView.as_view(), name="escrow-detail"),
    path("escrow/<int:order_id>/record-release/", views.RecordReleaseView.as_view(), name="escrow-release"),
    path("<int:pk>/", views.PaymentDetailView.as_view(), name="payment-detail"),
    path("<int:pk>/reconcile/", views.ReconcilePaymentView.as_view(), name="payment-reconcile"),
]
