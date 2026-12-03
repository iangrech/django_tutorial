"""Function-based DRF views for the tutorial API.

Every endpoint is deliberately small and stateless.  Validation errors are
returned as HTTP 400 JSON so the JavaScript wizard can display them.
"""
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from capture.age import completed_age

from .finance import get_quote
from .serializers import (
    AgeRequestSerializer,
    AgeResponseSerializer,
    BuildStringRequestSerializer,
    BuildStringResponseSerializer,
    QuoteQuerySerializer,
    QuoteResponseSerializer,
)


@extend_schema(
    tags=["Utilities"],
    summary="Join a list of strings and numbers with single spaces",
    request=BuildStringRequestSerializer,
    responses={200: BuildStringResponseSerializer},
)
@api_view(["POST"])
@permission_classes([AllowAny])
def build_string(request):
    """POST /api/build-string/ -> {"result": "Hello world 42 3.5"}."""
    serializer = BuildStringRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    result = " ".join(str(part) for part in serializer.validated_data["parts"])
    return Response({"result": result})


@extend_schema(
    tags=["Utilities"],
    summary="Calculate exact completed age in years and months",
    request=AgeRequestSerializer,
    responses={200: AgeResponseSerializer},
)
@api_view(["POST"])
@permission_classes([AllowAny])
def age(request):
    """POST /api/age/ -> {"age": "36 yrs and 5 months"}."""
    serializer = AgeRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    age_value = completed_age(serializer.validated_data["birth_date"])
    return Response({"age": f"{age_value.years} yrs and {age_value.months} months"})


@extend_schema(
    tags=["Market data"],
    summary="Get a current quote, with a labelled demo fallback",
    parameters=[
        OpenApiParameter(
            name="ticker",
            type=str,
            location=OpenApiParameter.QUERY,
            required=True,
            description="A ticker such as AAPL, BRK-B or ^GSPC.",
        )
    ],
    responses={200: QuoteResponseSerializer},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def quote(request):
    """GET /api/quote/?ticker=AAPL."""
    query = QuoteQuerySerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    ticker = query.validated_data["ticker"].upper()
    result = get_quote(ticker)
    return Response(result, status=status.HTTP_200_OK)
