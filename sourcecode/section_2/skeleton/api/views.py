"""API view stubs for the Section 2 skeleton.

TODO: replace each 501 response with a real implementation.  Useful pieces:
- ``@extend_schema`` for Swagger request/response details.
- Drf serializers from api/serializers.py for validation.
- ``capture.age.completed_age`` for the age endpoint.
- ``api.finance.get_quote`` for the quote endpoint.
"""
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

TODO_MESSAGE = "TODO: implement this API endpoint."


# @extend_schema(...)
@extend_schema(exclude=True)  # Remove this once the endpoint is documented.
@api_view(["POST"])
@permission_classes([AllowAny])
def build_string(request):
    # TODO: accept {"parts": [...]} and return {"result": "..."}.
    return Response(
        {"detail": TODO_MESSAGE}, status=status.HTTP_501_NOT_IMPLEMENTED
    )


# @extend_schema(...)
@extend_schema(exclude=True)
@api_view(["POST"])
@permission_classes([AllowAny])
def age(request):
    # TODO: accept {"birth_date": "YYYY-MM-DD"}, validate it, and return age.
    return Response(
        {"detail": TODO_MESSAGE}, status=status.HTTP_501_NOT_IMPLEMENTED
    )


# @extend_schema(parameters=[...], ...)
@extend_schema(exclude=True)
@api_view(["GET"])
@permission_classes([AllowAny])
def quote(request):
    # TODO: validate ?ticker= and return finance.get_quote(ticker).
    return Response(
        {"detail": TODO_MESSAGE}, status=status.HTTP_501_NOT_IMPLEMENTED
    )
