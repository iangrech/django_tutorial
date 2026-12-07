# Deploying DjangoFinSim (Section 9)

This directory contains production deployment assets for the cumulative
DjangoFinSim app. The app itself is a normal Django/WSGI project; only the
environment, TLS proxy and process manager change between operating systems.

```
Browser --HTTPS--> Nginx (TLS, port 443)
                       |
                       | HTTP, 127.0.0.1:8000
                       v
                 gunicorn (Django + WhiteNoise)
                       |
                       v
                  PostgreSQL 16
```

WhiteNoise serves collected static files from gunicorn, so Nginx does not need
a shared static directory (the optional `/static/` location only adds caching
headers). The health endpoint is `GET /healthz/`; it returns HTTP 200 with
`{"status":"ok","database":"ok"}` or HTTP 503 when the database check fails.

## Files

| File | Purpose |
| --- | --- |
| `Dockerfile` | Python 3.12 image, non-root user, `collectstatic` at build, gunicorn |
| `docker-compose.prod.yml` | PostgreSQL + web; web bound to `127.0.0.1:8000` |
| `deploy/entrypoint.sh` | Runs `migrate` then execs gunicorn |
| `deploy/nginx.conf` | HTTP->HTTPS redirect, TLS server block, ACME webroot |
| `deploy/djangofinsim.service` | systemd unit for bare-metal Gunicorn |
| `.env.production.example` | Every production environment variable |
| `.dockerignore` | Keeps secrets, SQLite files and caches out of the image |

## Environment and secrets

Start from the template and fill in real values:

```bash
cp .env.production.example .env.production
chmod 600 .env.production
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Required in production (i.e. `DJANGO_DEBUG=0` and `USE_SQLITE` unset):

- `DJANGO_SECRET_KEY` - the app refuses to start without it.
- `DJANGO_ALLOWED_HOSTS` - comma-separated hostnames, e.g. `stocks.example.com`.
- `POSTGRES_PASSWORD` - a strong password.
- `DJANGO_CSRF_TRUSTED_ORIGINS` - e.g. `https://stocks.example.com`.

Recommended:

```dotenv
DJANGO_SECURE_SSL_REDIRECT=1
DJANGO_SECURE_COOKIES=1
DJANGO_HSTS_SECONDS=31536000
DJANGO_HSTS_INCLUDE_SUBDOMAINS=1
DJANGO_HSTS_PRELOAD=0
DJANGO_TRUST_PROXY_HEADERS=1
```

`DJANGO_SECURE_SSL_REDIRECT=1` makes Django redirect HTTP to HTTPS. When Nginx
already does the redirect (as in `nginx.conf`), this is a second safety net.
Only enable HSTS once you are certain HTTPS works for every subdomain; start
with a small `DJANGO_HSTS_SECONDS` (for example `300`) while testing.

Never commit `.env.production`, database passwords, certificate private keys or
`DJANGO_SECRET_KEY`. The provided `.gitignore` excludes the usual suspects.

## Linux (Ubuntu + Nginx + Gunicorn) - recommended

### 1. Packages and service user

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip postgresql nginx certbot \
    python3-certbot-nginx
sudo useradd --system --create-home --shell /usr/sbin/nologin djangofinsim
```

### 2. Code, virtualenv and dependencies

```bash
sudo mkdir -p /srv/djangofinsim && sudo chown djangofinsim:www-data /srv/djangofinsim
sudo -u djangofinsim git clone <your-repo-url> /srv/djangofinsim
cd /srv/djangofinsim
sudo -u djangofinsim python3 -m venv .venv
sudo -u djangofinsim .venv/bin/pip install --upgrade pip
sudo -u djangofinsim .venv/bin/pip install -r requirements.txt
```

### 3. Environment file

```bash
sudo mkdir -p /etc/djangofinsim
sudo cp .env.production.example /etc/djangofinsim/djangofinsim.env
sudo chmod 600 /etc/djangofinsim/djangofinsim.env
sudo editor /etc/djangofinsim/djangofinsim.env
```

For a host install, leave `POSTGRES_HOST=127.0.0.1` and create the database:

```bash
sudo -u postgres psql <<'SQL'
CREATE USER djangofinsim WITH PASSWORD 'replace-me';
CREATE DATABASE djangofinsim OWNER djangofinsim;
SQL
```

### 4. Migrate, collect static and smoke-test

```bash
cd /srv/djangofinsim
sudo -u djangofinsim env $(cat /etc/djangofinsim/djangofinsim.env | xargs) .venv/bin/python manage.py migrate --noinput
sudo -u djangofinsim env $(cat /etc/djangofinsim/djangofinsim.env | xargs) .venv/bin/python manage.py collectstatic --noinput
sudo -u djangofinsim env $(cat /etc/djangofinsim/djangofinsim.env | xargs) .venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
# in another shell:
curl -i http://127.0.0.1:8000/healthz/
```

For day-to-day use, load the environment via systemd rather than `xargs` on a
file (values with spaces break the above shortcut).

### 5. Certificate first, then systemd + Nginx

The Nginx config references certificate files, so Nginx will not start until
they exist. On a fresh server, obtain the first certificate *before* enabling
TLS. Use the Section 10 script in standalone mode with Nginx stopped:

```bash
# DNS for your domain must already point at this server; port 80 must be free.
sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
     /path/to/sourcecode/section_10/working_solution/generate_certificate.sh --standalone
