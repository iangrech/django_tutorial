# Section 6 — The Signal: Sending Email

> **The brief.** Watch prices while nobody is looking. Create a command that emails a user when a stock goes above or below a chosen value. Then add a button to the website that emails the signed-in user a list of the latest stock prices.

Email is the oldest reliable notification channel on the internet. It is asynchronous, works on every device, leaves a record, and does not require the user to keep a browser tab open. It is also easy to get wrong: duplicate storms, missing SPF records, blocking SMTP calls inside a web request, and alerts that fire on every scheduled run are all common failures. This section builds the smallest useful alert system and names the production concerns it does not solve.

![Figure 11 — A price alert moves from a rule to a quote check to an email.](images/fig09_email.png)

*Figure 11 — A price alert moves from a rule to a quote check to an email.*

## 6.1 Transactional email vs marketing email

Django is a good fit for **transactional email**: a message triggered by one user's action or one user's rule. Password resets, receipts, alert notifications and price summaries are transactional. Bulk newsletters are a different problem: list management, unsubscribe links, rendering across email clients, deliverability analytics and anti-spam compliance.

This section sends plain-text transactional messages. Plain text is not a compromise; it is often the most reliable format, and it is easy to test. If you add HTML, always include a text alternative and do not rely on images for essential information.

The two challenges have different triggers:

| Challenge | Trigger | Recipient | Content |
|---|---|---|---|
| 1 — price alert | Scheduled command sees a threshold met | The alert owner | One ticker, price, threshold, direction |
| 2 — email prices | User presses a button | The signed-in user | Latest stored price for every ticker |

The first is asynchronous and must be idempotent. The second is synchronous: the user is waiting, so it must be fast and must fail visibly.

## 6.2 Email backends: console, file, memory, SMTP

Django's email layer is configured by `EMAIL_BACKEND`. The backend decides where a message actually goes.

**Console backend (development default):**

```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

`send_mail()` prints the message to the terminal and returns 1. This is perfect for a tutorial: no credentials, no network, no spam. The working solution uses it by default.

**File backend (development archive):**

```env
EMAIL_BACKEND=django.core.mail.backends.filebased.EmailBackend
EMAIL_FILE_PATH=/tmp/djangofinsim-emails
```

Each message becomes a file. Useful when you want to inspect the exact MIME content.

**Locmem backend (tests):**

Django's test runner uses the locmem backend automatically when you override `EMAIL_BACKEND` or when `django.test.utils.setup_test_environment()` runs. Messages are stored in `django.core.mail.outbox`. Tests assert on the subject and body without sending anything.

**SMTP backend (real delivery):**

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=1
EMAIL_HOST_USER=alerts@example.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=Stock Tracker <alerts@example.com>
EMAIL_TIMEOUT=10
```

Use an app-specific password, not your main account password. Store it in the environment or a secret manager, never in `settings.py` or Git. A timeout is mandatory; without one, a wedged SMTP server can occupy a web worker or a management command indefinitely.

The project loads these values from environment variables and falls back to the console backend:

```python
EMAIL_BACKEND = os.getenv(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "1").lower() in {"1", "true", "yes", "on"}
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "Stock Tracker <noreply@example.com>")
EMAIL_TIMEOUT = 10
```

A `DEFAULT_FROM_EMAIL` of `noreply@example.com` is fine for the console. For real delivery, use a domain you control and configure SPF, DKIM and DMARC. Email providers increasingly reject or spam-filter messages from domains with no authentication. That is an infrastructure task, not a Django setting.

## 6.3 The alert model

The alert is a small rule with an owner, a target, a threshold, a direction and a cooldown marker:

```python
class PriceAlert(models.Model):
    DIRECTION_ABOVE = "above"
    DIRECTION_BELOW = "below"
    DIRECTION_CHOICES = [
        (DIRECTION_ABOVE, "Goes above"),
        (DIRECTION_BELOW, "Goes below"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="price_alerts")
    ticker = models.ForeignKey(Ticker, on_delete=models.CASCADE, related_name="alerts")
    threshold = models.DecimalField(max_digits=12, decimal_places=4)
    direction = models.CharField(max_length=5, choices=DIRECTION_CHOICES,
                                 default=DIRECTION_ABOVE)
    active = models.BooleanField(default=True)
    last_triggered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_crossed_by(self, price):
        if self.direction == self.DIRECTION_ABOVE:
            return price >= self.threshold
        return price <= self.threshold
```

Why `settings.AUTH_USER_MODEL` rather than importing `User` directly? It allows the project to switch to a custom user model without editing every foreign key. It is the documented Django pattern.

`last_triggered_at` is the cooldown. Without it, `check_alerts` would send an email on every run while the price stays above the threshold. With it, the command can skip an alert for a configurable window:

```python
ALERT_COOLDOWN_HOURS = int(os.getenv("ALERT_COOLDOWN_HOURS", "24"))
```

The threshold is a `Decimal`, not a float, for the same reason prices are Decimals. Comparing money as binary floats invites edge cases such as `190.49999999999997 >= 190.50`.

