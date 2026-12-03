# Section 1 working solution: DjangoFinSim

A small server-rendered Django site with two ways to carry data through a
multi-step capture:

1. **Challenge 1 - no cache.** Ordinary POST forms carry earlier answers in
   hidden inputs. There is no session or cache involved. A `GET` on any later
   step redirects to step 1.
2. **Challenge 2 - session.** Answers live in the Django session, are prefilled
   when a page is revisited, and can be changed or cleared.

The final sentence is always:

```text
<first> <surname> from <country> is <YY> yrs and <MM> months old.
```

`YY` and `MM` are exact completed calendar years and months. The implementation
is in `capture/age.py` and handles month ends and leap days without dateutil.

## Run it

From this `working_solution` directory:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open <http://127.0.0.1:8000/>.

The exercises use SQLite (`db.sqlite3`) with no extra configuration.

## Test and check it

```bash
python manage.py check
python manage.py test
python -m compileall .
```

## Routes

| Route | Purpose |
| --- | --- |
| `/` | Home page linking both challenges |
| `/challenge1/name/` | Challenge 1, step 1 |
| `/challenge1/surname/` | Challenge 1, step 2 (POST from step 1 only) |
| `/challenge1/country/` | Challenge 1, step 3 (POST only) |
| `/challenge1/dob/` | Challenge 1, step 4 (POST only) |
| `/challenge1/result/` | Challenge 1, result (POST only; GET restarts) |
| `/challenge2/name/` | Challenge 2, step 1 |
| `/challenge2/surname/` | Challenge 2, step 2 |
| `/challenge2/country/` | Challenge 2, step 3 |
| `/challenge2/dob/` | Challenge 2, step 4 |
| `/challenge2/result/` | Challenge 2, result with edit links |
| `/challenge2/reset/` | POST to clear the session and start over |
| `/admin/` | Django admin with an audit of completed captures |

Create an admin user with `python manage.py createsuperuser` if you want to
inspect the `CaptureSubmission` audit rows. The audit log records completed
captures for convenience; it is not used to carry Challenge 1 or Challenge 2
state.

## Layout

```text
djangofinsim/            project settings and root URLconf
capture/
    age.py           completed years/months helper and sentence builder
    forms.py         hidden-field (challenge 1) and session (challenge 2) forms
    views.py         function-based views
    models.py        small admin audit model
    tests.py         age, restart and session tests
templates/
    base.html
    capture/home.html
    capture/step_form.html
    capture/result.html
static/css/styles.css
```

## A note on "restart on reload"

Challenge 1 deliberately has no way to recover a half-finished journey. A
normal browser reload issues a `GET`; every Challenge 1 route after `/name/`
therefore redirects to `/challenge1/name/`. If a browser re-submits a previous
POST after asking for confirmation, that is a new POST containing the old form
data, not a reload handled by server-side state.
