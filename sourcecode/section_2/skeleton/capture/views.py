"""View stubs for the Section 1 skeleton.

The first page of each challenge renders a starter form so the project is
runnable.  Remaining pages show a TODO placeholder until you implement them.

Challenge 1 reminders:
- Read values from request.POST only; never use request.session.
- Later steps are reached by POST and their GET should redirect to step 1.

Challenge 2 reminders:
- Save each completed field in request.session.
- Read initial values back out of the session when a page is revisited.
- Clear the keys in the reset view.
"""
from django.shortcuts import redirect, render
from django.urls import reverse

from .constants import COUNTRY_CHOICES
from .forms import NameForm, SessionNameForm, TickerForm


def home(request):
    return render(request, "capture/home.html")


def _todo(request, *, challenge_number, title, hint):
    """Tiny shared placeholder for unimplemented steps."""
    return render(
        request,
        "capture/placeholder.html",
        {
            "challenge_number": challenge_number,
            "title": title,
            "hint": hint,
        },
    )


# ---------------------------------------------------------------------------
# Challenge 1: hidden fields, no session/cache
# ---------------------------------------------------------------------------


def challenge1_name(request):
    form = NameForm()
    return render(
        request,
        "capture/step_form.html",
        {
            "challenge_number": 1,
            "step_number": 1,
            "title": "What is your first name?",
            "prompt": "TODO: validate the POST and carry this value forward.",
            "form": form,
            "form_action": reverse("capture:challenge1_surname"),
            "submit_label": "Continue to surname",
        },
    )


def challenge1_surname(request):
    # TODO: only accept, validate and render this step when reached by POST.
    return _todo(
        request,
        challenge_number=1,
        title="Surname step",
        hint="Add a hidden first_name input and render SurnameForm here.",
    )


def challenge1_country(request):
    # TODO: validate the carried first name and surname, then show the country.
    return _todo(
        request,
        challenge_number=1,
        title="Country step",
        hint="Carry both earlier values in hidden inputs.",
    )


def challenge1_dob(request):
    # TODO: validate all hidden values, then show the date input.
    return _todo(
        request,
        challenge_number=1,
        title="Date-of-birth step",
        hint="Carry three earlier values in hidden inputs.",
    )


def challenge1_result(request):
    # TODO: validate every hidden field, calculate the age and render result.html.
    return _todo(
        request,
        challenge_number=1,
        title="Result step",
        hint="Only POST should reach the result. A GET restarts at step 1.",
    )


# ---------------------------------------------------------------------------
# Challenge 2: session-backed capture
# ---------------------------------------------------------------------------


def challenge2_name(request):
    form = SessionNameForm()
    return render(
        request,
        "capture/step_form.html",
        {
            "challenge_number": 2,
            "step_number": 1,
            "title": "What is your first name?",
            "prompt": "TODO: write this value to request.session on POST.",
            "form": form,
            "form_action": reverse("capture:challenge2_name"),
            "submit_label": "Continue to surname",
        },
    )


def challenge2_surname(request):
    # TODO: require the session first name; prefill and update the surname.
    return _todo(
        request,
        challenge_number=2,
        title="Surname step",
        hint="Read and write request.session; redirect to step 1 if incomplete.",
    )


def challenge2_country(request):
    # TODO: require the earlier session values, then prefill and update country.
    return _todo(
        request,
        challenge_number=2,
        title="Country step",
        hint="Use request.session initial values in the form.",
    )


def challenge2_dob(request):
    # TODO: require all earlier values, then prefill and update the birth date.
    return _todo(
        request,
        challenge_number=2,
        title="Date-of-birth step",
        hint="Validate the date and store it as an ISO string.",
    )


def challenge2_result(request):
    # TODO: read all four session values and render result.html.
    return _todo(
        request,
        challenge_number=2,
        title="Session result",
        hint="Show edit links and a POST start-over form with CSRF.",
    )


def challenge2_reset(request):
    # TODO: require POST, pop every challenge 2 key and redirect to step 1.
    return redirect("capture:challenge2_name")


# ---------------------------------------------------------------------------
# Section 2 page scaffolds
# ---------------------------------------------------------------------------


def api_capture(request):
    # TODO: render the wizard, then implement static/js/api_capture.js.
    return render(
        request,
        "capture/api_capture.html",
        {"countries": COUNTRY_CHOICES},
    )


def quote_page(request):
    # TODO: validate the ticker and call api.finance.get_quote().
    form = TickerForm(request.GET or None)
    return render(
        request,
        "capture/quote.html",
        {"form": form, "quote": None},
    )
