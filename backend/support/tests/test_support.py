from django.test import TestCase

from common.testing import api_client, make_admin, make_order, make_user


class SupportTests(TestCase):
    def test_ticket_lifecycle(self):
        user, admin = make_user("buyer"), make_admin()
        r = api_client(user).post("/api/v1/support/tickets/", {"subject": "Payment issue", "description": "Charged twice", "category": "payment"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        tid = r.data["id"]
        self.assertEqual(len(r.data["messages"]), 1)
        self.assertEqual(api_client(admin).post(f"/api/v1/support/tickets/{tid}/messages/", {"message": "Looking into it"}, format="json").status_code, 201)
        self.assertTrue(user.notifications.filter(notification_type="support").exists())
        r = api_client(admin).post(f"/api/v1/support/tickets/{tid}/status/", {"status": "resolved", "resolution_notes": "Refunded"}, format="json")
        self.assertEqual(r.data["status"], "resolved")

    def test_privacy_and_permissions(self):
        owner, other = make_user("buyer"), make_user("buyer")
        tid = api_client(owner).post("/api/v1/support/tickets/", {"subject": "s", "description": "d"}, format="json").data["id"]
        self.assertEqual(api_client(other).get(f"/api/v1/support/tickets/{tid}/").status_code, 404)
        self.assertEqual(api_client(owner).post(f"/api/v1/support/tickets/{tid}/status/", {"status": "closed"}, format="json").status_code, 403)

    def test_cannot_attach_someone_elses_order(self):
        order = make_order()
        r = api_client(make_user("buyer")).post("/api/v1/support/tickets/", {"subject": "s", "description": "d", "order": order.pk}, format="json")
        self.assertEqual(r.status_code, 403)
