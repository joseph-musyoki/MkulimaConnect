from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("accounts.urls")),
    path("api/v1/payments/", include("payments.urls")),
    path("api/v1/marketplace/", include("marketplace.urls")),
    path("api/v1/notifications/", include("notifications.urls")),
    path("api/v1/analytics/", include("analytics.urls")),
    path("api/v1/orders/", include("orders.urls")),
    path("api/v1/logistics/", include("logistics.urls")),
    path("api/v1/ussd/", include("ussd.urls")),
    path("api/v1/support/", include("support.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)