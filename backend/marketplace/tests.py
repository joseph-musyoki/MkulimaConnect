from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from common.constants import ROLE_FARMER
from common.testing import api_client, make_listing, make_user


class ListingAvailabilityTests(TestCase):
    def test_relisting_makes_a_future_listing_available_now(self):
        farmer = make_user(ROLE_FARMER)
        listing = make_listing(
            farmer=farmer,
            available_from=timezone.localdate() + timedelta(days=7),
            quantity_available=Decimal("100"),
        )

        response = api_client(farmer).post(
            f"/api/v1/marketplace/listings/{listing.id}/mark-available/"
        )

        self.assertEqual(response.status_code, 200)
        listing.refresh_from_db()
        self.assertFalse(listing.manually_unavailable)
        self.assertEqual(listing.available_from, timezone.localdate())
        self.assertEqual(listing.status, "available")

    def test_relisting_clears_an_expired_date(self):
        farmer = make_user(ROLE_FARMER)
        listing = make_listing(
            farmer=farmer,
            expires_on=timezone.localdate() - timedelta(days=1),
        )

        response = api_client(farmer).post(
            f"/api/v1/marketplace/listings/{listing.id}/mark-available/"
        )

        self.assertEqual(response.status_code, 200)
        listing.refresh_from_db()
        self.assertIsNone(listing.expires_on)
        self.assertEqual(listing.status, "available")


class MarketplaceListingPaginationTests(TestCase):
    def test_listing_endpoint_returns_paginated_results(self):
        listing = make_listing()

        response = api_client().get("/api/v1/marketplace/listings/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], listing.id)

    def test_listing_endpoint_honors_page_size_query_parameter(self):
        make_listing(name="Tomatoes")
        make_listing(name="Potatoes")

        response = api_client().get("/api/v1/marketplace/listings/?page_size=1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)