```

(If you already have a certificate, skip that command. The webroot renewal
flow in Section 10 is fine once Nginx is running.)

Then install the app service and Nginx:

```bash
sudo cp deploy/djangofinsim.service /etc/systemd/system/djangofinsim.service
sudo systemctl daemon-reload
sudo systemctl enable --now djangofinsim
sudo systemctl status djangofinsim

sudo cp deploy/nginx.conf /etc/nginx/sites-available/djangofinsim
sudo ln -s /etc/nginx/sites-available/djangofinsim /etc/nginx/sites-enabled/djangofinsim
sudo rm -f /etc/nginx/sites-enabled/default
# edit server_name and the certificate paths first
sudo nginx -t && sudo systemctl reload nginx
```

Update the `ssl_certificate*` paths in `nginx.conf` if your domain differs.
Open ports 80 and 443 in the firewall (and any cloud security group):

```bash
sudo ufw allow 'Nginx Full'
```

For renewals, switch to webroot validation so Nginx can keep serving port 80:
create `/var/www/certbot`, point the Nginx ACME location there (already in
`deploy/nginx.conf`), and run certbot with `WEBROOT=/var/www/certbot`.

Renewal: `certbot renew --dry-run`, then `systemctl reload nginx` in the
deploy hook. Check `systemctl list-timers | grep certbot`.

### 6. Application updates

```bash
cd /srv/djangofinsim
sudo -u djangofinsim git pull
sudo -u djangofinsim .venv/bin/pip install -r requirements.txt
sudo -u djangofinsim env $(cat /etc/djangofinsim/djangofinsim.env | xargs) .venv/bin/python manage.py migrate --noinput
sudo -u djangofinsim env $(cat /etc/djangofinsim/djangofinsim.env | xargs) .venv/bin/python manage.py collectstatic --noinput
sudo systemctl restart djangofinsim
```

## Docker Compose (Linux/macOS/Windows with Docker)

```bash
cp .env.production.example .env.production
# edit .env.production: set secrets, host, and DJANGO_ALLOWED_HOSTS
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps
curl http://127.0.0.1:8000/healthz/
docker compose -f docker-compose.prod.yml logs -f web
```

Then point Nginx at `127.0.0.1:8000` (the `deploy/nginx.conf` upstream already
does). On a Docker host, installing Nginx on the host is the simplest TLS
terminator; alternatively add an Nginx container and join it to the same
network. Keep port 8000 bound to localhost so clients cannot bypass TLS.

Migrations run automatically in `deploy/entrypoint.sh`. If you run several web
replicas, disable that and run migrations once as a separate release job.

## Windows (Waitress/IIS or Nginx for Windows)

PostgreSQL and Python run natively; WhiteNoise handles static files.

1. Install Python 3.12, PostgreSQL and (for IIS) the IIS + ARR + URL Rewrite
   features.
2. Create a virtualenv and install `requirements.txt` **plus** Waitress:
   `pip install waitress`.
3. Set environment variables for the service account (`setx /M` or the IIS
   application's environment). At minimum `DJANGO_SETTINGS_MODULE`,
   `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `POSTGRES_*` and
   `DJANGO_SECURE_*`.
4. Run `python manage.py migrate` and `python manage.py collectstatic`.
5. Start Waitress (no gunicorn on Windows):

   ```bat
   .venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
   ```

   Keep it running as a Windows service with NSSM or Task Scheduler. Example
   NSSM install: `nssm install DjangoFinSim C:\djangofinsim\.venv\Scripts\waitress-serve.exe`
   with arguments `--listen=127.0.0.1:8000 config.wsgi:application` and the
   project directory as startup directory.
6. Terminate TLS with IIS + ARR (reverse proxy to `127.0.0.1:8000`) or Nginx
   for Windows using `deploy/nginx.conf` adapted to Windows paths. IIS needs a
   URL Rewrite rule plus ARR proxy enabled; set
   `X-Forwarded-Proto: https` so Django sees HTTPS. IIS can bind the PFX from
   Section 10's `wacs.exe`; Nginx uses the PEM `fullchain.pem`/`privkey.pem`.
