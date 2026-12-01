from decimal import Decimal

from django.test import TestCase

from common.testing import api_client, make_listing, make_paid_order, make_user


class CreateOrderTests(TestCase):
    def test_order_creation_uses_configured_delivery_charge(self):
        buyer = make_user("buyer")
        listing = make_listing(quantity_available="20", price_per_unit="45")

        response = api_client(buyer).post(
            "/api/v1/orders/",
            {
                "items": [{"listing_id": listing.id, "quantity": "2"}],
                "delivery_address": "Nairobi",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Decimal(response.data["delivery_charge"]), Decimal("0.00"))
        self.assertEqual(Decimal(response.data["total_amount"]), Decimal("90.00"))


class OrderPreparationTests(TestCase):
    def test_farmer_prepares_order_then_marks_it_ready_for_pickup(self):
        order = make_paid_order()
        client = api_client(order.farmer)

        preparing = client.post(f"/api/v1/orders/{order.pk}/process/")
        self.assertEqual(preparing.status_code, 200, preparing.data)
        self.assertEqual(preparing.data["status"], "processing")

        ready = client.post(f"/api/v1/orders/{order.pk}/ready-for-pickup/")
        self.assertEqual(ready.status_code, 200, ready.data)
        self.assertEqual(ready.data["status"], "ready_for_pickup")

    def test_another_farmer_cannot_mark_order_ready(self):
        order = make_paid_order()
        from orders import services

        services.start_processing(order, order.farmer)
        response = api_client(make_user("farmer")).post(f"/api/v1/orders/{order.pk}/ready-for-pickup/")
        self.assertEqual(response.status_code, 404)
