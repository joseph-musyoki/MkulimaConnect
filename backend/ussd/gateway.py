"""
USSD gateway adapter. Written for Africa's Talking (sample provider) which POSTs
form fields: sessionId, serviceCode, phoneNumber, networkCode, text
- `text` is the whole input history joined with '*' (empty on the first request)
- replies must be plain text starting with "CON " (continue) or "END " (finish)

To use another provider, only this file needs to change.
Callback URL to register with the provider (SAMPLE - replace with your domain):
    https://your-public-domain.example.com/api/v1/ussd/callback/?secret=<USSD_GATEWAY_SECRET>
"""
import hmac
from dataclasses import dataclass

from django.conf import settings

from common.utilities import normalize_kenyan_phone

MAX_SCREEN_CHARS = 182  # typical USSD screen limit


@dataclass
class USSDRequest:
    session_id: str
    service_code: str
    phone_number: str
    text: str

    @property
    def latest_input(self) -> str:
        return self.text.split("*")[-1].strip() if self.text else ""


@dataclass
class USSDReply:
    message: str
    end: bool = False


def parse_request(data) -> USSDRequest:
    """Raises ValueError when mandatory fields are missing/invalid."""
    session_id = (data.get("sessionId") or "").strip()
    if not session_id:
        raise ValueError("sessionId missing")
    return USSDRequest(
        session_id=session_id, service_code=data.get("serviceCode", ""),
        phone_number=normalize_kenyan_phone(data.get("phoneNumber", "")), text=data.get("text", "") or "",
    )


def verify_gateway(request) -> bool:
    secret = settings.USSD_GATEWAY_SECRET

    if not secret:
        return False

    supplied_secret = request.query_params.get("secret", "")

    return hmac.compare_digest(supplied_secret, secret)


def format_response(reply: USSDReply) -> str:
    msg = reply.message[:MAX_SCREEN_CHARS]
    return ("END " if reply.end else "CON ") + msg


def con(message): return USSDReply(message, end=False)
def end(message): return USSDReply(message, end=True)
