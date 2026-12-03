# Section 4 — The Gatehouse: Security and Administration

> **The brief.** Put the observatory behind a login. Let a new visitor create an account. Give staff a way to block an account immediately — including ending a session that is already open. Then add the administrative tools and security settings that make those promises real.

A stock site that anyone can read is not necessarily wrong, but a stock site that anyone can administer is a catastrophe. This section is about the difference between **authentication** (who are you?), **authorisation** (what may you do?), and **administration** (how do trusted people manage the system without writing SQL by hand?). You will use Django's built-in auth system rather than inventing password storage, and you will add one small piece of custom middleware to make account blocking take effect at once.

![Figure 9 — Authentication, authorisation and immediate account blocking.](images/fig07_auth_flow.png)

*Figure 9 — Authentication, authorisation and immediate account blocking.*

## 4.1 The threat model, briefly

You are not building a bank, but the same categories of mistake apply:

| Risk | Example | Control in this section |
|---|---|---|
| Credential theft | Passwords stored in plain text | Django's password hashers and validators |
| Session hijacking | Cookie stolen over HTTP | HTTPS and `Secure` cookies (Section 8) |
| Cross-site request forgery | A malicious site posts to `/accounts/block/` | CSRF middleware and `{% csrf_token %}` |
| Privilege escalation | A normal user blocks an admin | Staff-only checks and `PermissionDenied` |
| Stale access | A blocked user keeps using an open session | Custom middleware and `is_active` |
| Enumeration | Login page reveals which usernames exist | Generic authentication errors |
| Brute force | Repeated password guesses | Rate limiting and account lockout (Section 8) |
| Information leakage | `DEBUG=True` tracebacks in public | `DEBUG=False` and custom error pages |

The goal is not to tick every box in one section. The goal is to know which box is which, and to avoid the beginner mistake of treating a login form as a complete security strategy.

## 4.2 Django's auth building blocks

Django ships with an authentication system:

- the **User** model, with `username`, `password` (a hash), `email`, `is_active`, `is_staff`, `is_superuser`, and group/permission fields;
- **password hashers** (PBKDF2 by default) and **validators** (minimum length, common password, numeric-only, similarity to username);
- **login/logout views** and session-backed authentication;
- the **admin** site, which uses staff and permission checks;
- decorators and mixins such as `@login_required` and `LoginRequiredMixin`;
- middleware that attaches `request.user` to every request.

In this project the default `User` model is used. For a new production project, define a custom user model **before the first migration** — for example `accounts.User(AbstractUser)` with an email login field — because changing the user model later is painful. This tutorial keeps the default so the focus stays on behaviour, and the reference project records that decision in its README.

The two flags you will use most:

- **`is_staff`** controls access to the Django admin. It is not the same as "is a good person"; it is a privilege.
- **`is_active`** controls whether an account may authenticate. Setting it to `False` blocks login. Django's `ModelBackend` already refuses to authenticate an inactive user.

## 4.3 Challenge 1: require credentials

Protect the stock pages with `@login_required`:

```python
from django.contrib.auth.decorators import login_required

@login_required
def home(request):
    ...

@login_required
def ticker_detail(request, symbol):
    ...
```

An anonymous request is redirected to `LOGIN_URL` with a `?next=` parameter:

```text
/accounts/login/?next=/stocks/AAPL/
```

After a successful login, `LoginView` sends the user to `next` if it is a safe URL, otherwise to `LOGIN_REDIRECT_URL`.

Configure the destination and wire the built-in views in `config/urls.py`:

```python
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("accounts/login/", auth_views.LoginView.as_view(
        template_name="registration/login.html"
    ), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(
        template_name="registration/logout.html"
    ), name="logout"),
    path("accounts/register/", stock_views.register, name="register"),
    path("accounts/block/", stock_views.block_user, name="block-user"),
    # ...
]
```

and in settings:

```python
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "stocks:home"
```

The login template is an ordinary form:

```django
<form method="post" action="{% url 'login' %}">
  {% csrf_token %}
  {{ form.as_p }}
  {% if next %}<input type="hidden" name="next" value="{{ next }}">{% endif %}
  <button type="submit">Sign in</button>
</form>
```

`{{ form.as_p }}` is fine for a tutorial. The working solution renders fields individually so it can add labels, autocomplete attributes and error styling. The non-negotiable parts are `method="post"`, `{% csrf_token %}`, and the `next` hidden field.

**Logout must be a POST in Django 5.** `LogoutView` no longer accepts GET, because a link that ends a session can be triggered by a prefetcher, an image tag or a malicious page. The template uses a small form:

```django
<form method="post" action="{% url 'logout' %}">
  {% csrf_token %}
  <button type="submit" class="link-button">Log out</button>
</form>
```

This is a good example of a security change that also improves correctness: logging out is a state change, so it should not be a safe GET.