### "Crossed" is doing some work here

The method is called `is_crossed_by`, but it actually answers "is the current price on the alert side of the threshold?" A true crossing alert would need the previous price (or previous evaluation) and would trigger only on the transition from below to above, or above to below. That is a more precise rule and a good extension:

- store `last_observed_price` and `last_side` on the alert;
- evaluate on each run;
- trigger only when `last_side` differs from the current side;
- decide what to do on the first run (probably notify only if already crossed, or wait for a transition).

The tutorial uses the simpler "current price meets the condition" rule so the behaviour is easy to test. Be explicit in the UI and documentation about which rule you implemented. An alert that fires every day while a price stays high is still useful as a reminder, but it is not the same as a one-shot crossing.

## 6.4 The alert form and ownership

The form exposes the ticker, threshold and direction. The user is **not** a form field:

```python
class PriceAlertForm(forms.ModelForm):
    threshold = forms.DecimalField(min_value=Decimal("0.01"), max_digits=12, decimal_places=4)

    class Meta:
        model = PriceAlert
        fields = ("ticker", "threshold", "direction")
```

The view sets the owner:

```python
alert = form.save(commit=False)
alert.user = request.user
alert.save()
```

If the form exposed `user`, a malicious visitor could create an alert for someone else by editing the POST data. Never trust a hidden user id. Set ownership from `request.user`.

Listing alerts uses the same principle:

```python
alerts = request.user.price_alerts.select_related("ticker")
```

`select_related("ticker")` fetches each alert's ticker in the same query, avoiding an N+1 query when the template renders the symbol. Deleting filters by owner:

```python
alert = get_object_or_404(PriceAlert, pk=pk, user=request.user)
```

A user who guesses another user's alert id gets a 404, not a deletion. This is **object-level authorisation**, and it is easy to forget when the URL looks harmless.

Deletion is POST-only via `@require_POST`. A GET link that deletes data is a bug waiting for a crawler.

## 6.5 Challenge 1: the `check_alerts` command

The command is scheduled, not clicked. Run it manually first:

```bash
python manage.py check_alerts
python manage.py check_alerts --dry-run
```

The handler:

1. loads active alerts with `select_related("user", "ticker")`;
2. skips alerts inside the cooldown window;
3. fetches the current quote for each remaining ticker;
4. checks `alert.is_crossed_by(price)`;
5. sends the email;
6. records `last_triggered_at` only after a successful send;
7. catches failures per alert, prints them, and continues;
8. prints a summary.

The core is deliberately boring:

```python
for alert in alerts:
    if alert.last_triggered_at and now - alert.last_triggered_at < cooldown:
        skipped_cooldown += 1
        continue

    try:
        quote = get_current_quote(alert.ticker.symbol)
        price = Decimal(str(quote["price"]))
    except Exception as exc:
        failures += 1
        self.stdout.write(self.style.WARNING(f"Quote failed: {exc}"))
        continue

    if not alert.is_crossed_by(price):
        not_crossed += 1
        continue

    try:
        send_price_alert_email(alert, quote)
    except Exception as exc:
        failures += 1
        self.stdout.write(self.style.WARNING(f"Email failed: {exc}"))
        continue

    alert.last_triggered_at = now
    alert.save(update_fields=["last_triggered_at"])
    sent_count += 1
```

Why update the cooldown **after** sending? If the email fails, the alert should be retried on the next run. If you set `last_triggered_at` before sending, a transient SMTP failure would suppress the alert for 24 hours. Ordering is part of the correctness.

Why catch per alert instead of letting one exception abort the whole command? A single bad address or a provider hiccup should not stop every other user's alert. The summary and exit behaviour let an operator see what happened. In a stricter system, you might return a non-zero exit code when any alert fails, so the scheduler flags the run; the working solution reports the count and continues.

`--dry-run` is not a decoration. It lets an operator see which alerts would fire without sending email or moving the cooldown. Any command that sends messages should have a dry-run mode.

### Scheduling it

On Linux/macOS, cron:

```cron
*/15 * * * * cd /srv/djangofinsim && /srv/djangofinsim/.venv/bin/python manage.py check_alerts >> /var/log/djangofinsim-alerts.log 2>&1
```

On Windows, Task Scheduler can run the same command with the virtual environment's `python.exe`. Section 8 discusses systemd timers and container schedulers. Whatever the scheduler, make the command **idempotent within the cooldown** and make it safe to run manually at the same time as the scheduled run. A database row lock or a "last run" marker can prevent concurrent evaluation if that matters; for this tutorial, the cooldown and the low stakes are enough.

## 6.6 Challenge 2: email the latest prices from the website

The button is a POST form on the dashboard:

```django
<form method="post" action="{% url 'email_prices' %}">
  {% csrf_token %}
  <button type="submit" class="btn">Email me the latest prices</button>
</form>
```

The view is a textbook action endpoint:

