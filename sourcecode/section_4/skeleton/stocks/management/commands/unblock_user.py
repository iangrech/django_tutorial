"""Skeleton unblock command.

TODO: look up <username>, set is_active=True, and print a confirmation.
"""

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "TODO: unblock a user by username."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        raise CommandError("TODO: implement unblock_user")
