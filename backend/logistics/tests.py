from django.test import TestCase

from common.exceptions import BusinessRuleError
from common.testing import make_admin, make_paid_order, make_user
from common.constants import ROLE_TRANSPORTER
from logistics import services
from logistics.models import Delivery
from orders import services as order_services


class PickupReadinessTests(TestCase):
    def test_transporter_cannot_pick_up_until_farmer_marks_order_ready(self):
        order = make_paid_order()
        delivery = Delivery.objects.get(order=order)
        admin = make_admin()
        transporter = make_user(ROLE_TRANSPORTER)
        services.assign_transporter(delivery, transporter, admin)
        services.accept_assignment(delivery, transporter)

        with self.assertRaisesMessage(BusinessRuleError, "not marked this order as ready for pickup"):
            services.update_status(delivery, transporter, Delivery.Status.PICKUP_CONFIRMED)

        order_services.start_processing(order, order.farmer)
        order_services.mark_ready_for_pickup(order, order.farmer)
        updated = services.update_status(delivery, transporter, Delivery.Status.PICKUP_CONFIRMED)
        self.assertEqual(updated.status, Delivery.Status.PICKUP_CONFIRMED)
