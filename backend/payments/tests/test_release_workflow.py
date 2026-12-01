from django.test import TestCase

from apps.orders import services as orders
from apps.payments import services
from common.exceptions import BusinessRuleError
from common.testing import api_client, make_admin, make_paid_order


class EscrowWorkflowTests(TestCase):
    def test_release_only_after_delivery_then_completes_order(self):
        order = make_paid_order()
        admin = make_admin()
        with self.assertRaises(BusinessRuleError):
            services.record_release(order=order, admin=admin, release_reference="B2C1")
        orders.start_processing(order, order.farmer)
        orders.mark_ready_for_pickup(order, order.farmer)
        orders.mark_dispatched(order)
        orders.mark_delivered(order)
        services.mark_delivery_confirmed(order)
        r = api_client(admin).post(f"/api/v1/payments/escrow/{order.pk}/record-release/", {"release_reference": "B2C1"}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertIn("does NOT hold", r.data["disclaimer"])
        order.refresh_from_db()
        self.assertEqual(order.status, "completed")

    def test_non_admin_cannot_record_release(self):
        order = make_paid_order()
        r = api_client(order.farmer).post(f"/api/v1/payments/escrow/{order.pk}/record-release/", {"release_reference": "x"}, format="json")
        self.assertEqual(r.status_code, 403)