```python
@login_required
@require_POST
def email_prices(request):
    if not request.user.email:
        messages.error(request, "Add an email address to your account first.")
        return redirect("stock_list")

    try:
        row_count = send_stock_prices_email(request.user)
    except Exception as exc:
        logger.warning("Could not email prices to user %s: %s", request.user.pk, exc)
        messages.error(request, "We could not send the email. Please try again later.")
    else:
        messages.success(request, f"Prices emailed to {request.user.email}.")
    return redirect("stock_list")
```

`@login_required` prevents anonymous sends. `@require_POST` prevents a crawler or a link preview from triggering an email. `{% csrf_token %}` prevents another site from submitting the form on the user's behalf. The redirect-and-message pattern prevents duplicate submission on refresh.

The mailer builds a plain-text table from the **stored** prices:

```python
for ticker in Ticker.objects.all().order_by("symbol"):
    latest = ticker.prices.first()
    ...
    lines.append(f"{ticker.symbol:<8} {ticker.name:<28} {price:>12} ({observed}, {source})")
```

It reads the database rather than calling Yahoo for every ticker during the web request. That keeps the request fast and predictable. The user can run `fetch_prices` (or the scheduler can) to refresh the data; the email is a snapshot of what the site knows, not a promise of live prices. State that in the email body and the UI.

If you want live quotes in the email, fetch them in a background job and email the result when ready. Do not make the user's browser wait for ten external HTTP requests.

## 6.7 Deliverability, privacy and trust

An email that lands in spam is not a notification. The production basics:

- **Send from a domain you control.** `noreply@example.com` will be rejected or filtered by many providers.
- **SPF** authorises the sending server's IP addresses.
- **DKIM** cryptographically signs the message.
- **DMARC** tells receivers what to do when SPF/DKIM fail and gives you reports.
- **Use a reputable transactional provider** (Postmark, SendGrid, Mailgun, Amazon SES) rather than a local SMTP server. They handle reputation, retries and bounce processing.
- **Handle bounces and complaints.** A hard-bounced address should not be retried forever.
- **Do not include sensitive data** in the subject or in URLs. Email is not encrypted end to end.
- **Include an unsubscribe or management link** for recurring alerts. This tutorial links to `/alerts/`; a real product should make it one click.
- **Rate-limit** alert creation and the email button per user to prevent abuse.
- **Never log** SMTP passwords, full message bodies or email addresses at debug level.

Privacy matters too. A price alert reveals interest in a ticker. Do not expose one user's alerts to another, do not put the alert rule in a public URL, and do not send email to an address the user has not verified. Section 4's email field is a start; verification is the next step.

> **Not investment advice.** Include a short disclaimer in every automated email, as the working solution does. It will not protect you from every regulatory obligation, but it is honest about what the message is.

## 6.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_6/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover:

- alerts triggering for `above` and `below`;
- no email when the threshold is not met;
- cooldown suppression and expiry;
- quote-provider and email-provider failures reported without crashing;
- inactive alerts and `--dry-run`;
- alert page rendering, creation, ownership filtering and POST-only deletion;
- the email-prices button sending a message with locmem email;
- anonymous, GET and CSRF-protected requests;
- missing email addresses and provider failures;
- registration collecting and normalising a required email.

Manual checks:

1. Start the console email backend and register a user with an email.
2. Create an alert for AAPL above a price you know the demo data satisfies.
3. Run `python manage.py check_alerts --dry-run`; confirm it would send.
4. Run `python manage.py check_alerts`; read the email in the terminal.
5. Run it again immediately; confirm the cooldown skips the alert.
6. Press the email-prices button; read the message in the terminal.
7. Set `EMAIL_BACKEND` to a bad host temporarily; confirm the page shows a friendly error rather than a traceback.

> **If you get stuck.** Compare `stocks/models.py`, `stocks/forms.py`, `stocks/views.py`, `stocks/services/mailer.py`, `stocks/management/commands/check_alerts.py` and the alert template with the working solution. The skeleton has the model and templates stubbed, with TODOs for the command and the email service.

## 6.9 Troubleshooting and extensions

**No email appears** — check `EMAIL_BACKEND`. The console backend prints to the terminal running the server or command; the locmem backend stores messages in memory for tests only. Run the command directly and read stdout.

**`SMTPAuthenticationError`** — the username/password is wrong, or the provider requires an app password and TLS. Test the credentials with a mail client before blaming Django.

**The same alert emails every run** — the cooldown is not being saved. Check that `last_triggered_at` is set only after a successful send and that `ALERT_COOLDOWN_HOURS` is greater than the scheduler interval.

**The button returns 405** — it is a GET link, or the URLconf points at the wrong view. Use a POST form.

**Emails go to spam** — configure SPF, DKIM and DMARC, use a reputable provider, and avoid link-heavy messages. This is not a code bug you can fix with a header.

**Extend it.** Add alert pausing and resuming. Add a verification email on registration. Add a "test email" button in development. Add a true crossing rule with a stored previous side. Add per-user daily digest instead of one email per alert. Add an unsubscribe token. Add a delivery log model recording alert id, recipient, status and timestamp, and expose it in the admin.
