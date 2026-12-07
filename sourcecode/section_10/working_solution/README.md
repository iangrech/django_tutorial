# Section 10 - Signed certificates

Scripts that obtain and explain TLS certificates for the DjangoFinSim deployment:

| File | Platform | Purpose |
| --- | --- | --- |
| `generate_certificate.sh` | Linux / macOS | Let's Encrypt (certbot) or local development (mkcert) |
| `generate_certificate.cmd` | Windows | Let's Encrypt (win-acme) or local development (mkcert) |

Nothing is installed automatically. Both scripts check for their tools and
print install guidance if something is missing.

## Quick start

### Public certificate on Linux (webroot)

```bash
# One-time: install certbot yourself.
sudo apt update && sudo apt install -y certbot

# Serve the ACME challenge directory from Nginx (see the snippet below).
sudo mkdir -p /var/www/certbot

sudo DOMAIN=stocks.example.com \
     EMAIL=admin@example.com \
     WEBROOT=/var/www/certbot \
     ./generate_certificate.sh
```

> **Fresh-server bootstrap.** Webroot validation needs a running web server, but
> an Nginx config that references a not-yet-existing certificate will not
> start. For the very first certificate either (a) use `--standalone` with
> Nginx stopped, then install the TLS config, or (b) serve a temporary
> HTTP-only Nginx config (or a Python `http.server` in `WEBROOT`) for the
> challenge. After the certificate exists, webroot renewals work normally.

Output (default certbot config directory):

```text
/etc/letsencrypt/live/stocks.example.com/fullchain.pem  <- Nginx ssl_certificate
/etc/letsencrypt/live/stocks.example.com/privkey.pem    <- Nginx ssl_certificate_key
/etc/letsencrypt/live/stocks.example.com/chain.pem
/etc/letsencrypt/live/stocks.example.com/cert.pem
```

Use `fullchain.pem`, not `cert.pem`, on a public server: it includes the
intermediate certificate the browser needs.

### Public certificate with standalone validation

```bash
sudo systemctl stop nginx          # port 80 must be free
sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
     ./generate_certificate.sh --standalone
sudo systemctl start nginx
```

### Test without issuing a real certificate

```bash
sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
     WEBROOT=/var/www/certbot \
     ./generate_certificate.sh --staging --dry-run
```

The staging CA is untrusted by browsers and does not consume production rate
limits. Staging certificates are stored under the separate
`live/djangofinsim.example.com-staging/` name so they cannot overwrite a production
certificate. Remove `--staging` for the real certificate.

### Local development certificate

```bash
./generate_certificate.sh --mode mkcert
# or: DEV_DOMAIN=djangofinsim.local ./generate_certificate.sh --mode local
```

This writes `certs/local-dev.pem` and `certs/local-dev-key.pem`. The certificate
is trusted only on machines that trust mkcert's local CA. It is **not** a
publicly trusted certificate.

### Windows

Edit the CONFIGURATION block at the top of `generate_certificate.cmd` (domain,
email, webroot, paths), then run it from an elevated Command Prompt:

```bat
generate_certificate.cmd
```

For local development set `MODE=mkcert` and run it from a normal prompt.

## Certificate chain, in one minute

A TLS certificate is not a single file:

```text
Root CA (ISRG Root X1 / mkcert rootCA.pem)
   |
Intermediate CA (Let's Encrypt R3 / mkcert intermediate)
   |
Leaf certificate (CN/SAN = stocks.example.com)
```

- **Leaf** (`cert.pem`) is your domain's certificate.
- **Intermediate** (`chain.pem`) links the leaf to a root.
- **Root** is shipped with operating systems and browsers.
- **Full chain** (`fullchain.pem`) = leaf + intermediate. Servers should send
  this so clients can build a path to a trusted root.
- **Private key** (`privkey.pem`) must never leave the server. The public key in
  the certificate must match it.

Browsers do not trust a leaf merely because a server sent it. They verify the
signature chain up to a root in their trust store and check the hostname,
validity dates, key usage and revocation information.

mkcert inserts a locally generated root CA into your development machine's
trust store, so its certificates work locally but nowhere else.

## ACME and DNS prerequisites

Let's Encrypt uses ACME. For a normal certificate request the flow is:

1. The client creates an account and an order for `DOMAIN`.
2. The CA returns one or more challenges. `certbot certonly` uses HTTP-01 by
   default: the CA fetches `http://DOMAIN/.well-known/acme-challenge/<token>`.
3. Certbot writes the token under the webroot (or starts a temporary server on
   port 80 in standalone mode).
4. Let's Encrypt validates the token, signs the certificate and certbot stores
   the files.

Therefore:

