# Section 4 — Authentication and administration (skeleton)

A runnable scaffold for the Section 4 project. Section 3 infrastructure plus
basic auth URLs, login/logout templates, a pass-through middleware stub, and
TODO placeholders are provided. The security settings and database switching
are ready; the learning tasks remain.

## Start

```bash
cd skeleton
cp .env.example .env
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py createsuperuser
USE_SQLITE=1 python manage.py runserver
```

You can log in at `/accounts/login/` and log out with the nav form. The stock
pages are intentionally still public in this scaffold.

## TODO checklist

- [ ] Add `@login_required` to the home and stock detail views.
- [ ] Implement registration with `UserCreationForm`, error display, password
      validation, success message, and automatic login.
- [ ] Implement staff-only blocking (set `is_active`) with POST actions,
      messages, and a table of users.
- [ ] Implement `stocks/middleware.py` and confirm it is ordered after
      `AuthenticationMiddleware`/`MessageMiddleware`. It must log out users
      whose accounts are deactivated during an existing session.
- [ ] Add `block_user` / `unblock_user` commands.
- [ ] Replace the plain admin registrations with a custom `UserAdmin` exposing
      list filters and block/unblock actions.
- [ ] Add tests: anonymous redirect, login, registration, blocked login,
      deactivated-session logout, non-staff denied.

## Already done for you

- Environment settings with dev-safe `SECRET_KEY` handling, Postgres/SQLite
  selection, password validators, CSRF, and secure-cookie defaults.
- `LOGIN_URL`, `LOGIN_REDIRECT_URL`, login/logout/register/block URL stubs.
- Login/logout templates and shared CSS.
- Models/migrations from the Section 3 scaffold and API stubs.
- Pass-through middleware class wired into `MIDDLEWARE`.

Run `USE_SQLITE=1 python manage.py check` as you work. Compare with
`../working_solution/` when finished.
