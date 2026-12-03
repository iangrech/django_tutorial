"""Function-based views for the two Section 1 challenges.

Challenge 1 never reads or writes session data.  Each POST contains the values
from the previous pages as hidden fields.  Challenge 2 stores the same values in
the signed session cookie, which lets a visitor revisit and edit any step.
"""
from datetime import date

from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from api.finance import get_quote

from .age import age_sentence
from .constants import COUNTRY_CHOICES
from .forms import (
    CountryForm,
    DateOfBirthForm,
    NameForm,
    SessionCountryForm,
    SessionDateOfBirthForm,
    SessionNameForm,
    SessionSurnameForm,
    SurnameForm,
    TickerForm,
)
from .models import CaptureSubmission

STEP_LABELS = ["Name", "Surname", "Country", "Date of birth"]

# Namespaced session keys keep this exercise's state separate from anything
# else that might live in the session in a larger site.
SESSION_FIRST_NAME = "capture2_first_name"
SESSION_SURNAME = "capture2_surname"
SESSION_COUNTRY = "capture2_country"
SESSION_DOB = "capture2_dob"
SESSION_RECORD_ID = "capture2_record_id"


def home(request):
    """Landing page linking to both challenges."""
    return render(request, "capture/home.html")


# ---------------------------------------------------------------------------
# Small rendering helpers
# ---------------------------------------------------------------------------


def _step_context(
    *,
    challenge_number,
    title,
    prompt,
    form,
    field_name,
    step_number,
    form_action,
    submit_label,
    back_url=None,
):
    """Build the shared context used by the one-field-per-page template."""
    return {
        "challenge_number": challenge_number,
        "challenge_title": (
            "No cache: hidden fields"
            if challenge_number == 1
            else "Session: remember and prefill"
        ),
        "title": title,
        "prompt": prompt,
        "form": form,
        "field": form[field_name],
        "step_number": step_number,
        "step_labels": STEP_LABELS,
        "form_action": form_action,
        "submit_label": submit_label,
        "back_url": back_url,
    }


def _save_submission(*, first_name, surname, country, date_of_birth, challenge):
    return CaptureSubmission.objects.create(
        first_name=first_name,
        surname=surname,
        country=country,
        date_of_birth=date_of_birth,
        challenge=challenge,
    )


# ---------------------------------------------------------------------------
# Challenge 1: no session/cache, ordinary POST forms with hidden inputs
# ---------------------------------------------------------------------------


def challenge1_name(request):
    """Step 1: collect the first name and post straight to the next step."""
    form = NameForm()
    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=1,
            title="What is your first name?",
            prompt=(
                "This page uses only normal HTML forms. The next page receives "
                "your answer in a hidden input, not in the session."
            ),
            form=form,
            field_name="first_name",
            step_number=1,
            form_action=reverse("capture:challenge1_surname"),
            submit_label="Continue to surname",
        ),
    )


def challenge1_surname(request):
    """Step 2: only reached by POST; a GET starts the journey over."""
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    name_form = NameForm(request.POST)
    if not name_form.is_valid():
        return redirect("capture:challenge1_name")

    form = SurnameForm(initial={"first_name": name_form.cleaned_data["first_name"]})
    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=1,
            title="And your surname?",
            prompt="Your first name is carried in the hidden input below.",
            form=form,
            field_name="surname",
            step_number=2,
            form_action=reverse("capture:challenge1_country"),
            submit_label="Continue to country",
        ),
    )


def challenge1_country(request):
    """Step 3: validate the two carried-forward hidden values, then render."""
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    surname_form = SurnameForm(request.POST)
    if not surname_form.is_valid():
        return redirect("capture:challenge1_name")

    form = CountryForm(
        initial={
            "first_name": surname_form.cleaned_data["first_name"],
            "surname": surname_form.cleaned_data["surname"],
        }
    )
    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=1,
            title="Where are you from?",
            prompt="Both earlier answers travel with this form as hidden inputs.",
            form=form,
            field_name="country",
            step_number=3,
            form_action=reverse("capture:challenge1_dob"),
            submit_label="Continue to date of birth",
        ),
    )


