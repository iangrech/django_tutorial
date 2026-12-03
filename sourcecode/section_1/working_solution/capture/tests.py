"""Tests for Section 1: age maths, no-cache restart and session prefill."""
from datetime import date

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .age import age_sentence, completed_age
from .models import CaptureSubmission


class CompletedAgeTests(SimpleTestCase):
    def test_one_day_before_birthday_is_not_a_completed_year(self):
        age = completed_age(date(2000, 5, 15), date(2024, 5, 14))
        self.assertEqual((age.years, age.months), (23, 11))

    def test_exact_birthday_completes_a_year(self):
        age = completed_age(date(2000, 5, 15), date(2024, 5, 15))
        self.assertEqual((age.years, age.months), (24, 0))

    def test_completed_months_within_a_year(self):
        age = completed_age(date(2000, 1, 10), date(2024, 4, 9))
        self.assertEqual((age.years, age.months), (24, 2))

    def test_month_end_is_clamped(self):
        # One calendar month after 31 January is the last day of February.
        age = completed_age(date(2023, 1, 31), date(2023, 2, 28))
        self.assertEqual((age.years, age.months), (0, 1))

    def test_leap_day_birthday_is_clamped(self):
        age = completed_age(date(2000, 2, 29), date(2021, 2, 28))
        self.assertEqual((age.years, age.months), (21, 0))

    def test_birth_date_in_future_is_rejected(self):
        with self.assertRaises(ValueError):
            completed_age(date(2024, 1, 2), date(2024, 1, 1))

    def test_sentence_is_exact(self):
        sentence = age_sentence(
            "Ada",
            "Lovelace",
            "United Kingdom",
            date(2000, 1, 15),
            date(2024, 3, 14),
        )
        self.assertEqual(
            sentence,
            "Ada Lovelace from United Kingdom is 24 yrs and 1 months old.",
        )


