
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

User = get_user_model()


class Command(BaseCommand):
    help = "Create the initial MkulimaConnect administrator."

    def handle(self, *args, **options):
        email = os.environ.get("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
        full_name = os.environ.get("BOOTSTRAP_ADMIN_NAME", "").strip()
        phone_number = os.environ.get("BOOTSTRAP_ADMIN_PHONE", "").strip()
        password = os.environ.get("BOOTSTRAP_ADMIN_PASSWORD", "")

        # Skip safely when no bootstrap variables are configured.
        if not any([email, full_name, phone_number, password]):
            self.stdout.write("No admin bootstrap requested. Skipping.")
            return

        # Require all four variables when bootstrap is requested.
        if not all([email, full_name, phone_number, password]):
            raise CommandError(
                "Some administrator environment variables are missing."
            )

        existing = User.objects.filter(email=email).first()

        if existing:
            if existing.is_superuser and existing.is_staff:
                self.stdout.write(
                    self.style.SUCCESS("Administrator already exists.")
                )
                return

            raise CommandError("This email belongs to a non-admin account.")

        if User.objects.filter(phone_number=phone_number).exists():
            raise CommandError("This phone number is already registered.")

        candidate = User(email=email, full_name=full_name)

        try:
            validate_password(password, user=candidate)
        except ValidationError as error:
            raise CommandError("; ".join(error.messages))

        User.objects.create_superuser(
            email=email,
            phone_number=phone_number,
            full_name=full_name,
            password=password,
        )

        self.stdout.write(
            self.style.SUCCESS("Administrator created successfully.")
        )