## 4.4 Challenge 2: create a new user

Django's `UserCreationForm` handles password confirmation and runs the configured validators. Extend it to collect an email address:

```python
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

User = get_user_model()

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")
```

The view:

```python
def register(request):
    if request.user.is_authenticated:
        return redirect("stocks:home")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect("stocks:home")
    else:
        form = RegistrationForm()

    return render(request, "registration/register.html", {"form": form})
```

Points to notice:

- The form calls `save()` with `commit=True` by default. The password is hashed by `set_password()` inside `UserCreationForm`; never assign `user.password = "..."` directly.
- `login(request, user)` requires the authentication backend to be recorded. When you create a user manually and call `login()`, pass the backend (`login(request, user, backend="django.contrib.auth.backends.ModelBackend")`) or use `authenticate()` first. The registration flow goes through the form's saved user, so the working solution logs in directly; if you see a `ValueError` about multiple backends, add the explicit backend.
- New accounts should be active by default. Do not let a registration form set `is_staff` or `is_superuser`; those are administrative decisions.
- Email is optional here. Section 6 needs a real address to send alerts, so add a prompt and validation there if you want the full experience.

Password validators are configured in `settings.py`:

```python
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
```

A password like `password` fails the common-password check. A password equal to the username fails the similarity check. The tests assert this. Do not weaken the validators to make a demo easier; use a strong password in the test fixture.

## 4.5 Challenge 3: block a user

Blocking has two parts:

1. **Prevent future logins.** Set `is_active = False`. Django's authentication backend refuses to authenticate the account.
2. **End existing sessions.** A user who is already logged in has a session containing `_auth_user_id`. On the next request, `AuthenticationMiddleware` tries to load that user. What happens for an inactive user depends on the backend; in the default setup the user is treated as anonymous, but the old session may still exist. The site should explicitly flush it and tell the user why.

The working solution adds middleware:

```python
class DeactivatedUserLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        self._logout_if_deactivated(request)
        return self.get_response(request)

    def _logout_if_deactivated(self, request):
        user = getattr(request, "user", None)
        session = getattr(request, "session", None)
        if user is None or session is None:
            return

        if user.is_authenticated and not user.is_active:
            self._clear_session(request)
            return

        if not user.is_authenticated and session.get("_auth_user_id"):
            user_model = get_user_model()
            if user_model.objects.filter(
                pk=session["_auth_user_id"], is_active=False
            ).exists():
                self._clear_session(request)

    @staticmethod
    def _clear_session(request):
        logout(request)
        messages.warning(request, "Your account has been deactivated. You have been logged out.")
```

Register it **after** `AuthenticationMiddleware` and `MessageMiddleware`:

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "stocks.middleware.DeactivatedUserLogoutMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
```

Middleware runs in order on the way in and in reverse on the way out. The custom middleware needs `request.user` (set by authentication middleware) and `request.session` (set by session middleware), and it adds a message (which needs message middleware). The position is not arbitrary.

The staff-only page is protected by two checks:

```python
def staff_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("Only staff members may manage accounts.")
        return view_func(request, *args, **kwargs)
    return wrapped

@login_required
@staff_required
def block_user(request):
    ...
```

`@login_required` sends anonymous users to the login page. `@staff_required` returns 403 for a logged-in non-staff user. The order of decorators matters: Python applies the bottom one first, so the wrapped function is `login_required(staff_required(block_user))`. Either order works for the two outcomes here, but be explicit about which check should run first in your own code.

The view accepts only `block` or `unblock` as an action, refuses self-modification, and protects superusers/staff:

```python
if target.pk == request.user.pk:
    messages.error(request, "You cannot change your own access here.")
elif target.is_superuser and not request.user.is_superuser:
    messages.error(request, "Only a superuser can change another superuser.")
elif target.is_staff and not request.user.is_superuser:
    messages.error(request, "Only a superuser can change another staff account.")
elif action == "block":
    target.is_active = False
    target.save(update_fields=["is_active"])
```

The "cannot block yourself" rule prevents a lone administrator from locking themselves out. In a larger organisation, use a separate break-glass account and an audit log; do not rely on a single superuser.

Administrators can also block from the command line:

```bash
python manage.py block_user ada
python manage.py unblock_user ada
```

The command uses `get_user_model()` rather than importing `User` from `django.contrib.auth.models`, so it would keep working if the project later adopts a custom user model. That is a small habit with a large payoff.

## 4.6 The admin site

The reference project registers `Ticker`, `PriceSnapshot` and `User` with useful list displays, filters, search fields and bulk actions:

```python
@admin.action(description="Block selected users (set inactive)")
def block_selected_users(modeladmin, request, queryset):
    targets = queryset.exclude(pk=request.user.pk)
    if not request.user.is_superuser:
        targets = targets.exclude(is_superuser=True).exclude(is_staff=True)
    count = targets.update(is_active=False)
    modeladmin.message_user(request, f"Blocked {count} user(s).", messages.SUCCESS)
