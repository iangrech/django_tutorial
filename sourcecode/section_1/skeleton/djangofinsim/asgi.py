"""ASGI entry point for the skeleton."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "djangofinsim.settings")

application = get_asgi_application()
