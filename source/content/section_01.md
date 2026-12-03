# Section 1 — First Light: Forms, Views and Templates

> **The brief.** Build a small Django website that asks for a person's name, surname, country and date of birth, then displays: **"Ada Lovelace from United Kingdom is 36 yrs and 6 months old."** Build it twice. In Challenge 1 nothing may be cached: a page reload starts again at the first question. In Challenge 2 the answers are cached in the Django session, pre-filled when you return, and editable.

This section assumes no Django experience. It is deliberately a little old-fashioned: server-rendered HTML, one field per page, ordinary form posts. That is the right foundation for everything that follows. APIs, authentication and charts will make much more sense once you have seen a request travel from a browser to a view and back.

## 1.1 The challenge, in detail

The final sentence has four inputs and two calculated numbers:

```text
<first name> <surname> from <country> is <YY> yrs and <MM> months old.
```

`YY` is the number of **completed** years and `MM` is the number of **completed** months after the last birthday. It is not `(today - birth_date) / 365`. If someone was born on 15 May 2000 and today is 14 May 2024, they are 23 years and 11 months old, not 24. If someone was born on 31 January, one month later is the last day of February, not 3 March.

The two challenges differ only in where the half-finished answers live between requests:

| | Challenge 1 | Challenge 2 |
|---|---|---|
| Where are earlier answers kept? | Hidden `<input>` fields in the next form | Django session |
| What happens on reload? | A GET arrives; the flow restarts at step 1 | The view reads the session; values remain |
| Can the user edit an earlier answer? | Only by starting again | Yes, revisit any step |
| Server-side state? | None for the capture itself | A session record |
| Good for | Learning HTTP and statelessness | Learning sessions and user experience |

The exact target sentence and age rules are the specification for both versions. The code that calculates the age is shared.

## 1.2 Create the project and the app

Create a new folder outside the tutorial's own source tree — for example `~/djangofinsim/section1` — and activate your virtual environment.

```bash
mkdir -p ~/djangofinsim/section1 && cd ~/djangofinsim/section1
python -m venv .venv
source .venv/bin/activate
pip install "Django==5.0.*"
django-admin startproject djangofinsim .
python manage.py startapp capture
```

The trailing dot in `startproject djangofinsim .` matters. It tells Django to create `manage.py` in the *current* directory rather than burying the project in a second `djangofinsim/` folder.

You should now have:

```text
section1/
├── manage.py
├── djangofinsim/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── capture/
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    ├── views.py
    └── migrations/
```

Two questions to ask of every Django file:

- **Project or app?** `djangofinsim/` is the project: global settings and the root URL map. `capture/` is the app: one feature.
- **Where does the code run?** Files in an app are ordinary Python modules. Django imports them when the server starts or when a request needs them, then calls the functions you have registered.

Register the app in `djangofinsim/settings.py`:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "capture",
]
```

Django already includes the session app. Challenge 2 will use it, and the database table for sessions is created by `migrate`. Run the first migration now:

```bash
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The rocket is Django's default welcome page. Stop the server with `Ctrl+C`.

### Where do templates live?

Django looks for templates in two places by default: each app's `templates/` folder, and any folder listed in `TEMPLATES[0]["DIRS"]`. This project puts shared templates in a project-level `templates/` folder and app templates in `capture/templates/capture/`. Add the shared folder to settings:

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
```

The name `capture/step_form.html` is a path relative to a `templates/` directory, not a filesystem path. `capture/templates/capture/step_form.html` is found when you ask for `capture/step_form.html`. The repeated `capture/` is a namespace and prevents two apps from both claiming `index.html`.

Create `templates/base.html` with the common shell: header, navigation, a `{% block content %}` and a footer. Child templates start with `{% extends "base.html" %}` and fill that block. The `{% load static %}` tag at the top makes `{% static 'css/styles.css' %}` work later.

## 1.3 URLs: from a path to Python

A URL configuration is a list of patterns. Each pattern either calls a view or includes another URLconf. Create `capture/urls.py` with an app namespace:

```python
from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = "capture"

