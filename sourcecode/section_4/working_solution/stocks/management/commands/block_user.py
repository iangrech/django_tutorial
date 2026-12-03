"""Block and unblock user accounts from the command line.

A person with shell access is already trusted; the web page and admin actions
enforce staff permissions for browser-based access.
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

User = get_user_model()


class Command(BaseCommand):
    help = "Block a user by setting is_active=False."

    def add_arguments(self, parser):
        parser.add_argument("username", help="Username to block.")

    def handle(self, *args, **options):
        username = options["username"]
        try:
            user = User.objects.get(username__iexact=username)
        except User.DoesNotExist as exc:
            raise CommandError(f"No user named {username!r}.") from exc

        if not user.is_active:
            self.stdout.write(self.style.WARNING(f"{user.username} is already blocked."))
            return
        user.is_active = False
        user.save(update_fields=["is_active"])
        self.stdout.write(self.style.SUCCESS(f"Blocked {user.username}."))
