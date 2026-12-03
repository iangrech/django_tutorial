"""WSGI entry point for the skeleton."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "djangofinsim.settings")

application = get_wsgi_application()
