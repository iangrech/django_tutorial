# Section 9 — Open to the World: Deploying on a Public Webserver

> **The brief.** Take the observatory out of `runserver` and put it on the public internet. Run Django behind Gunicorn, put Nginx in front for TLS, serve static files, use PostgreSQL, keep secrets out of code, add health checks and backups, and obtain a signed certificate on Linux, macOS and Windows.

Up to now the site has been a well-kept secret on `127.0.0.1`. A public deployment is not one command; it is a set of promises: the process restarts, the database survives a reboot, the certificate renews, static files load, secrets are not in Git, and an error page does not reveal the source code. This section walks through the production shape and gives you the artefacts to reproduce it. The certificate challenge is developed in depth in Section 10.

![Figure 15 — The public route: browser → TLS → Nginx → Gunicorn → Django → PostgreSQL.](images/fig11_deploy.png)

*Figure 15 — The public route: browser → TLS → Nginx → Gunicorn → Django → PostgreSQL.*

## 9.1 What changes when the site is public

`runserver` is a development server. It is single-process-ish, reloads on change, serves static files itself, is not hardened, and prints tracebacks. None of that belongs on the internet.

| Concern | Development | Production |
|---|---|---|
| App server | `manage.py runserver` | Gunicorn (Linux/macOS) or Waitress (Windows) |
| Reverse proxy | none | Nginx (TLS, buffering, static caching) |
| Database | SQLite or local Postgres | Managed or dedicated PostgreSQL |
| Static files | Django dev server | WhiteNoise or Nginx |
| Debug | `True` | `False` |
| Secrets | hard-coded dev key | environment/secret manager |
| HTTPS | optional | required |
| Process supervision | your terminal | systemd, Docker, launchd, Windows Service |
| Logs | terminal | journald, Docker logs, files, aggregator |
| Backups | none | automated, tested restore |
| Health check | none | `/healthz/` |

The application code barely changes. The environment, process model and perimeter change completely.

## 9.2 Settings from the environment

The Section 9 project makes `DEBUG` off by default and refuses to start without a real secret outside a demo:

```python
USE_SQLITE = env_bool("USE_SQLITE", False)
DEBUG = env_bool("DJANGO_DEBUG", False)

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "").strip()
if not SECRET_KEY:
    if DEBUG or USE_SQLITE:
        SECRET_KEY = "django-insecure-section8-tests-only-not-for-production"
    else:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY is required when DEBUG=0.")
```

Host and proxy settings are explicit:

```python
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

A reverse proxy terminates TLS and forwards HTTP to Gunicorn. Without `SECURE_PROXY_SSL_HEADER`, Django sees the request as HTTP and may redirect forever or refuse secure cookies. The `X-Forwarded-Proto` header must be set by **your** proxy, and the app must not be directly reachable from the internet, or a client can spoof it.

Generate a secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Put it in `/etc/djangofinsim/djangofinsim.env` with mode `600`, or in a secret manager. Do not email it, paste it into a ticket, or commit `.env.production`.

## 9.3 Gunicorn: the application server

Gunicorn is a pre-fork WSGI server. It starts worker processes and a master process that supervises them:

```bash
gunicorn config.wsgi:application \
  --bind 127.0.0.1:8000 \
  --workers 3 \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
```

Rules of thumb:

- **Workers:** start with `2 × CPU cores + 1`, then measure. Each worker is a separate Python process with its own memory. A chart-heavy page uses more memory than a JSON endpoint.
- **Timeout:** 60 seconds is generous for this app. Do not set it so low that a slow email or database query is killed mid-request.
- **Bind:** bind to `127.0.0.1` when Nginx is on the same host. Bind to `0.0.0.0` only inside a container network, never directly to the public internet.
- **Logs:** stdout/stderr, so systemd/journald or Docker collects them. Do not write application logs to a file inside the container.
- **Reload:** `SIGHUP` gracefully reloads workers. `systemctl reload djangofinsim` or `kill -HUP <master>`.

Gunicorn is not a process supervisor. If it dies, something must restart it. That is systemd's job on Linux, Docker's restart policy in a container, launchd on macOS, and a Windows service wrapper on Windows.

The provided `deploy/djangofinsim.service`:

```ini
[Unit]
Description=DjangoFinSim Django app (gunicorn)
After=network.target postgresql.service

[Service]
Type=simple
User=djangofinsim
Group=www-data
WorkingDirectory=/srv/djangofinsim
EnvironmentFile=/etc/djangofinsim/djangofinsim.env
ExecStart=/srv/djangofinsim/.venv/bin/gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 --workers 3 --timeout 60 \
    --access-logfile - --error-logfile -
