# Locale catalogue — TODO

Create the Italian catalogue for this project:

```bash
python manage.py makemessages -l it --no-wrap
# fill in the msgstr entries in locale/it/LC_MESSAGES/django.po
python manage.py compilemessages
```

The settings already declare `it` in `LANGUAGES` and add this `locale/` folder
to `LOCALE_PATHS`. The `/it/` URLs exist, but until you add translations they
fall back to English.
