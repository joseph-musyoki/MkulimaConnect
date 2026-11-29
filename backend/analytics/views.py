from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import IsAdminRole

from . import services
from .filters import parse_date_range


class _AdminReport(APIView):
    """All analytics endpoints are administrator-only."""
    permission_classes = [IsAdminRole]
    builder = None

    def get(self, request):
        date_from, date_to = parse_date_range(request.query_params)
        return Response(self.builder(date_from, date_to))


class DashboardView(_AdminReport):
    builder = staticmethod(services.dashboard)


class OrderSummaryView(_AdminReport):
    builder = staticmethod(services.order_summary)


class PaymentSummaryView(_AdminReport):
    builder = staticmethod(services.payment_summary)


class LogisticsSummaryView(_AdminReport):
    builder = staticmethod(services.logistics_summary)


class MarketplaceStatsView(_AdminReport):
    builder = staticmethod(lambda date_from, date_to: services.marketplace_report())