ExecReload=/bin/kill -s HUP $MAINPID
Restart=on-failure
RestartSec=5
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

Install it:

```bash
sudo cp deploy/djangofinsim.service /etc/systemd/system/djangofinsim.service
sudo systemctl daemon-reload
sudo systemctl enable --now djangofinsim
sudo systemctl status djangofinsim
journalctl -u djangofinsim -f
```

`PrivateTmp=true` gives the service a private `/tmp`, which is good for isolation but means Matplotlib's cache directory must be writable inside that namespace. The chart service sets `MPLCONFIGDIR` to a temporary directory, so it is. If you add file uploads or a local cache, give the service a proper `StateDirectory` or a writable path.

## 9.4 Nginx: TLS, headers and static files

Nginx faces the internet on 80 and 443. It terminates TLS, redirects HTTP, proxies to Gunicorn, and can add security headers.

The provided configuration has two server blocks:

```nginx
upstream djangofinsim_app {
    server 127.0.0.1:8000;
    keepalive 16;
}

server {
    listen 80;
    listen [::]:80;
    server_name djangofinsim.example.com;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
        default_type "text/plain";
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name djangofinsim.example.com;

    ssl_certificate     /etc/letsencrypt/live/djangofinsim.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/djangofinsim.example.com/privkey.pem;

    location / {
        proxy_pass http://djangofinsim_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }
}
```

Key details:

- **Port 80 stays open** for ACME HTTP-01 challenges and the redirect. Do not close it just because the site is HTTPS-only; certificate renewal needs it unless you use DNS-01.
- **`X-Forwarded-Proto $scheme`** tells Django whether the original request was HTTP or HTTPS. This is what pairs with `SECURE_PROXY_SSL_HEADER`.
- **`Host $host`** preserves the hostname so `ALLOWED_HOSTS` and absolute URLs work.
- **`X-Forwarded-For`** preserves the client address for logs and rate limiting. Trust it only from a proxy you control.
- **`ssl_certificate`** points at `fullchain.pem` (leaf plus intermediates), not the leaf alone. A missing intermediate causes trust errors on some clients.
- **TLS 1.2/1.3 only.** Older protocols are deprecated. Let the library choose modern ciphers; `ssl_prefer_server_ciphers off` is appropriate for TLS 1.3.
- **HSTS** is set by Nginx in the example and can also be set by Django. Enable it in one place to avoid conflicting values. Start with a short max-age while testing.

Test the config before reloading:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

WhiteNoise serves collected static files from Gunicorn, so Nginx does not need a shared static directory. The optional `/static/` location only adds a cache header. If you prefer Nginx to serve files directly, set `STATIC_ROOT`, run `collectstatic`, and use `alias /srv/djangofinsim/staticfiles/;` with an appropriate `try_files`. Do not do both and wonder which one is serving the file.

## 9.5 Docker

The project includes a production `Dockerfile` and `docker-compose.prod.yml`:

```bash
cp .env.production.example .env.production
# edit secrets, domain, allowed hosts
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps
curl -i http://127.0.0.1:8000/healthz/
```

The Dockerfile:

- uses `python:3.12-slim`;
- creates a non-root `app` user;
- installs requirements;
- runs `collectstatic` at build time with a throwaway key;
- exposes 8000;
- has a health check that calls `/healthz/`;
- runs `deploy/entrypoint.sh`, which applies migrations and then `exec`s Gunicorn.

The web port is bound to `127.0.0.1:8000`, not `0.0.0.0`, so clients cannot bypass Nginx. Put Nginx on the host or in front of the Compose network.

Two container cautions:

- **Migrations at startup** are convenient for one instance and dangerous for several. With multiple replicas, run migrations once as a release job, then start the web replicas.
- **The database volume is the only persistent state.** Back it up. Do not use `docker compose down -v` on a production host.

## 9.6 Windows and macOS

The stack is the same; the process supervisor changes.

**Windows.** Gunicorn does not run on Windows. Use **Waitress**:

```bat
.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
```

Keep it running with NSSM or Task Scheduler. Terminate TLS with IIS + ARR (reverse proxy) or Nginx for Windows. Bind only 80/443 publicly; keep 8000 on localhost. PostgreSQL runs as a Windows service.

