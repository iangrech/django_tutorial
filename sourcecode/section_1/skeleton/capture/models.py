"""Models for the skeleton.

TODO: decide whether completed captures should be recorded here.  The working
solution uses this model as an admin-friendly audit log; it is not involved in
carrying values between pages.
"""
from django.db import models

from .constants import COUNTRY_CHOICES


class CaptureSubmission(models.Model):
    CHALLENGE_ONE = "challenge1"
    CHALLENGE_TWO = "challenge2"
    CHALLENGE_CHOICES = [
        (CHALLENGE_ONE, "Challenge 1 - hidden fields"),
        (CHALLENGE_TWO, "Challenge 2 - session"),
    ]

    first_name = models.CharField(max_length=80)
    surname = models.CharField(max_length=80)
    country = models.CharField(max_length=80, choices=COUNTRY_CHOICES)
    date_of_birth = models.DateField()
    challenge = models.CharField(max_length=20, choices=CHALLENGE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.surname}"
