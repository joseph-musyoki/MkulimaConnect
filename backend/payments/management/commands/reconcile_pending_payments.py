from django.core.management.base import BaseCommand

from apps.payments.reconciliation import reconcile_stale_pending


class Command(BaseCommand):
    help = "Ask Daraja about PENDING payments whose callback never arrived (schedule every few minutes)."

    def add_arguments(self, parser):
        parser.add_argument("--minutes", type=int, default=3)

    def handle(self, *args, **options):
        count = reconcile_stale_pending(options["minutes"])
        self.stdout.write(self.style.SUCCESS(f"Checked {count} payment(s)."))