class NoCacheChallengeTests(TestCase):
    def test_home_links_both_challenges(self):
        response = self.client.get(reverse("capture:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("capture:challenge1_name"))
        self.assertContains(response, reverse("capture:challenge2_name"))

    def test_every_later_step_restarts_on_get(self):
        for url_name in (
            "capture:challenge1_surname",
            "capture:challenge1_country",
            "capture:challenge1_dob",
            "capture:challenge1_result",
        ):
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertRedirects(
                    response, reverse("capture:challenge1_name")
                )

    def test_full_flow_carries_hidden_fields_and_renders_exact_sentence(self):
        response = self.client.get(reverse("capture:challenge1_name"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="first_name"')

        response = self.client.post(
            reverse("capture:challenge1_surname"),
            {"first_name": "Ada"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="first_name"')
        self.assertContains(response, 'value="Ada"')
        self.assertContains(response, 'name="surname"')

        response = self.client.post(
            reverse("capture:challenge1_country"),
            {"first_name": "Ada", "surname": "Lovelace"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="surname"')
        self.assertContains(response, 'value="Lovelace"')
        self.assertContains(response, 'name="country"')

        response = self.client.post(
            reverse("capture:challenge1_dob"),
            {
                "first_name": "Ada",
                "surname": "Lovelace",
                "country": "United Kingdom",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="country"')
        self.assertContains(response, 'value="United Kingdom"')
        self.assertContains(response, 'name="date_of_birth"')

        response = self.client.post(
            reverse("capture:challenge1_result"),
            {
                "first_name": "Ada",
                "surname": "Lovelace",
                "country": "United Kingdom",
                "date_of_birth": "2000-01-15",
            },
        )
        self.assertEqual(response.status_code, 200)
        expected = age_sentence(
            "Ada", "Lovelace", "United Kingdom", date(2000, 1, 15)
        )
        self.assertContains(response, expected)
        self.assertEqual(CaptureSubmission.objects.count(), 1)

        # The no-cache challenge must not have created a session cookie.
        self.assertNotIn(settings.SESSION_COOKIE_NAME, self.client.cookies)

    def test_missing_hidden_values_sends_visitor_back_to_start(self):
        response = self.client.post(
            reverse("capture:challenge1_surname"), {"first_name": ""}
        )
        self.assertRedirects(response, reverse("capture:challenge1_name"))

    def test_future_date_rerenders_date_step_with_an_error(self):
        response = self.client.post(
            reverse("capture:challenge1_result"),
            {
                "first_name": "Ada",
                "surname": "Lovelace",
                "country": "United Kingdom",
                "date_of_birth": "2999-01-01",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertContains(
            response,
            "Date of birth cannot be in the future.",
            status_code=400,
        )
        self.assertEqual(CaptureSubmission.objects.count(), 0)


class SessionChallengeTests(TestCase):
    def _complete_capture(self):
        response = self.client.post(
            reverse("capture:challenge2_name"), {"first_name": "Grace"}
        )
        self.assertRedirects(
            response, reverse("capture:challenge2_surname")
        )
        response = self.client.post(
            reverse("capture:challenge2_surname"), {"surname": "Hopper"}
        )
        self.assertRedirects(
            response, reverse("capture:challenge2_country")
        )
        response = self.client.post(
            reverse("capture:challenge2_country"),
            {"country": "United States"},
        )
        self.assertRedirects(response, reverse("capture:challenge2_dob"))
        response = self.client.post(
            reverse("capture:challenge2_dob"),
            {"date_of_birth": "1906-12-09"},
        )
        self.assertRedirects(response, reverse("capture:challenge2_result"))
        return response

    def test_incomplete_steps_redirect_to_the_earliest_step(self):
        for url_name in (
            "capture:challenge2_surname",
            "capture:challenge2_country",
            "capture:challenge2_dob",
            "capture:challenge2_result",
        ):
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertRedirects(
                    response, reverse("capture:challenge2_name")
                )

    def test_result_and_prefill_on_every_step(self):
        self._complete_capture()
        expected = age_sentence(
            "Grace", "Hopper", "United States", date(1906, 12, 9)
        )
        response = self.client.get(reverse("capture:challenge2_result"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, expected)

        response = self.client.get(reverse("capture:challenge2_name"))
        self.assertContains(response, 'value="Grace"')

        response = self.client.get(reverse("capture:challenge2_surname"))
        self.assertContains(response, 'value="Hopper"')

        response = self.client.get(reverse("capture:challenge2_country"))
        self.assertContains(
            response, '<option value="United States" selected>'
        )

        response = self.client.get(reverse("capture:challenge2_dob"))
        self.assertContains(response, 'value="1906-12-09"')

    def test_updating_an_answer_updates_the_result(self):
        self._complete_capture()
        response = self.client.post(
            reverse("capture:challenge2_surname"), {"surname": "Murray"}
        )
        self.assertRedirects(
            response, reverse("capture:challenge2_country")
        )
        response = self.client.get(reverse("capture:challenge2_result"))
        expected = age_sentence(
            "Grace", "Murray", "United States", date(1906, 12, 9)
        )
        self.assertContains(response, expected)
        self.assertEqual(CaptureSubmission.objects.count(), 1)
        self.assertEqual(
            CaptureSubmission.objects.get().surname,
            "Murray",
        )

    def test_future_date_is_rejected_without_saving(self):
        self.client.post(
            reverse("capture:challenge2_name"), {"first_name": "Grace"}
        )
        self.client.post(
            reverse("capture:challenge2_surname"), {"surname": "Hopper"}
        )
        self.client.post(
            reverse("capture:challenge2_country"),
            {"country": "United States"},
        )
        response = self.client.post(
            reverse("capture:challenge2_dob"),
            {"date_of_birth": "2999-01-01"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, "Date of birth cannot be in the future."
        )
        self.assertNotIn("capture2_dob", self.client.session)

    def test_reset_clears_session_and_starts_over(self):
        self._complete_capture()
        response = self.client.post(reverse("capture:challenge2_reset"))
        self.assertRedirects(
            response, reverse("capture:challenge2_name")
        )
        self.assertNotIn("capture2_first_name", self.client.session)
        response = self.client.get(reverse("capture:challenge2_result"))
        self.assertRedirects(
            response, reverse("capture:challenge2_name")
        )