urlpatterns = [
    path("", views.home, name="home"),
    path("challenge1/name/", views.challenge1_name, name="challenge1_name"),
    path("challenge1/surname/", views.challenge1_surname, name="challenge1_surname"),
    path("challenge1/country/", views.challenge1_country, name="challenge1_country"),
    path("challenge1/dob/", views.challenge1_dob, name="challenge1_dob"),
    path("challenge1/result/", views.challenge1_result, name="challenge1_result"),
    path("challenge2/name/", views.challenge2_name, name="challenge2_name"),
    # ... the rest of challenge 2 ...
]
```

Then include it in `djangofinsim/urls.py`:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("capture.urls")),
]
```

The `name=` argument is what templates use: `{% url 'capture:challenge1_name' %}` becomes `/challenge1/name/`. The `capture:` part is the namespace from `app_name`. Named URLs mean you can change a path in one file and every link in every template follows automatically.

A URL pattern does not serve a file. It maps an incoming request path to a Python callable. The callable receives a `request` object and returns an `HttpResponse` (or raises an exception, or redirects).

## 1.4 Views: functions that answer requests

A function-based view is the simplest kind of view. Here is the first step of Challenge 1:

```python
def challenge1_name(request):
    form = NameForm()
    return render(
        request,
        "capture/step_form.html",
        {
            "challenge_number": 1,
            "title": "What is your first name?",
            "form": form,
            "field": form["first_name"],
            "step_number": 1,
            "step_labels": ["Name", "Surname", "Country", "Date of birth"],
            "form_action": reverse("capture:challenge1_surname"),
            "submit_label": "Continue to surname",
        },
    )
```

Read it from the outside in:

- `request` contains the HTTP method, headers, POST data, session, and the user (when authentication is in use).
- `NameForm()` is an **unbound** form: no data has been submitted yet. It renders an empty field.
- `render(request, template, context)` combines a template with a dictionary and returns an `HttpResponse`. This is the most common ending to a Django view.
- `reverse("capture:challenge1_surname")` returns the URL for a named route. Using it in the context keeps the template free of hard-coded paths.
- `field` is a specific bound field. The template uses it to render the label, widget and errors in the right places.

The view does not know how the form will look. The template decides that. The view's job is to choose data and behaviour.

> **A view is not a web page.** A view is a Python function that returns a response. The page is produced by a template. Keeping the two separate makes it possible to return JSON from the same kind of function later.

## 1.5 Templates: HTML with placeholders

Django's template language is deliberately limited. It has variables (`{{ title }}`), tags (`{% if %}`, `{% for %}`, `{% url %}`), filters (`{{ value|length }}`), and blocks for inheritance. It does not run arbitrary Python. That restriction is a security feature: template authors cannot accidentally call arbitrary functions.

The shared step template is built around a form:

```django
{% extends "base.html" %}
{% block title %}{{ title }} · DjangoFinSim{% endblock %}

{% block content %}
<form method="post" action="{{ form_action }}" novalidate>
    {% csrf_token %}

    {% for hidden in form.hidden_fields %}
        {{ hidden }}
    {% endfor %}

    {% for field in form.visible_fields %}
        <div class="field">
            <label for="{{ field.id_for_label }}">{{ field.label }}</label>
            {{ field }}
            {% if field.help_text %}<p class="help-text">{{ field.help_text }}</p>{% endif %}
            {% for error in field.errors %}
                <p class="error">{{ error }}</p>
            {% endfor %}
        </div>
    {% endfor %}

    <button type="submit">{{ submit_label }}</button>
</form>
{% endblock %}
```

Six pieces of syntax are worth memorising:

1. **`{% extends %}`** must be the first tag. It says this template is a child of `base.html`. Content outside `{% block %}` tags is ignored.
2. **`{% csrf_token %}`** inserts a hidden security token. Django rejects a POST without it. This is Cross-Site Request Forgery protection, and it is required for every POST form.
3. **`{{ variable }}`** prints a value with HTML escaping. Use `{{ value|safe }}` only for HTML you generated yourself and trust.
4. **`{% for hidden in form.hidden_fields %}`** loops over the hidden inputs that carry the earlier answers. `{{ hidden }}` renders the complete `<input type="hidden">` tag.
5. **`{{ field.id_for_label }}`** gives the `id` that matches the label's `for` attribute. Clicking the label focuses the input, which is an accessibility win for free.
6. **`{% url 'capture:home' %}`** builds a URL from a view name, not from a hard-coded path. If the route changes, the link still works.

