"""Forms for region, time-zone and language preferences."""
from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from .models import LocalePreference


class LocalePreferenceForm(forms.ModelForm):
    language = forms.ChoiceField(
        label=_("Language"),
        choices=settings.LANGUAGES,
    )

    class Meta:
        model = LocalePreference
        fields = ("region", "time_zone")
        labels = {
            "region": _("Region"),
            "time_zone": _("Time zone"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-input"
