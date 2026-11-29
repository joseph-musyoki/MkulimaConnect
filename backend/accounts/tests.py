from django.test import TestCase

from common.testing import api_client, make_admin, make_user


class AdminTransporterListTests(TestCase):
    def test_admin_can_list_transporters_for_assignment(self):
        transporter = make_user(
            "transporter",
            full_name="Test Transporter",
            profile_data={"company_name": "Test Transport"},
        )

        response = api_client(make_admin()).get("/api/v1/auth/transporters/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            [{"id": transporter.id, "full_name": "Test Transporter", "company_name": "Test Transport"}],
        )

    def test_non_admin_cannot_list_transporters(self):
        response = api_client(make_user("buyer")).get("/api/v1/auth/transporters/")

        self.assertEqual(response.status_code, 403)
