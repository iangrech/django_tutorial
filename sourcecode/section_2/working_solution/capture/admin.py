from django.contrib import admin

from .models import CaptureSubmission


@admin.register(CaptureSubmission)
class CaptureSubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "first_name",
        "surname",
        "country",
        "date_of_birth",
        "challenge",
        "created_at",
    )
    list_filter = ("challenge", "country")
    search_fields = ("first_name", "surname")
    readonly_fields = ("created_at", "updated_at")
