from django.contrib import admin

from .models import CaptureSubmission


@admin.register(CaptureSubmission)
class CaptureSubmissionAdmin(admin.ModelAdmin):
    list_display = ("first_name", "surname", "country", "challenge", "created_at")
    list_filter = ("challenge", "country")
    search_fields = ("first_name", "surname")
