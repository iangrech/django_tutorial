"""Reactivate a blocked user account."""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

User = get_user_model()


class Command(BaseCommand):
    help = "Unblock a user by setting is_active=True."

    def add_arguments(self, parser):
        parser.add_argument("username", help="Username to unblock.")

    def handle(self, *args, **options):
        username = options["username"]
        try:
            user = User.objects.get(username__iexact=username)
        except User.DoesNotExist as exc:
            raise CommandError(f"No user named {username!r}.") from exc

        if user.is_active:
            self.stdout.write(self.style.WARNING(f"{user.username} is already active."))
            return
        user.is_active = True
        user.save(update_fields=["is_active"])
        self.stdout.write(self.style.SUCCESS(f"Unblocked {user.username}."))