- **DNS first.** `DOMAIN` needs an A (IPv4) and/or AAAA (IPv6) record pointing
  at the public IP of this server. Do not use a CDN/proxy that answers the
  challenge from a different origin.
- **Port 80 must reach the challenge.** Open it in the firewall/security group
  and make sure no other virtual host swallows the request.
- **Port 443 should be open** for clients once the certificate is installed.
- **One hostname per run.** Add SANs by extending the script (or using
  certbot's `-d` repeatedly); wildcard certificates require DNS-01 and are out
  of scope here.
- **Clock and TLS must be correct.** A badly skewed clock causes validation
  errors.

For webroot mode, Nginx should have:

```nginx
location /.well-known/acme-challenge/ {
    root /var/www/certbot;
    default_type "text/plain";
}
```

The `deploy/nginx.conf` in Section 9 already contains this block. For standalone
mode, stop the web server while certbot runs, then start it again.

## `generate_certificate.sh`

```text
Usage: sudo ./generate_certificate.sh [options]

  --mode letsencrypt   certbot / public certificate (default)
  --mode mkcert        local development certificate
  --domain DOMAIN      or DOMAIN env var
  --email EMAIL        or EMAIL env var
  --webroot DIR        or WEBROOT env var
  --standalone         bind port 80 instead of using a webroot
  --staging            Let's Encrypt staging CA
  --dry-run            test issuance without saving a certificate
  --config-dir DIR     certbot config directory (default /etc/letsencrypt)
  --yes                install mkcert's CA without prompting
```

Environment variables: `MODE`, `DOMAIN`, `EMAIL`, `WEBROOT`, `STANDALONE`,
`STAGING`, `DRY_RUN`, `ASSUME_YES`, `CERTBOT_CONFIG_DIR`, `CERTS_DIR`,
`DEV_DOMAIN`.

Behaviour:

- `set -euo pipefail`; errors stop the script.
- Re-runs are safe: certbot uses `--keep-until-expiring` and reuses a valid
  certificate; mkcert overwrites its local outputs.
- The script prints every certificate path and a short OpenSSL summary.
- It never installs packages or edits Nginx configuration.
- `--staging` certificates are untrusted; the script warns about this.
- The private key is left at certbot's secure mode (`0600`); mkcert keys are
  explicitly `chmod 600`.

### Renewal on Linux/macOS

Certbot installs a systemd timer (or cron job) on most Linux distributions.
Check and test it:

```bash
systemctl list-timers | grep certbot
sudo certbot renew --dry-run
sudo certbot renew
```

Reload the web server after a successful renewal with a deploy hook:

```bash
# /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
#!/bin/sh
systemctl reload nginx
```

```bash
sudo chmod +x /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
```

Certbot only renews certificates that are close to expiry. A cron alternative:

```cron
17 3 * * * root certbot renew --quiet --deploy-hook "systemctl reload nginx"
```

On macOS, if you use Homebrew certbot, choose a writable config directory and
use it consistently:

```bash
sudo CERTBOT_CONFIG_DIR=/opt/homebrew/etc/letsencrypt \
  DOMAIN=stocks.example.com EMAIL=admin@example.com \
  WEBROOT=/opt/homebrew/var/www/certbot ./generate_certificate.sh
```

macOS has no systemd timer. Use a launchd job or cron to run
`certbot renew --quiet`, and remember to reload Nginx. For local development,
mkcert's certificate does not need renewal.

### macOS notes

- `brew install certbot` installs the client; certbot does not install itself.
- Homebrew paths differ on Apple Silicon (`/opt/homebrew`) and Intel
  (`/usr/local`). Pass `CERTBOT_CONFIG_DIR` explicitly if you do not use
  `/etc/letsencrypt`.
- Running certbot as root is required for ports 80/443 and system paths.
- mkcert uses the macOS Keychain. Running `mkcert -install` as root affects the
  root trust store, not your login keychain - prefer running mkcert mode as your
  normal user.
- For an internal/public server on macOS, gunicorn + Nginx + a Linux-issued
  certificate is often simpler than issuing on the Mac itself.

## Windows: `generate_certificate.cmd`

The batch file has two branches:

- **`MODE=letsencrypt`** calls `wacs.exe` (win-acme) with
  `--target manual --validation filesystem --webroot ... --store pemfiles`.
  It writes PEM files to `CERT_DIR`; use `*-chain.pem` as the full chain and
  `*-key.pem` as the private key. Set `STAGING=1` for a test certificate.
- **`MODE=mkcert`** creates `local-dev.pem` / `local-dev-key.pem` and trusts
  mkcert's local CA on that machine.

Windows specifics:

- Run the win-acme branch from an **elevated** Command Prompt.
- `WEBROOT` must be the physical root of the IIS site (or any directory your
  web server exposes at `http://DOMAIN/.well-known/acme-challenge/`).
- Open inbound TCP 80 and 443 in Windows Firewall.
- If you want win-acme to bind the certificate to IIS directly, change
  `--store pemfiles` to an IIS installation target; the script uses PEM output
  so it also works with Nginx for Windows.
- Schedule renewal with Task Scheduler, for example:

  ```bat
  C:\tools\win-acme\wacs.exe --renew --baseuri https://acme-v02.api.letsencrypt.org/
  ```

  Add a second action that reloads Nginx/IIS, and test with `--test` first.
- mkcert certificates are fine for `https://localhost` development only.
- Verify a PEM on Windows with `certutil -dump file.pem` or OpenSSL from Git for
  Windows.

## Verifying certificates with OpenSSL

Run these on the server (or anywhere with the files):

```bash
# Subject, issuer and validity dates (works for leaf or fullchain).
openssl x509 -in fullchain.pem -noout -subject -issuer -dates

# SANs (the hostname(s) the certificate covers).
openssl x509 -in fullchain.pem -noout -ext subjectAltName

# Show the certificate chain as sent by a live server.
openssl s_client -connect stocks.example.com:443 \
  -servername stocks.example.com -showcerts </dev/null

# Check the leaf's expiry and issuer from the live connection.
openssl s_client -connect stocks.example.com:443 \
  -servername stocks.example.com 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates

# Does the private key match the certificate? The two SHA-256 hashes must match.
openssl x509 -in fullchain.pem -pubkey -noout \
  | openssl pkey -pubin -outform DER | openssl dgst -sha256
openssl pkey -in privkey.pem -pubout -outform DER | openssl dgst -sha256

# Verify a concrete chain against a CA bundle (Linux example).
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt \
  -untrusted chain.pem fullchain.pem

# Check that a file is a certificate and not a key.
openssl x509 -in fullchain.pem -noout
# Check that the key parses (it will prompt for a passphrase if encrypted).
openssl pkey -in privkey.pem -noout
```

`openssl s_client` returns successfully even when verification fails in some
versions; read the verification output, or use `-verify_return_error`.

## Security warnings

- **Private keys are secrets.** Keep `privkey.pem`/`*-key.pem` at mode `0600`
  (root or the service account only). Never commit them, email them or put them
  in a Docker image layer.
- **Do not use mkcert or staging certificates in production.** Browsers will
  reject them.
- **Protect the mkcert root CA.** Its private key is in `mkcert -CAROOT`; copying
  it to other machines extends trust to every certificate it signs.
- **Run ACME over trusted networks.** The account email and domain are not
  secrets, but the private key and DNS control are.
- **Watch rate limits.** Use `--staging` while iterating. Let's Encrypt limits
  duplicate certificates and failed validations.
- **Do not run standalone mode while another service owns port 80.** Stop it
  first, or use webroot mode.
- **Enable HSTS only after HTTPS works** for the domain and its subdomains; a
  premature long max-age can lock users out. See Section 9's
  `DJANGO_HSTS_SECONDS`.
- **Keep clocks accurate.** Expired ACME accounts/challenges and skewed
  certificates are common failures.
- **Rotate/revoke** a certificate immediately if its private key is exposed
  (`certbot revoke --cert-path ... --key-path ...` or the win-acme equivalent).

## Troubleshooting

| Symptom | Likely cause / fix |
| --- | --- |
| `DOMAIN is required` | Pass `DOMAIN=` or `--domain`; for mkcert mode this is optional |
| DNS lookup warning | Create the A/AAAA record first; propagation can take minutes |
| `Invalid response ... 404` | Webroot/Nginx challenge location is wrong, or a proxy is serving the request |
| `Could not bind to port 80` | Another server is running; stop it or use `--webroot` |
| `too many certificates already issued` | You hit rate limits; wait or use `--staging` |
| Browser says certificate not trusted | Used staging or mkcert on the wrong machine; install/trust the correct root |
| `NET::ERR_CERT_COMMON_NAME_INVALID` | DNS points elsewhere, or `server_name`/SNI is wrong |
| Renewal succeeds but old cert is served | Reload Nginx/IIS; add a deploy hook |
| `certbot: command not found` | Install certbot yourself; the script deliberately does not install packages |
| Windows `wacs.exe` access denied | Run the elevated Command Prompt and check the WEBROOT path |

## Where this fits

- Section 8: app with Google Maps.
- Section 9: production deployment (Nginx, gunicorn, Docker, health checks).
- Section 10 (this folder): the certificate that makes the HTTPS deployment
  real. Point Section 9's Nginx `ssl_certificate` and `ssl_certificate_key` at
  the paths printed by these scripts.
