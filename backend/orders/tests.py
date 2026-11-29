from decimal import Decimal

from django.test import TestCase

from common.testing import api_client, make_listing, make_user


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
