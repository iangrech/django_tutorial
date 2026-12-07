"""Forms for account registration and price alerts."""

from decimal import Decimal

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import PriceAlert, Ticker


User = get_user_model()


class RegisterForm(UserCreationForm):
    """Create an account with a required email for alert notifications."""

    email = forms.EmailField(
        required=True,
        help_text="Price alerts and stock-price emails are sent to this address.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class PriceAlertForm(forms.ModelForm):
    """Create an alert for the signed-in user (the user is set by the view)."""

    threshold = forms.DecimalField(
        max_digits=12,
        decimal_places=4,
        min_value=Decimal("0.01"),
        help_text="Price in USD, for example 190.50.",
    )

    class Meta:
        model = PriceAlert
        fields = ("ticker", "threshold", "direction")
        widgets = {
            "ticker": forms.Select(attrs={"aria-label": "Ticker"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["ticker"].queryset = Ticker.objects.all().order_by("symbol")
