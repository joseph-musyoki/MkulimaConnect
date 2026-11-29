
"""SMS providers for MkulimaConnect."""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class BaseSMSProvider:
    def send(self, phone_number: str, message: str) -> bool:
        raise NotImplementedError


class ConsoleSMSProvider(BaseSMSProvider):
    """Development provider: logs SMS messages."""

    def send(self, phone_number, message):
        logger.info("SMS to %s: %s", phone_number, message)
        return True


class AfricasTalkingSMSProvider(BaseSMSProvider):
    """Africa's Talking SMS API provider."""

    def send(self, phone_number, message):
        if not settings.AT_API_KEY:
            raise ValueError("Africa's Talking API key is not configured.")

        phone_number = phone_number.strip()

        if not phone_number.startswith("+"):
            phone_number = f"+{phone_number}"

        payload = {
            "username": settings.AT_USERNAME,
            "to": phone_number,
            "message": message,
        }

        if settings.AT_SENDER_ID:
            payload["from"] = settings.AT_SENDER_ID

        response = requests.post(
            settings.AT_SMS_URL,
            data=payload,
            timeout=15,
            headers={
                "apiKey": settings.AT_API_KEY,
                "Accept": "application/json",
            },
        )

        response.raise_for_status()

        result = response.json()
        logger.info("Africa's Talking response: %s", result)

        recipients = result.get("SMSMessageData", {}).get("Recipients", [])

        if not recipients:
            logger.warning("Africa's Talking returned no SMS recipients.")
            return False

        successful = any(
            recipient.get("statusCode") == 101
            for recipient in recipients
        )

        return successful


def get_sms_provider() -> BaseSMSProvider:
    if settings.SMS_PROVIDER == "africastalking":
        return AfricasTalkingSMSProvider()

    return ConsoleSMSProvider()
