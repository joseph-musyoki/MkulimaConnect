from unittest import mock

from django.test import TestCase

from apps.payments.integrations.daraja import DarajaError
from apps.payments.models import Payment
from common.testing import api_client, make_order

STK_OK = {"MerchantRequestID": "m-1", "CheckoutRequestID": "ws_CO_1", "ResponseCode": "0", "CustomerMessage": "ok"}


class InitiationTests(TestCase):
    def setUp(self):
        self.order = make_order(accept=True, quantity="10")  # 450.00

    def pay(self, user=None, order=None, **extra):
        return api_client(user or self.order.buyer).post(
            "/api/v1/payments/initiate/", {"order_id": (order or self.order).pk, **extra}, format="json")

    @mock.patch("apps.payments.services.get_daraja_client")
    def test_successful_initiation(self, client):
        client.return_value.stk_push.return_value = STK_OK
        r = self.pay(phone_number="0711222333")
        self.assertEqual(r.status_code, 201, r.content)
        p = Payment.objects.get()
        self.assertEqual((p.status, p.amount, p.phone_number), ("pending", 450, "254711222333"))
        kwargs = client.return_value.stk_push.call_args.kwargs
        self.assertEqual(kwargs["amount"], 450)  # amount comes from the order, not the client

    @mock.patch("apps.payments.services.get_daraja_client")
    def test_fractional_total_rounded_up(self, client):
        client.return_value.stk_push.return_value = STK_OK
        o = make_order(buyer=self.order.buyer, accept=True, quantity="10.5")  # 472.50
        self.pay(order=o)
        self.assertEqual(Payment.objects.get(order=o).amount, 473)

    @mock.patch("apps.payments.services.get_daraja_client")
    def test_daraja_failure_marks_failed(self, client):
        client.return_value.stk_push.side_effect = DarajaError("boom")
        self.assertEqual(self.pay().status_code, 400)
        self.assertEqual(Payment.objects.get().status, "failed")

    @mock.patch("apps.payments.services.get_daraja_client")
    def test_second_attempt_blocked_while_pending(self, client):
        client.return_value.stk_push.return_value = STK_OK
        self.pay()
        self.assertEqual(self.pay().status_code, 409)

    def test_only_buyer_of_order_and_only_awaiting_payment(self):
        from common.testing import make_user
        self.assertEqual(self.pay(user=make_user("buyer")).status_code, 404)
        pending = make_order(buyer=self.order.buyer)
        self.assertEqual(self.pay(order=pending).status_code, 400)
        self.assertEqual(api_client(self.order.farmer).post("/api/v1/payments/initiate/", {"order_id": 1}, format="json").status_code, 403)