```

Create an administrator:

```bash
python manage.py createsuperuser
```

Then visit `/admin/`. The admin is not a toy; it is a staff-facing CRUD interface with permissions. It is also a privileged surface: keep it behind HTTPS, restrict who has `is_staff`, and consider putting it on a separate hostname in a high-security deployment.

The `PriceSnapshot` admin uses `autocomplete_fields = ("ticker",)` and `date_hierarchy = "observed_at"`. These are not just conveniences; they keep an admin page with thousands of rows usable. A list display that runs an N+1 query per row can make the admin feel broken. Use `list_select_related` or a queryset override when you add related columns.

## 4.7 Security hardening beyond the login form

Authentication is necessary but not sufficient. The working settings already include:

```python
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
```

And environment-driven transport settings:

```python
SESSION_COOKIE_SECURE = env_bool("SESSION_COOKIE_SECURE", not DEBUG)
CSRF_COOKIE_SECURE = env_bool("CSRF_COOKIE_SECURE", not DEBUG)
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", False)
SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "0"))
```

What each does:

- **HttpOnly** stops JavaScript from reading the cookie, reducing the impact of an XSS bug.
- **SameSite=Lax** reduces cross-site request forgery for top-level navigations while keeping normal links working.
- **Secure** sends the cookie only over HTTPS. It must be off for local HTTP development, or you cannot log in on `http://127.0.0.1:8000/`.
- **HSTS** tells browsers to use HTTPS for a period. Enable it only after HTTPS works reliably; a long HSTS lifetime on a broken site locks users out of the HTTP version.
- **X-Frame-Options: DENY** prevents your pages from being framed by another site, which blocks clickjacking.
- **Referrer-Policy** limits how much URL information leaks to third parties.

Other habits that belong in every review:

- Use `|safe` only on HTML you constructed. Every other variable is escaped by Django's template engine; do not defeat it.
- Use parameterised ORM queries. Never build SQL with f-strings from user input.
- Do not log passwords, tokens or full session values.
- Keep `SECRET_KEY` out of source control. Rotating it invalidates sessions and password-reset tokens, so treat it like a key, not a configuration detail.
- Rate-limit login and registration. Django itself does not include a rate limiter; Section 8 discusses options such as a reverse-proxy limit or `django-axes`.
- Use Django's `check --deploy` before launch. It flags many of these settings, not all.

## 4.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_4/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
python manage.py check --deploy
```

The last command will warn under local development settings. Read each warning and decide whether it applies to your target environment. Do not blindly silence it.

The tests cover:

- anonymous users redirected from stock pages;
- successful login and failed login;
- logout via POST and session clearing;
- registration creating an active user, weak passwords rejected, mismatched passwords rejected;
- blocked users unable to log in;
- an already-open session being ended when the account is deactivated;
- staff-only blocking, self-block prevention and the command-line block/unblock commands.

Manual checks:

1. Log out, visit `/stocks/AAPL/`, and confirm the redirect to login with `next`.
2. Create a new account with a weak password and read the validation errors.
3. Register with a strong password and confirm you are logged in.
4. As a normal user, visit `/accounts/block/` and confirm 403.
5. As staff, block that user and confirm the next request from their browser is logged out.
6. Run `python manage.py block_user <username>` and confirm the same effect.
7. Visit `/admin/` as a non-staff user and confirm access is denied.

> **If you get stuck.** Compare `config/urls.py`, `config/settings.py`, `stocks/forms.py`, `stocks/views.py`, `stocks/middleware.py`, the admin file and the registration templates with the working solution. The skeleton contains the login wiring and placeholder views, with TODOs for registration, blocking and middleware.

## 4.9 Troubleshooting and extensions

**The login page returns 404** — the auth URLconf is missing, or `LOGIN_URL` does not match the route name. Check `config/urls.py` and the `name=` argument.

**`next` redirects to an external site** — Django's `LoginView` validates the URL. If you implement your own redirect, use `url_has_allowed_host_and_scheme()`.

**Blocked user can still log in** — check that the view actually saves `is_active=False` and that no custom auth backend ignores the flag. Run `User.objects.get(username=...).is_active` in the shell.

**The middleware raises `AttributeError`** — it is running before session or auth middleware, or it is used in a context without a request. Keep the documented order and guard for `None`.

**Logout link returns 405** — it is a GET link. Replace it with a POST form in Django 5.

**Extend it.** Add email verification before activation. Add groups and a custom permission for "can view prices". Add a staff audit log model recording who blocked whom and when. Add a password-reset flow (Django provides views and templates). Add `django-axes` or a proxy rate limit for login. Add a custom user model in a fresh branch, and write down the migration steps you would need to get there from the default.
