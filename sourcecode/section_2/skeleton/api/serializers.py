"""Serializers for the Section 2 skeleton.

TODO: implement request validation and response documentation here.

Suggested serializers:
- BuildStringRequestSerializer: a non-empty list of strings/numbers.
- BuildStringResponseSerializer: {"result": "..."}.
- AgeRequestSerializer: an ISO birth date that is not in the future.
- AgeResponseSerializer: {"age": "YY yrs and MM months"}.
- QuoteResponseSerializer: ticker, price, currency, as_of, source.
- QuoteQuerySerializer: a safe ticker such as AAPL or BRK-B.
"""
from rest_framework import serializers


class BuildStringRequestSerializer(serializers.Serializer):
    # TODO: add a non-empty `parts` field and validate every value.
    pass


class BuildStringResponseSerializer(serializers.Serializer):
    # TODO: add the result CharField.
    pass


class AgeRequestSerializer(serializers.Serializer):
    # TODO: add birth_date and reject future dates.
    pass


class AgeResponseSerializer(serializers.Serializer):
    # TODO: add the age CharField.
    pass


class QuoteResponseSerializer(serializers.Serializer):
    # TODO: document ticker, price, currency, as_of and source.
    pass


class QuoteQuerySerializer(serializers.Serializer):
    # TODO: validate the ticker query parameter.
    pass
