"""Request and response serializers for the DjangoFinSim API."""
import math

from django.utils import timezone
from rest_framework import serializers


class BuildStringRequestSerializer(serializers.Serializer):
    """Validate the JSON body for POST /api/build-string/."""

    parts = serializers.ListField(
        child=serializers.JSONField(),
        allow_empty=False,
        help_text="Non-empty list containing only strings and JSON numbers.",
    )

    def validate_parts(self, parts):
        for part in parts:
            # bool is a subclass of int in Python, but JSON true/false are not
            # numbers, so reject them explicitly.
            if isinstance(part, bool) or not isinstance(part, (str, int, float)):
                raise serializers.ValidationError(
                    "Each part must be a string or a number."
                )
            if isinstance(part, float) and not math.isfinite(part):
                raise serializers.ValidationError(
                    "Numbers must be finite (not NaN or infinity)."
                )
        return parts


class BuildStringResponseSerializer(serializers.Serializer):
    result = serializers.CharField()


class AgeRequestSerializer(serializers.Serializer):
    birth_date = serializers.DateField(
        help_text="Birth date in YYYY-MM-DD format."
    )

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError(
                "Birth date cannot be in the future."
            )
        return value


class AgeResponseSerializer(serializers.Serializer):
    age = serializers.CharField(
        help_text='Completed age, for example "36 yrs and 5 months".'
    )


class QuoteResponseSerializer(serializers.Serializer):
    ticker = serializers.CharField()
    price = serializers.FloatField()
    currency = serializers.CharField()
    as_of = serializers.CharField()
    source = serializers.CharField(
        help_text=(
            "Either 'Yahoo Finance' or a clearly labelled demo-data source."
        )
    )


class QuoteQuerySerializer(serializers.Serializer):
    """Validate the ticker query parameter shared by the API and quote page."""

    ticker = serializers.RegexField(
        regex=r"^[A-Za-z0-9.^=-]{1,20}$",
        max_length=20,
        help_text="A ticker such as AAPL, BRK-B or ^GSPC.",
    )
