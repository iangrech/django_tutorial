"""Forms for the capture challenges and the server-rendered quote page.

Challenge 1 forms include the earlier answers as hidden fields.  Challenge 2
forms only collect the field for the current step because the earlier answers
are read from the session.
"""
import re

from django import forms
from django.utils import timezone

from .constants import COUNTRY_CHOICES

# Shared by the quote page and the API (the API has its own serializer).
TICKER_RE = re.compile(r"^[A-Za-z0-9.^=-]{1,20}$")

TEXT_ATTRS = {"autocomplete": "off"}


class NameForm(forms.Form):
    first_name = forms.CharField(
        max_length=80,
        label="First name",
        widget=forms.TextInput(
            attrs={**TEXT_ATTRS, "placeholder": "Ada", "autofocus": True}
        ),
    )


class SurnameForm(forms.Form):
    """The second step carries the first name in a hidden input."""

    first_name = forms.CharField(max_length=80, widget=forms.HiddenInput)
    surname = forms.CharField(
        max_length=80,
        label="Surname",
        widget=forms.TextInput(
            attrs={**TEXT_ATTRS, "placeholder": "Lovelace", "autofocus": True}
        ),
    )


class CountryForm(forms.Form):
    """The third step carries both earlier answers in hidden inputs."""

    first_name = forms.CharField(max_length=80, widget=forms.HiddenInput)
    surname = forms.CharField(max_length=80, widget=forms.HiddenInput)
    country = forms.ChoiceField(
        label="Country",
        choices=COUNTRY_CHOICES,
        widget=forms.Select(attrs={"autofocus": True}),
    )


class DateOfBirthForm(forms.Form):
    """The final capture step, including every value needed for the result."""

    first_name = forms.CharField(max_length=80, widget=forms.HiddenInput)
    surname = forms.CharField(max_length=80, widget=forms.HiddenInput)
    country = forms.CharField(max_length=80, widget=forms.HiddenInput)
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date", "autofocus": True}),
        help_text="Use the date picker or type YYYY-MM-DD.",
    )

    def clean_date_of_birth(self):
        value = self.cleaned_data["date_of_birth"]
        if value > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return value


# ---------------------------------------------------------------------------
# Challenge 2 forms: one visible field per page, values come from the session.
# ---------------------------------------------------------------------------


class SessionNameForm(forms.Form):
    first_name = forms.CharField(
        max_length=80,
        label="First name",
        widget=forms.TextInput(
            attrs={**TEXT_ATTRS, "placeholder": "Ada", "autofocus": True}
        ),
    )


class SessionSurnameForm(forms.Form):
    surname = forms.CharField(
        max_length=80,
        label="Surname",
        widget=forms.TextInput(
            attrs={**TEXT_ATTRS, "placeholder": "Lovelace", "autofocus": True}
        ),
    )


class SessionCountryForm(forms.Form):
    country = forms.ChoiceField(
        label="Country",
        choices=COUNTRY_CHOICES,
        widget=forms.Select(attrs={"autofocus": True}),
    )


class SessionDateOfBirthForm(forms.Form):
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date", "autofocus": True}),
        help_text="Use the date picker or type YYYY-MM-DD.",
    )

    def clean_date_of_birth(self):
        value = self.cleaned_data["date_of_birth"]
        if value > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return value


class TickerForm(forms.Form):
    """Server-side validation for the Challenge 3 quote page."""

    ticker = forms.CharField(
        max_length=20,
        label="Ticker symbol",
        widget=forms.TextInput(
            attrs={
                "placeholder": "AAPL",
                "autocomplete": "off",
                "autocapitalize": "characters",
                "spellcheck": "false",
                "autofocus": True,
            }
        ),
    )

    def clean_ticker(self):
        ticker = self.cleaned_data["ticker"].strip().upper()
        if not TICKER_RE.fullmatch(ticker):
            raise forms.ValidationError(
                "Use 1-20 letters, numbers, dots, carets, equals signs or hyphens."
            )
        return ticker
