
"""
Thin client for the M-Pesa Daraja API (STK Push / Lipa na M-Pesa Online).

All credentials come from settings.MPESA.
"""
import base64
import logging

import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

logger = logging.getLogger(__name__)

BASE_URLS = {
    "sandbox": "https://sandbox.safaricom.co.ke",
    "production": "https://api.safaricom.co.ke",
}


class DarajaError(Exception):
    """Raised for failures communicating with Daraja."""

    def __init__(self, message, status_code=None, response_data=None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data or {}

    @property
    def error_code(self):
        return str(self.response_data.get("errorCode", ""))


class DarajaClient:

    def __init__(self):
        self.cfg = settings.MPESA

        required = (
            "CONSUMER_KEY",
            "CONSUMER_SECRET",
            "SHORTCODE",
            "PASSKEY",
            "CALLBACK_URL",
        )

        missing = [
            key for key in required
            if not self.cfg.get(key)
        ]

        if missing:
            raise DarajaError(
                f"Missing M-Pesa configuration: {', '.join(missing)}"
            )

        environment = self.cfg["ENVIRONMENT"]

        if environment not in BASE_URLS:
            raise DarajaError(
                f"Unsupported M-Pesa environment: {environment}"
            )

        self.base_url = BASE_URLS[environment]
        self.timeout = self.cfg["TIMEOUT_SECONDS"]

        self.token_cache_key = f"daraja_access_token_{environment}"

    # Authentication
    def get_access_token(self) -> str:
        token = cache.get(self.token_cache_key)

        if token:
            return token

        try:
            response = requests.get(
                f"{self.base_url}/oauth/v1/generate"
                "?grant_type=client_credentials",
                auth=(
                    self.cfg["CONSUMER_KEY"],
                    self.cfg["CONSUMER_SECRET"],
                ),
                timeout=self.timeout,
            )

            response.raise_for_status()
            data = response.json()
            token = data["access_token"]

        except (requests.RequestException, KeyError, ValueError) as exc:
            raise DarajaError(
                f"Could not obtain Daraja access token: {exc}"
            ) from exc

        cache.set(
            self.token_cache_key,
            token,
            timeout=max(60, int(data.get("expires_in", 3599)) - 60),
        )

        return token

    # Helpers
    def _timestamp_and_password(self):
        timestamp = timezone.localtime().strftime("%Y%m%d%H%M%S")

        raw = (
            f"{self.cfg['SHORTCODE']}"
            f"{self.cfg['PASSKEY']}"
            f"{timestamp}"
        )

        password = base64.b64encode(raw.encode()).decode()

        return timestamp, password

    def _post(self, path, payload):
        headers = {
            "Authorization": f"Bearer {self.get_access_token()}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(
                f"{self.base_url}{path}",
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )

        except requests.RequestException as exc:
            raise DarajaError(
                f"Network error calling Daraja: {exc}"
            ) from exc

        try:
            data = response.json()
        except ValueError:
            data = {"raw": response.text[:500]}

        if response.status_code != 200:
            raise DarajaError(
                f"Daraja returned HTTP {response.status_code}",
                response.status_code,
                data,
            )

        return data

    # STK Push
    def stk_push(
        self,
        *,
        phone_number,
        amount,
        account_reference,
        description,
    ) -> dict:

        timestamp, password = self._timestamp_and_password()

        payload = {
            "BusinessShortCode": self.cfg["SHORTCODE"],
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),
            "PartyA": phone_number,
            "PartyB": self.cfg["SHORTCODE"],
            "PhoneNumber": phone_number,
            "CallBackURL": self.cfg["CALLBACK_URL"],
            "AccountReference": account_reference[:12],
            "TransactionDesc": description[:13],
        }

        data = self._post(
            "/mpesa/stkpush/v1/processrequest",
            payload,
        )

        if str(data.get("ResponseCode")) != "0":
            raise DarajaError(
                data.get("ResponseDescription", "STK push rejected"),
                200,
                data,
            )

        return data

    # STK Query
    def stk_query(self, checkout_request_id) -> dict:

        timestamp, password = self._timestamp_and_password()

        payload = {
            "BusinessShortCode": self.cfg["SHORTCODE"],
            "Password": password,
            "Timestamp": timestamp,
            "CheckoutRequestID": checkout_request_id,
        }

        return self._post(
            "/mpesa/stkpushquery/v1/query",
            payload,
        )


def get_daraja_client() -> DarajaClient:
    return DarajaClient()