7. Open inbound TCP 80/443 only; keep 8000 on localhost.
8. Back up with `pg_dump` from Task Scheduler (see below).

## macOS (launchd + gunicorn + Nginx)

Homebrew paths are examples; choose the architecture that fits your host.

```bash
brew install postgresql@16 nginx
brew services start postgresql@16
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
```

Use `deploy/nginx.conf` with `ssl_certificate` pointing at the paths produced
by Section 10's script (`certs/localhost.pem` for mkcert, or the certbot live
directory). For a persistent install, create
`~/Library/LaunchAgents/com.example.djangofinsim.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.example.djangofinsim</string>
  <key>ProgramArguments</key>
  <array>
    <string>/Users/you/djangofinsim/.venv/bin/gunicorn</string>
    <string>config.wsgi:application</string>
    <string>--bind</string><string>127.0.0.1:8000</string>
    <string>--workers</string><string>3</string>
  </array>
  <key>WorkingDirectory</key><string>/Users/you/djangofinsim</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>DJANGO_SETTINGS_MODULE</key><string>config.settings</string>
    <key>DJANGO_SECRET_KEY</key><string>load-from-a-secure-store</string>
  </dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>/Users/you/Library/Logs/djangofinsim.log</string>
  <key>StandardErrorPath</key><string>/Users/you/Library/Logs/djangofinsim.err.log</string>
</dict></plist>
```

Load it with `launchctl load ~/Library/LaunchAgents/com.example.djangofinsim.plist`.
Do not put real secrets in a world-readable plist; use a protected environment
file or macOS Keychain. Nginx can be started with `brew services start nginx`.

macOS is fine for a demo/internal deployment. For a public production site,
prefer a Linux server or a managed platform.

## Backups and restore

Back up PostgreSQL, not the SQLite demo file:

```bash
# Nightly dump, 14-day retention (run from cron/systemd timer/Task Scheduler)
pg_dump --format=custom --no-owner --file="/var/backups/djangofinsim-$(date +%F).dump" "$DATABASE_URL"
find /var/backups -name 'djangofinsim-*.dump' -mtime +14 -delete
```

Restore into a fresh database:

```bash
createdb djangofinsim_restore
pg_restore --no-owner --dbname=djangofinsim_restore /var/backups/djangofinsim-2026-01-01.dump
```

Also back up `.env.production`/`/etc/djangofinsim/djangofinsim.env` in a secrets manager
(not in the same bucket as the dump) and store certificates/keys securely.
Test a restore before you need it. Static files are reproducible with
`collectstatic`; uploaded media (none in this project) must be backed up
separately if added later.

## Health checks and monitoring

- `GET /healthz/` - 200 when Django can run `SELECT 1`.
- Docker: the image and compose service define a matching `HEALTHCHECK`.
- systemd: `systemctl status djangofinsim`, `journalctl -u djangofinsim -f`.
- Nginx: `/var/log/nginx/djangofinsim.error.log`.
- Add uptime monitoring against `/healthz/` over HTTPS and alert on non-200.

## Security checklist

- [ ] `DEBUG=0`, unique `DJANGO_SECRET_KEY`, strong database password.
- [ ] `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` contain only real hostnames.
- [ ] HTTPS everywhere; HTTP redirects to HTTPS; HSTS tested before preload.
- [ ] Security headers set by Django and/or Nginx.
- [ ] Database and app ports not exposed publicly (8000 bound to localhost).
- [ ] `collectstatic` run and WhiteNoise serving `/static/`.
- [ ] Backups scheduled and restore tested.
- [ ] TLS certificate renewal timer active and monitored.
- [ ] `curl -I https://your-host/healthz/` returns 200 and HSTS headers.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| 400 Bad Request | `DJANGO_ALLOWED_HOSTS` contains the exact Host header |
| 403 CSRF | `DJANGO_CSRF_TRUSTED_ORIGINS` includes the full `https://` origin |
| Redirect loop | Only one layer redirects, or set `DJANGO_TRUST_PROXY_HEADERS=1` behind Nginx |
| Static files 404 | Ran `collectstatic`? `STATIC_ROOT` present? WhiteNoise in `MIDDLEWARE`? |
| `ImproperlyConfigured: DJANGO_SECRET_KEY` | Set the key in the environment, not only in a shell you left |
| 502 from Nginx | `curl 127.0.0.1:8000/healthz/`; check `journalctl -u djangofinsim` |
| Database connection refused | `pg_isready`, `POSTGRES_HOST/PORT`, firewall, container health |