The reference template also renders a four-step progress indicator using `forloop.counter`, `{% if forloop.counter == step_number %}` and `aria-current`. Templates can do just enough logic for presentation without becoming a second application.

## 1.6 Forms and validation

HTML alone cannot guarantee that a date is valid or that a name is not blank. A browser's `required` attribute helps, but anyone can bypass the browser. Validation must happen on the server.

Django forms are classes that describe fields, widgets and cleaning rules. A `forms.CharField` becomes a text input; a `forms.DateField` parses `YYYY-MM-DD`; a `ChoiceField` generates a `<select>`. When you call `form.is_valid()`, Django:

1. converts the raw strings from `request.POST` into Python values;
2. runs field-level validators (`max_length`, date parsing, choices);
3. runs `clean_<field>()` methods for custom rules;
4. runs `clean()` for rules that involve more than one field;
5. stores the result in `form.cleaned_data`.

Here is the final-date form from Challenge 1:

```python
class DateOfBirthForm(forms.Form):
    first_name = forms.CharField(max_length=80, widget=forms.HiddenInput)
    surname = forms.CharField(max_length=80, widget=forms.HiddenInput)
    country = forms.CharField(max_length=80, widget=forms.HiddenInput)
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def clean_date_of_birth(self):
        value = self.cleaned_data["date_of_birth"]
        if value > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return value
```

A `clean_<field>` method must return the cleaned value. Raising `forms.ValidationError` attaches the message to that field, and the template displays it beside the input. This is exactly what happens when a user submits `2999-01-01`.

The hidden fields are declared as forms fields too. That is deliberate: they are validated on every step. An attacker who edits a hidden input to be empty or absurdly long gets a validation error rather than corrupt data. Never trust a hidden field just because the user cannot see it.

## 1.7 Carrying state without cache

Challenge 1 has no session and no server-side cache. The only place the answers live is the HTML form itself. This is the flow:

![Figure 3 — Challenge 1 carries the answers forward in hidden fields.](images/fig02_no_cache_flow.png)

*Figure 3 — Challenge 1 carries the answers forward in hidden fields.*

Step 1 collects the first name and posts to the surname URL. The surname view validates the incoming first name, then renders a form that contains a hidden input with that value plus the visible surname field. The action of that form posts to the country URL, and so on. At the result step, all four values arrive in one POST.

The surname view is the clearest example:

```python
def challenge1_surname(request):
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    name_form = NameForm(request.POST)
    if not name_form.is_valid():
        return redirect("capture:challenge1_name")

    form = SurnameForm(initial={"first_name": name_form.cleaned_data["first_name"]})
    return render(request, "capture/step_form.html", {
        "form": form,
        "field": form["surname"],
        "form_action": reverse("capture:challenge1_country"),
        # ... other context ...
    })
```

Why does a GET redirect to step 1? A browser reload of `POST /challenge1/surname/` is not a GET; it is a resubmission confirmation. But if the user bookmarks, pastes, or opens the URL later, that is a GET and there is no hidden data. The page has no way to reconstruct the journey, so it starts again. That is the required behaviour, and the `request.method != "POST"` guard implements it in one line.

Why not just put the data in the URL's query string? You could, but the values would be visible in browser history, logs and referrer headers, and the URLs would be ugly. For a learning exercise with a name and a birth date, hidden fields are the right size of tool. For real personal data, think carefully before putting it anywhere in a URL.

There is a small **audit model** in the working solution that records completed captures. It is not used to carry state between steps. It exists so the admin can see what was submitted and so you can practise a model and migration. Do not confuse an audit log with a cache. Challenge 1 still restarts on reload, even though the final submission is saved.

## 1.8 Exact age arithmetic

Age is calendar arithmetic, not decimal division:

![Figure 4 — Counting completed years and months on a calendar.](images/fig13_age_timeline.png)

*Figure 4 — Counting completed years and months on a calendar.*