def challenge1_dob(request):
    """Step 4: validate the country step's hidden values, then render the date."""
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    country_form = CountryForm(request.POST)
    if not country_form.is_valid():
        return redirect("capture:challenge1_name")

    form = DateOfBirthForm(
        initial={
            "first_name": country_form.cleaned_data["first_name"],
            "surname": country_form.cleaned_data["surname"],
            "country": country_form.cleaned_data["country"],
        }
    )
    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=1,
            title="When were you born?",
            prompt=(
                "All three earlier answers are now in hidden inputs. The result "
                "page calculates your exact completed age on the server."
            ),
            form=form,
            field_name="date_of_birth",
            step_number=4,
            form_action=reverse("capture:challenge1_result"),
            submit_label="Show my result",
        ),
    )


def challenge1_result(request):
    """Final step: validate every hidden field and render the sentence."""
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    form = DateOfBirthForm(request.POST)
    if not form.is_valid():
        # Re-render the date step at this URL so the visitor can see exactly
        # which input needs attention.  A GET on /result/ still starts over.
        return render(
            request,
            "capture/step_form.html",
            _step_context(
                challenge_number=1,
                title="Check your date of birth",
                prompt="Please correct the highlighted field.",
                form=form,
                field_name="date_of_birth",
                step_number=4,
                form_action=reverse("capture:challenge1_result"),
                submit_label="Try again",
            ),
            status=400,
        )

    data = form.cleaned_data
    sentence = age_sentence(
        data["first_name"],
        data["surname"],
        data["country"],
        data["date_of_birth"],
    )
    _save_submission(
        first_name=data["first_name"],
        surname=data["surname"],
        country=data["country"],
        date_of_birth=data["date_of_birth"],
        challenge=CaptureSubmission.CHALLENGE_ONE,
    )
    return render(
        request,
        "capture/result.html",
        {
            "challenge_number": 1,
            "sentence": sentence,
            "options": data,
        },
    )


# ---------------------------------------------------------------------------
# Challenge 2: values are persisted in the session
# ---------------------------------------------------------------------------


def _session_has(request, keys):
    return all(request.session.get(key) for key in keys)


def _challenge2_missing_redirect(request):
    """Send the visitor to the earliest incomplete step, if any."""
    if not _session_has(request, [SESSION_FIRST_NAME]):
        return redirect("capture:challenge2_name")
    if not _session_has(request, [SESSION_SURNAME]):
        return redirect("capture:challenge2_surname")
    if not _session_has(request, [SESSION_COUNTRY]):
        return redirect("capture:challenge2_country")
    if not _session_has(request, [SESSION_DOB]):
        return redirect("capture:challenge2_dob")
    return None


def challenge2_name(request):
    initial = {"first_name": request.session.get(SESSION_FIRST_NAME, "")}
    form = SessionNameForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        request.session[SESSION_FIRST_NAME] = form.cleaned_data["first_name"]
        return redirect("capture:challenge2_surname")

    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=2,
            title="What is your first name?",
            prompt=(
                "Your answer is stored in the session. Revisit this page and it "
                "will already be filled in."
            ),
            form=form,
            field_name="first_name",
            step_number=1,
            form_action=reverse("capture:challenge2_name"),
            submit_label="Continue to surname",
        ),
    )


def challenge2_surname(request):
    if not _session_has(request, [SESSION_FIRST_NAME]):
        return redirect("capture:challenge2_name")

    initial = {"surname": request.session.get(SESSION_SURNAME, "")}
    form = SessionSurnameForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        request.session[SESSION_SURNAME] = form.cleaned_data["surname"]
        return redirect("capture:challenge2_country")

    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=2,
            title="And your surname?",
            prompt="The first name came from the session, not a hidden input.",
            form=form,
            field_name="surname",
            step_number=2,
            form_action=reverse("capture:challenge2_surname"),
            submit_label="Continue to country",
            back_url=reverse("capture:challenge2_name"),
        ),
    )


def challenge2_country(request):
    if not _session_has(request, [SESSION_FIRST_NAME, SESSION_SURNAME]):
        return _challenge2_missing_redirect(request)

    initial = {"country": request.session.get(SESSION_COUNTRY, "")}
    form = SessionCountryForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        request.session[SESSION_COUNTRY] = form.cleaned_data["country"]
        return redirect("capture:challenge2_dob")

    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=2,
            title="Where are you from?",
            prompt="Every completed answer is remembered by the session.",
            form=form,
            field_name="country",
            step_number=3,
            form_action=reverse("capture:challenge2_country"),
            submit_label="Continue to date of birth",
            back_url=reverse("capture:challenge2_surname"),
        ),
    )


