from unittest import mock

from django.test import TestCase

from apps.payments import reconciliation
from apps.payments.integrations.daraja import DarajaError
from apps.payments.models import Payment
from common.testing import api_client, make_admin, make_order, make_user


class ReconciliationTests(TestCase):
    def setUp(self):
        self.order = make_order(accept=True, quantity="10")
        self.payment = Payment.objects.create(order=self.order, buyer=self.order.buyer, amount=450, phone_number="254711222333",
                                              status="reconciliation_pending", checkout_request_id="ws_CO_9")

    @mock.patch("apps.payments.reconciliation.get_daraja_client")
    def test_query_success_settles_payment(self, client):
        client.return_value.stk_query.return_value = {"ResultCode": "0", "ResultDesc": "ok"}
        reconciliation.reconcile_payment(self.payment)
        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual((self.payment.status, self.order.status), ("successful", "paid"))

    @mock.patch("apps.payments.reconciliation.get_daraja_client")
    def test_query_failure_marks_failed(self, client):
        client.return_value.stk_query.return_value = {"ResultCode": "1", "ResultDesc": "insufficient funds"}
        reconciliation.reconcile_payment(self.payment)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, "failed")

    @mock.patch("apps.payments.reconciliation.get_daraja_client")
    def test_still_processing_leaves_payment_alone(self, client):
        client.return_value.stk_query.side_effect = DarajaError("x", 500, {"errorCode": "500.001.1001"})
        reconciliation.reconcile_payment(self.payment)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, "reconciliation_pending")

    def test_admin_listing_is_admin_only(self):
        self.assertEqual(api_client(make_user("buyer")).get("/api/v1/payments/reconciliation/").status_code, 403)
        self.assertEqual(api_client(make_admin()).get("/api/v1/payments/reconciliation/").data["count"], 1)
