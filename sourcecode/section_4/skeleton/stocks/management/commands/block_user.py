"""Skeleton block command.

TODO: look up <username>, set is_active=False, and print a confirmation.
"""

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "TODO: block a user by username."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        raise CommandError("TODO: implement block_user")
