from django.db import models


class USSDSession(models.Model):
    """Menu position of one USSD session (identified by the gateway's session id)."""

    session_id = models.CharField(max_length=100, unique=True)
    phone_number = models.CharField(max_length=12, db_index=True)
    service_code = models.CharField(max_length=30, blank=True)
    state = models.CharField(max_length=40, default="MAIN_MENU")
    data = models.JSONField(default=dict, blank=True)  # answers collected so far
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.phone_number} [{self.state}]"
