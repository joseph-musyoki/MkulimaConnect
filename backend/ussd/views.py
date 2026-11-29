import logging

from django.http import HttpResponse
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from . import gateway, handlers

logger = logging.getLogger(__name__)


class USSDCallbackView(APIView):
    """
    POST /api/v1/ussd/callback/ - called by the USSD gateway, not by app users.
    Returns plain text ("CON ..." / "END ...").
    """
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []
    parser_classes = [FormParser, MultiPartParser, JSONParser]

    def post(self, request):
        if not gateway.verify_gateway(request):
            return HttpResponse("END Unauthorized", status=403, content_type="text/plain")
        try:
            req = gateway.parse_request(request.data)
        except ValueError:
            return HttpResponse("END Invalid request.", content_type="text/plain")
        try:
            reply = handlers.handle_request(req)
        except Exception:  # never leave the phone hanging with a stack trace
            logger.exception("USSD handler error")
            reply = gateway.end("Service temporarily unavailable. Please try again.")
        return HttpResponse(gateway.format_response(reply), content_type="text/plain")