def challenge2_dob(request):
    if not _session_has(
        request, [SESSION_FIRST_NAME, SESSION_SURNAME, SESSION_COUNTRY]
    ):
        return _challenge2_missing_redirect(request)

    initial = {"date_of_birth": request.session.get(SESSION_DOB, "")}
    form = SessionDateOfBirthForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        request.session[SESSION_DOB] = form.cleaned_data[
            "date_of_birth"
        ].isoformat()
        return redirect("capture:challenge2_result")

    return render(
        request,
        "capture/step_form.html",
        _step_context(
            challenge_number=2,
            title="When were you born?",
            prompt=(
                "The session now holds all four answers. You can still go back "
                "and change any of them."
            ),
            form=form,
            field_name="date_of_birth",
            step_number=4,
            form_action=reverse("capture:challenge2_dob"),
            submit_label="Show my result",
            back_url=reverse("capture:challenge2_country"),
        ),
    )


def challenge2_result(request):
    incomplete = _challenge2_missing_redirect(request)
    if incomplete:
        return incomplete

    first_name = request.session[SESSION_FIRST_NAME]
    surname = request.session[SESSION_SURNAME]
    country = request.session[SESSION_COUNTRY]
    birth_date = date.fromisoformat(request.session[SESSION_DOB])
    sentence = age_sentence(first_name, surname, country, birth_date)

    # Keep one admin-friendly audit row for this session and update it when the
    # visitor edits an answer.  This does not drive the page from the database;
    # the session remains the source of truth for challenge 2.
    record_id = request.session.get(SESSION_RECORD_ID)
    if record_id:
        submission = CaptureSubmission.objects.filter(pk=record_id).first()
    else:
        submission = None
    if submission is None:
        submission = CaptureSubmission.objects.create(
            first_name=first_name,
            surname=surname,
            country=country,
            date_of_birth=birth_date,
            challenge=CaptureSubmission.CHALLENGE_TWO,
        )
        request.session[SESSION_RECORD_ID] = submission.pk
    else:
        submission.first_name = first_name
        submission.surname = surname
        submission.country = country
        submission.date_of_birth = birth_date
        submission.save(update_fields=[
            "first_name",
            "surname",
            "country",
            "date_of_birth",
            "updated_at",
        ])

    return render(
        request,
        "capture/result.html",
        {
            "challenge_number": 2,
            "sentence": sentence,
            "options": {
                "first_name": first_name,
                "surname": surname,
                "country": country,
                "date_of_birth": birth_date,
            },
        },
    )


@require_POST
def challenge2_reset(request):
    """Clear every challenge 2 value and return to the first step."""
    for key in (
        SESSION_FIRST_NAME,
        SESSION_SURNAME,
        SESSION_COUNTRY,
        SESSION_DOB,
        SESSION_RECORD_ID,
    ):
        request.session.pop(key, None)
    return redirect("capture:challenge2_name")


# ---------------------------------------------------------------------------
# Section 2: the API wizard and the quote page
# ---------------------------------------------------------------------------


def api_capture(request):
    """A JavaScript multi-step capture that genuinely calls two JSON APIs.

    The page itself is server-rendered, but the final sentence is built in the
    browser: first the age endpoint supplies "YY yrs and MM months", then the
    build-string endpoint assembles the complete sentence from its parts.
    """
    return render(
        request,
        "capture/api_capture.html",
        {"countries": COUNTRY_CHOICES},
    )


def quote_page(request):
    """Server-side ticker form backed by the same finance service as the API."""
    form = TickerForm(request.GET or None)
    quote_data = None
    if "ticker" in request.GET and form.is_valid():
        quote_data = get_quote(form.cleaned_data["ticker"])
        quote_data["is_demo"] = quote_data["source"].lower().startswith("demo")
    return render(
        request,
        "capture/quote.html",
        {"form": form, "quote": quote_data},
    )
