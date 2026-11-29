from django.test import TestCase

from common.testing import api_client, make_paid_order, make_user


class PaymentStatusTests(TestCase):
    def setUp(self):
        self.order = make_paid_order()

    def test_buyer_sees_order_payment_status_and_records(self):
        c = api_client(self.order.buyer)
        r = c.get(f"/api/v1/payments/order/{self.order.pk}/")
        self.assertEqual(r.data["payment"]["status"], "successful")
        self.assertEqual(c.get("/api/v1/payments/my-payments/").data["count"], 1)

    def test_stranger_cannot_see(self):
        c = api_client(make_user("buyer"))
        self.assertEqual(c.get(f"/api/v1/payments/order/{self.order.pk}/").status_code, 404)
        pid = self.order.payments.first().pk
        self.assertEqual(c.get(f"/api/v1/payments/{pid}/").status_code, 404)

    def test_unique_successful_payment_per_order(self):
        from django.db import IntegrityError, transaction
        from apps.payments.models import Payment
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.create(order=self.order, buyer=self.order.buyer, amount=1, phone_number="254700000000", status="successful")
