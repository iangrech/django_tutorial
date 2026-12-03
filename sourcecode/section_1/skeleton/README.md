# Section 1 skeleton: DjangoFinSim

A runnable scaffold for the Section 1 exercises. The project boots, the URLs
resolve, the templates and CSS are in place, and every route displays either a
starter form or a clear TODO placeholder. The challenge logic is intentionally
missing.

## Run it

From this `skeleton` directory:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

Verify the scaffold is healthy:

```bash
python manage.py check
```

The scaffold does not include a test suite; write tests as you implement each
part.

## What is already here

```text
djangofinsim/               project settings and root URLconf
capture/
    urls.py             every Section 1 route
    views.py            runnable starter views with TODO reminders
    forms.py            form stubs
    age.py              age/sentence stubs
    models.py           admin audit model
    admin.py            registered audit model
    migrations/         initial migration for the audit model
templates/              base, home, starter form, TODO placeholder, result stub
static/css/styles.css   complete styling
```

## TODOs by challenge

### Challenge 1: no cache

1. Add hidden fields for earlier answers in `SurnameForm`, `CountryForm` and
   `DateOfBirthForm`.
2. Only allow steps 2-4 to render after a valid POST; a `GET` must redirect to
   `/challenge1/name/`.
3. Validate all carried values at the result step.
4. Implement `capture/age.py` with exact completed years and months.
5. Render this exact sentence from `capture/result.html`:

   ```text
   <first> <surname> from <country> is <YY> yrs and <MM> months old.
   ```

### Challenge 2: session

1. Choose namespaced keys in `request.session`.
2. Save each answer on valid POST and redirect to the next step.
3. Read the session values back as form initials on every step.
4. Redirect to the earliest missing step when a later page is requested.
5. Implement the POST-only reset view and show edit/start-over controls on the
   result page.

## Routes

`/`, `/challenge1/{name,surname,country,dob,result}/`,
`/challenge2/{name,surname,country,dob,result,reset}/`, and `/admin/`. See
`capture/urls.py` for the named URL patterns.
