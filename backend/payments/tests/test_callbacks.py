from django.test import TestCase

from apps.payments.models import Payment, PaymentEvent
from common.testing import api_client, make_order

URL = "/api/v1/payments/callback/test-token/"


def callback(checkout_id="ws_CO_1", code=0, amount=450, receipt="RCP123XYZ"):
    body = {"MerchantRequestID": "m-1", "CheckoutRequestID": checkout_id, "ResultCode": code,
            "ResultDesc": "The service request is processed successfully." if code == 0 else "Failed"}
    if code == 0:
        body["CallbackMetadata"] = {"Item": [{"Name": "Amount", "Value": amount},
                                             {"Name": "MpesaReceiptNumber", "Value": receipt},
                                             {"Name": "PhoneNumber", "Value": 254711222333}]}
    return {"Body": {"stkCallback": body}}


class CallbackTests(TestCase):
    def setUp(self):
        self.order = make_order(accept=True, quantity="10")
        self.payment = Payment.objects.create(order=self.order, buyer=self.order.buyer, amount=450,
                                              phone_number="254711222333", status="pending", checkout_request_id="ws_CO_1")
        self.c = api_client()

    def test_success_marks_paid_and_creates_delivery_and_escrow(self):
        r = self.c.post(URL, callback(), format="json")
        self.assertEqual((r.status_code, r.data["ResultCode"]), (200, 0))
        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual((self.payment.status, self.payment.mpesa_receipt_number, self.order.status), ("successful", "RCP123XYZ", "paid"))
        self.assertTrue(hasattr(self.order, "delivery"))
        self.assertEqual(self.order.escrow.status, "payment_verified")

    def test_duplicate_callback_has_no_second_effect(self):
        self.c.post(URL, callback(), format="json")
        self.c.post(URL, callback(), format="json")
        self.assertEqual(self.order.history.filter(to_status="paid").count(), 1)
        self.assertEqual(PaymentEvent.objects.filter(event_type="callback_duplicate").count(), 1)
        self.assertEqual(self.order.buyer.notifications.filter(notification_type="payment_confirmed").count(), 1)

    def test_wrong_or_missing_token_rejected(self):
        self.assertEqual(self.c.post("/api/v1/payments/callback/wrong/", callback(), format="json").status_code, 403)
        self.assertEqual(self.c.post("/api/v1/payments/callback/", callback(), format="json").status_code, 403)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, "pending")

    def test_malformed_payload(self):
        self.assertEqual(self.c.post(URL, {"foo": "bar"}, format="json").status_code, 400)

    def test_unknown_checkout_id_ignored(self):
        r = self.c.post(URL, callback(checkout_id="nope"), format="json")
        self.assertEqual(r.status_code, 200)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, "pending")

    def test_amount_mismatch_goes_to_reconciliation(self):
        self.c.post(URL, callback(amount=1), format="json")
        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual((self.payment.status, self.order.status), ("reconciliation_pending", "awaiting_payment"))

    def test_failure_and_user_cancel(self):
        self.c.post(URL, callback(code=1032), format="json")
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, "cancelled")
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "awaiting_payment")  # buyer may retry