The helper in `capture/age.py` avoids a third-party date library and makes the rules explicit:

```python
def completed_age(birth_date: date, on_date: date | None = None) -> Age:
    on_date = on_date or timezone.localdate()
    if birth_date > on_date:
        raise ValueError("A birth date cannot be in the future.")

    total_months = (
        (on_date.year - birth_date.year) * 12
        + (on_date.month - birth_date.month)
    )
    if _add_months(birth_date, total_months) > on_date:
        total_months -= 1

    years, months = divmod(max(total_months, 0), 12)
    return Age(years=years, months=months)
```

The algorithm counts *nominal* month boundaries, then steps back one month if the day-of-month has not been reached. The helper `_add_months` clamps to the end of the target month:

```python
def _add_months(value, months):
    month_index = value.year * 12 + (value.month - 1) + months
    year, zero_based_month = divmod(month_index, 12)
    month = zero_based_month + 1
    day = min(value.day, monthrange(year, month)[1])
    return date(year, month, day)
```

`monthrange(year, month)[1]` returns 28, 29, 30 or 31 depending on the month and leap year. That is why 31 January plus one month becomes 28 or 29 February rather than an invalid date. The result is a `dataclass` with `years` and `months`, and `age_sentence()` formats the required sentence. Keeping the calculation separate from the view means Section 2 can reuse it in an API without copying a single line.

## 1.9 The result page and the final POST

The result view accepts only a POST. It validates every hidden field and every visible value again, because a POST can arrive from anywhere:

```python
def challenge1_result(request):
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    form = DateOfBirthForm(request.POST)
    if not form.is_valid():
        return render(request, "capture/step_form.html", {
            "form": form,
            "title": "Check your date of birth",
            # ...
        }, status=400)

    data = form.cleaned_data
    sentence = age_sentence(
        data["first_name"], data["surname"], data["country"], data["date_of_birth"]
    )
    return render(request, "capture/result.html", {"sentence": sentence})
```

Returning `status=400` for a validation failure is more honest than a generic 200. It tells monitoring tools and tests that this response is not a successful submission. The template still renders useful HTML, so the user sees the error instead of a blank page.

The result template is intentionally simple:

```django
<p class="eyebrow">Challenge 1 result</p>
<h1>{{ sentence }}</h1>
<p><a href="{% url 'capture:challenge1_name' %}">Start over</a></p>
```

That is the whole feature. It feels small, but it exercises routing, views, forms, validation, template context, CSRF and date logic. Everything else in Django is a variation on this pattern.

## 1.10 Challenge 2: sessions and pre-filled forms

Challenge 2 looks identical to the user, but the server remembers. Session state lives on the server, keyed by a cookie. The browser only holds the key; it never sees the stored dictionary in the clear.

![Figure 5 — Challenge 2 stores answers in the Django session and pre-fills them on return.](images/fig03_session_flow.png)

*Figure 5 — Challenge 2 stores answers in the Django session and pre-fills them on return.*

The Django session API is a dictionary-like object on `request`:

```python
def challenge2_name(request):
    initial = {"first_name": request.session.get(SESSION_FIRST_NAME, "")}
    form = SessionNameForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        request.session[SESSION_FIRST_NAME] = form.cleaned_data["first_name"]
        return redirect("capture:challenge2_surname")

    return render(request, "capture/step_form.html", {"form": form, ...})
```

Three things make this work:

- **`request.POST or None`** binds the form on a POST and leaves it unbound on a GET. On a GET, `initial` fills the fields with previously saved answers.
- **`request.session[...] = ...`** writes the value. Django saves the session at the end of the request; you do not call `save()` yourself.
- **`redirect()`** after a successful POST implements the POST–Redirect–GET pattern. The browser's next request is a GET, so refreshing the page does not duplicate the submission.

The session keys are constants such as `"capture2_first_name"`, not generic names like `"name"`. Namespacing prevents collisions when the site later stores alerts, filters or preferences in the same session.

A helper sends an incomplete journey to the earliest missing step:

