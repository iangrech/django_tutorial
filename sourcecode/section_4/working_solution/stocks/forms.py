"""Forms for registration and the staff-only account-blocking page."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class RegistrationForm(UserCreationForm):
    """Django's UserCreationForm plus an optional email address.

    Password validation (length, common passwords, numeric-only, similarity to
    the username) is performed by Django's validators configured in settings.
    """

    email = forms.EmailField(required=False, help_text="Optional; used for contact only.")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"class": "form-input", "autocomplete": "username"}
        )
        self.fields["email"].widget.attrs.update(
            {"class": "form-input", "autocomplete": "email"}
        )
        self.fields["password1"].widget.attrs.update(
            {"class": "form-input", "autocomplete": "new-password"}
        )
        self.fields["password2"].widget.attrs.update(
            {"class": "form-input", "autocomplete": "new-password"}
        )


class BlockUserForm(forms.Form):
    """Look up an existing username; the view decides block vs unblock."""

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "form-input",
                "placeholder": "e.g. ada",
                "autocomplete": "off",
            }
        ),
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if not User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("No user with that username exists.")
        return username
