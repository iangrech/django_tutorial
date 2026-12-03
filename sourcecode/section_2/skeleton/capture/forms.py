"""Form stubs.

TODO: complete the forms as you follow the section.

Challenge 1 hint:
    SurnameForm, CountryForm and DateOfBirthForm must include the earlier
    answers as hidden fields (forms.HiddenInput) so ordinary POST forms can
    carry them forward without a session.

Challenge 2 hint:
    The session forms collect only the current field.  Their initial values
    should come from request.session in the views.
"""
from django import forms

from .constants import COUNTRY_CHOICES


class NameForm(forms.Form):
    first_name = forms.CharField(
        max_length=80,
        label="First name",
        widget=forms.TextInput(attrs={"placeholder": "Ada"}),
    )


class SurnameForm(forms.Form):
    # TODO: add a hidden first_name field to carry step 1 forward.
    surname = forms.CharField(
        max_length=80,
        label="Surname",
        widget=forms.TextInput(attrs={"placeholder": "Lovelace"}),
    )


class CountryForm(forms.Form):
    # TODO: add hidden first_name and surname fields.
    country = forms.ChoiceField(label="Country", choices=COUNTRY_CHOICES)


class DateOfBirthForm(forms.Form):
    # TODO: add hidden fields for all three earlier answers.
    # TODO: reject dates in the future in clean_date_of_birth().
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date"}),
    )


class SessionNameForm(forms.Form):
    first_name = forms.CharField(max_length=80, label="First name")


class SessionSurnameForm(forms.Form):
    surname = forms.CharField(max_length=80, label="Surname")


class SessionCountryForm(forms.Form):
    country = forms.ChoiceField(label="Country", choices=COUNTRY_CHOICES)


class SessionDateOfBirthForm(forms.Form):
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date"}),
    )


class TickerForm(forms.Form):
    # TODO: validate and normalise a ticker for the /quote/ page.
    ticker = forms.CharField(max_length=20, label="Ticker symbol")
