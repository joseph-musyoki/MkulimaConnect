"""
Custom exceptions and a single, consistent error format for the whole API.

Every error response looks like:

    {
      "success": false,
      "error": {"status_code": 400, "message": "...", "details": {...}}
    }
"""
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


class BusinessRuleError(exceptions.APIException):
    """Raised by service functions when a marketplace business rule is broken."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "This action violates a marketplace rule."
    default_code = "business_rule_violation"


class ConflictError(exceptions.APIException):
    """Raised when the request conflicts with the current state (e.g. duplicates)."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "The request conflicts with the current state of the resource."
    default_code = "conflict"


def custom_exception_handler(exc, context):
    # Turn Django's own ValidationError into a DRF one so it gets a 400.
    if isinstance(exc, DjangoValidationError):
        exc = exceptions.ValidationError(detail=exc.messages)
    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()
    elif isinstance(exc, Http404):
        exc = exceptions.NotFound()

    response = drf_exception_handler(exc, context)
    if response is None:
        return None  # unexpected errors -> Django's normal 500 handling (logged)

    details = response.data
    if isinstance(details, dict) and "detail" in details and len(details) == 1:
        message = str(details["detail"])
    elif isinstance(details, list) and details:
        message = str(details[0])
    else:
        message = "Request could not be processed."

    return Response(
        {
            "success": False,
            "error": {"status_code": response.status_code, "message": message, "details": details},
        },
        status=response.status_code,
        headers=dict(response.items()),
    )