```python
def _challenge2_missing_redirect(request):
    if not request.session.get(SESSION_FIRST_NAME):
        return redirect("capture:challenge2_name")
    if not request.session.get(SESSION_SURNAME):
        return redirect("capture:challenge2_surname")
    # ... country and date of birth ...
    return None
```

Each step calls it before rendering. A visitor who jumps straight to `/challenge2/result/` with an empty session is redirected to the start rather than shown a broken page. This is defensive usability: URLs are public, and users edit them.

The reset view is small and POST-only:

```python
@require_POST
def challenge2_reset(request):
    for key in (SESSION_FIRST_NAME, SESSION_SURNAME, SESSION_COUNTRY, SESSION_DOB):
        request.session.pop(key, None)
    return redirect("capture:challenge2_name")
```

A link that changes state should be a form button, not a bare `<a>` tag. Browsers, crawlers and link previewers may follow GET links at any time. `require_POST` turns an accidental GET into `405 Method Not Allowed` instead of silently wiping the session.

> **Session vs cache.** A Django session is a small, server-side dictionary tied to a browser cookie. A cache is a faster temporary store for arbitrary values, often shared. Sections 1 and 2 use sessions, not a cache. Later sections may cache expensive chart data, and that is a different decision with different invalidation rules.

## 1.11 Comparing the two challenges

The two flows produce the same sentence. The difference is architectural:

- **Challenge 1** trusts the form to carry state. It is stateless at the server, easy to reason about, and impossible to resume after a reload. It is a good fit for a single, linear, short-lived flow and for teaching HTTP.
- **Challenge 2** trusts a session keyed by a cookie. It supports editing, returning later, and richer wizards. It also introduces session expiry, cookie security and a server-side store that must be maintained.

A useful rule of thumb: if the data is sensitive, avoid hidden fields; use the session, and use HTTPS. If the flow must survive a server restart and be auditable, use the database. If it is a one-off calculation, do not store it at all.

## 1.12 Tests and checkpoint

Run the project's tests from the working solution:

```bash
cd sourcecode/section_1/working_solution
python manage.py check
python manage.py test
```

The tests cover leap days, month-end clamping, the exact sentence, the redirect-on-GET rule, hidden-field round-tripping and session pre-fill. Manual checks are just as important:

1. Complete Challenge 1. Confirm the sentence uses exact years and months.
2. At step 3, click the browser reload button. Confirm you are back at step 1.
3. Complete Challenge 2. Return to the first name page. Confirm the name is pre-filled.
4. Change the surname and check that the result updates.
5. Press "Start over" and confirm the session values disappear.
6. Submit a future date and confirm the error appears beside the field.
7. Open `/challenge1/result/` in a fresh tab. Confirm it redirects to step 1.

> **If you get stuck.** Compare your `djangofinsim/settings.py`, `capture/forms.py`, `capture/views.py`, `capture/urls.py` and `templates/capture/step_form.html` with the working solution. The skeleton contains the same files with TODO markers, which is a gentler starting point than an empty folder.

## 1.13 Troubleshooting and extensions

**`TemplateDoesNotExist`** — check `TEMPLATES[0]["DIRS"]`, the `APP_DIRS` flag, and the path inside `render()`. `capture/step_form.html` means `templates/capture/step_form.html` under an app or a configured template directory.

**`CSRF verification failed`** — you omitted `{% csrf_token %}` inside the `<form>`, or you are posting from a different origin. Add the tag; do not disable the middleware.

**`NoReverseMatch`** — a `{% url %}` name or namespace is wrong. Check `app_name = "capture"` and the `name=` values in `capture/urls.py`.

**The page reloads but the form is empty** — for Challenge 2, confirm the view passes `initial=` on GET and that the session key is written on POST. For Challenge 1, confirm `form.hidden_fields` is rendered in the template.

**The age is one month too high** — check the day-of-month comparison. The nominal month count must step back when the day has not yet been reached. Add a test for 15 May → 14 June.

**Extend it.** Add a back button that lets the user revisit a previous Challenge 2 step without losing later answers. Add a "years only" output format. Replace the country dropdown with a text field and a normaliser. Add a small profile page that lists the audit rows for the logged-in user. Each extension is a chance to practise a URL, a view and a template without starting a new project.