**macOS.** Gunicorn works. Use `launchd` for persistence (the deploy README includes a plist example) and Nginx from Homebrew for TLS. macOS is fine for a demo or internal deployment; a public production site is usually cheaper and easier to operate on Linux or a managed platform.

**All three.** The application's environment variables, database schema, Gunicorn/WSGI entry point and certificate files are the same concepts. Only the service manager and TLS terminator differ.

## 9.7 Challenge 1: obtain a signed certificate

A **signed certificate** is a file that binds a public key to a domain name and is signed by a certificate authority (CA) the browser trusts. It is not enough to encrypt traffic; the signature is what makes the padlock meaningful. A self-signed certificate encrypts, but every browser shows a warning because no public CA vouches for it.

There are two useful paths:

| Path | Use it for | Trust |
|---|---|---|
| Let's Encrypt / ACME | A real public domain | Publicly trusted, free, 90-day certificates, renew automatically |
| mkcert | Local development | Trusted only on machines where you installed the local CA |
| Win-acme (Windows) | A real public domain on Windows/IIS | Publicly trusted (uses Let's Encrypt) |

### Prerequisites for a public certificate

1. A **domain** you control, for example `stocks.example.com`.
2. A **DNS A/AAAA record** pointing to the server's public IP.
3. Ports **80 and 443** open in the firewall and any cloud security group.
4. Nginx (or IIS) able to serve `/.well-known/acme-challenge/` on port 80.
5. A valid email address for expiry notices.

Check DNS before requesting a certificate:

```bash
dig +short stocks.example.com
curl -I http://stocks.example.com/.well-known/acme-challenge/test
```

If DNS points elsewhere or port 80 is blocked, the challenge fails. No certificate tool can fix that.

### Linux: Certbot with Nginx

```bash
sudo apt update
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d stocks.example.com --email you@example.com --agree-tos --redirect
```

Certbot edits the Nginx configuration to add the certificate and HTTP→HTTPS redirect, then reloads Nginx. Test renewal:

```bash
sudo certbot renew --dry-run
systemctl list-timers | grep certbot
```

The certificate lives under `/etc/letsencrypt/live/stocks.example.com/`:

- `fullchain.pem` — leaf + intermediates, use for `ssl_certificate`;
- `privkey.pem` — private key, keep secret;
- `chain.pem` — intermediates, used for OCSP/stapling.

If you prefer the webroot method (no Nginx plugin), use:

```bash
sudo certbot certonly --webroot -w /var/www/certbot \
  -d stocks.example.com --email you@example.com --agree-tos
```

and reload Nginx in a deploy hook.

### macOS: Certbot

Homebrew can install Certbot:

```bash
brew install certbot
sudo certbot certonly --standalone -d stocks.example.com \
  --email you@example.com --agree-tos
```

`--standalone` starts a temporary listener on port 80, so stop any other server on that port first. For a local development certificate, use mkcert instead:

```bash
brew install mkcert
mkcert -install
mkcert -cert-file certs/localhost.pem -key-file certs/localhost-key.pem localhost 127.0.0.1 ::1
```

Point Nginx at those files for local HTTPS. The browser trusts it only because mkcert installed its local root CA on this machine. Do not distribute that root CA or use these certificates on a public site.

### Windows: Win-acme

[Win-acme](https://www.win-acme.com/) is a Windows ACME client. Download `wacs.exe` and run it as Administrator:

```bat
wacs.exe --target manual --host stocks.example.com ^
  --emailaddress you@example.com --accepttos ^
  --store pemfiles --pemfilespath C:\certs\djangofinsim
```

For IIS, use the interactive menu (`wacs.exe`) and choose the IIS site. Win-acme creates a scheduled task for renewal and can install the certificate into the Windows certificate store. Point IIS HTTPS binding or Nginx at the resulting PEM/PFX. Verify:

```bat
openssl x509 -in C:\certs\djangofinsim\stocks.example.com-chain.pem -noout -subject -issuer -dates
```

For local development on Windows, mkcert works too (install it with Chocolatey or Scoop):

```bat
mkcert -install
mkcert -cert-file certs\localhost.pem -key-file certs\localhost-key.pem localhost 127.0.0.1
```

### Install and verify

After obtaining the certificate, update Nginx:

```nginx
ssl_certificate     /etc/letsencrypt/live/stocks.example.com/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/stocks.example.com/privkey.pem;
```

Then:

```bash
sudo nginx -t && sudo systemctl reload nginx
curl -I https://stocks.example.com/
openssl s_client -connect stocks.example.com:443 -servername stocks.example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates
```

The `curl` should return 200 or a login redirect over HTTPS, not a certificate error. The `openssl` output should show your domain as the subject and a public CA as the issuer.

The working certificate scripts and a deeper troubleshooting walkthrough are in Section 10. That section's `generate_certificate.sh` supports Let's Encrypt and mkcert modes, and its Windows `.cmd` wraps Win-acme.

## 9.8 Health checks, static files and backups

**Health check.** `/healthz/` runs `SELECT 1` and returns 200 JSON when the database is reachable, 503 otherwise. It must not reveal exception details or require login. Use it from Docker, systemd, a load balancer and an external uptime monitor.

**Static files.** `collectstatic` gathers app and project static files into `STATIC_ROOT`. WhiteNoise serves them with cache-friendly headers. Run it on every deploy after pulling code. If Nginx serves them instead, make sure the path and permissions are correct after each release.

**Backups.** Back up PostgreSQL with `pg_dump`, not the SQLite demo file:

```bash
pg_dump --format=custom --no-owner \
  --file="/var/backups/djangofinsim-$(date +%F).dump" "$DATABASE_URL"
```

Retain more than one day, store off-host, encrypt, and **test a restore**. A backup that has never been restored is a hope, not a backup. Back up the environment file and certificate private keys separately in a secret manager; do not put them in the same bucket as the database dump.

**Logs.** Django logs to stdout; Nginx has its own access/error logs. Collect them centrally if you run more than one host. Never log secrets or full request bodies containing passwords.

## 9.9 Security checklist and go-live

Before the first public request:

- [ ] `DJANGO_DEBUG=0`, unique `DJANGO_SECRET_KEY`, strong database password.
- [ ] `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` contain only the real hostnames.
- [ ] HTTPS works, HTTP redirects to HTTPS, and HSTS has been tested at a short max-age first.
- [ ] Secure cookies are on; `SECURE_PROXY_SSL_HEADER` is set and only trusted from the proxy.
- [ ] Admin is protected; staff accounts use strong passwords and ideally 2FA at the proxy or SSO layer.
- [ ] `/healthz/` is monitored and `/admin/` is not exposed more widely than necessary.
- [ ] Static files load with `DEBUG=False`; 404 and 500 pages are branded, not tracebacks.
- [ ] Backups run and a restore has been tested.
- [ ] Certificate renewal is scheduled and monitored (an expiry is an outage).
- [ ] Rate limits exist for login and expensive endpoints. Django itself has no rate limiter; use Nginx `limit_req`, a WAF, or a package such as `django-axes`.
- [ ] Dependencies are pinned and scanned for vulnerabilities.
- [ ] There is a rollback plan: previous release, database migration reversibility, certificate fallback.

Run:

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
python manage.py check --deploy
```

`check --deploy` is a starting point, not a certificate of security. It cannot see your DNS, firewall, Nginx configuration or backup policy.

## 9.10 Troubleshooting and extensions

**502 Bad Gateway from Nginx** — Gunicorn is down, bound to the wrong address, or timed out. Check `systemctl status djangofinsim`, `journalctl -u djangofinsim`, and `curl http://127.0.0.1:8000/healthz/`.

**Static files are unstyled in production** — you did not run `collectstatic`, or `STATIC_ROOT`/WhiteNoise is misconfigured. Check `python manage.py findstatic css/styles.css --verbosity 2`.

**CSRF verification failed after deployment** — `CSRF_TRUSTED_ORIGINS` is missing the HTTPS origin, or the proxy is not forwarding `Host`/`X-Forwarded-Proto` correctly.

**Redirect loop** — `SECURE_SSL_REDIRECT` is on and Django does not know the request is HTTPS. Set `SECURE_PROXY_SSL_HEADER` and the proxy header; do not turn off HTTPS.

**Certificate renews but the browser shows the old one** — Nginx was not reloaded after renewal, or the `ssl_certificate` path points at a different file. Check the deploy hook and `openssl s_client`.

**Database connection exhaustion** — `CONN_MAX_AGE` keeps connections alive; with many Gunicorn workers this can exceed PostgreSQL's limit. Use a pooler (PgBouncer) or tune the limits.

**Extend it.** Add a CI pipeline that runs tests and `check --deploy` on every push. Add a staging environment with a staging certificate. Add Sentry or another error tracker. Add structured JSON logs. Add PgBouncer. Add a CDN for static files. Add a status page. Add a blue/green or rolling deployment. Add an infrastructure-as-code definition (Terraform, Ansible) so the server is reproducible.
