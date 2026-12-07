# Section 10 — The Padlock: A Signed-Certificate Laboratory

> **The brief.** Obtain a real, signed TLS certificate. Use Let's Encrypt for a public domain and mkcert for local development. Do it on Linux, macOS and Windows, verify the chain, install it, and make renewal boring. The companion for this section is a well-commented shell script and a Windows batch script — no Django skeleton.

A certificate is the part of HTTPS that users actually notice: the padlock. Encryption without identity is not enough; an attacker can encrypt traffic to a fake site. The signature on a certificate is a third party saying, "this public key belongs to this domain". This section makes that sentence concrete.

![Figure 16 — A certificate chain from root to leaf, and the client that proves the domain.](images/fig12_tls_chain.png)

*Figure 16 — A certificate chain from root to leaf, and the client that proves the domain.*

## 10.1 What a signed certificate actually is

A TLS certificate is a small data structure containing:

- a **subject** — the domain name(s), in the Subject Alternative Name (SAN) extension;
- a **public key** — the other half of which is the private key on your server;
- **validity dates** — `notBefore` and `notAfter`;
- an **issuer** — the CA that signed it;
- **key usage** and extended key usage — what the key may be used for;
- a **signature** — the issuer's cryptographic signature over the certificate contents.

The server sends the **leaf** certificate and usually one or more **intermediate** certificates. The browser has a set of trusted **root** certificates in its trust store. It builds a path:

```text
Root CA (trusted by the OS/browser)
  └── Intermediate CA (sent by the server)
        └── Leaf certificate (your domain)
```

A **self-signed** certificate is signed by its own key. It encrypts, but no public root vouches for it, so browsers warn. A **signed** certificate is signed by a CA whose root is already trusted. That is the difference between "secure connection" and "secure connection to the site I think I'm visiting".

A **full chain** is the leaf plus the intermediates. Nginx's `ssl_certificate` should point at `fullchain.pem`; `ssl_certificate_key` points at `privkey.pem`. If you send only the leaf, some clients can find the intermediate through cached/AIA fetching, but many will fail. Always send the full chain.

The **private key** must never be transmitted, committed, emailed or baked into a container image. Its permissions should be `0600`, owned by root or the service account. The certificate and chain are public.

## 10.2 ACME and Let's Encrypt

Let's Encrypt is a free, automated CA. It uses the **ACME** protocol (Automatic Certificate Management Environment):

1. The client creates an account key and an order for a domain.
2. The CA returns challenges.
3. For **HTTP-01**, the client places a token at `http://DOMAIN/.well-known/acme-challenge/<token>`.
4. The CA fetches it from the public internet and verifies the token.
5. The CA issues a certificate; the client saves it and reloads the web server.

There is also **DNS-01**, which proves control by creating a DNS TXT record. It is required for wildcard certificates and useful when port 80 is blocked. This lab uses HTTP-01 because it is the simplest and the Section 9 Nginx configuration already exposes the challenge directory.

Prerequisites:

- a **real domain** whose A/AAAA record points at your server;
- **port 80 reachable** from the public internet;
- **port 443** open for clients;
- a correct **system clock**;
- no proxy or CDN intercepting the challenge unless it is configured to pass it through.

A Let's Encrypt certificate lasts **90 days**. Automation is not optional; manual renewal is a future outage. Clients such as Certbot install a timer or cron job, and a deploy hook reloads the web server after a successful renewal.

> **Rate limits are real.** Use the staging environment while testing. The companion script has `--staging` and `--dry-run` specifically so you do not burn production limits on typos.

## 10.3 Linux: issue a certificate

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y certbot
sudo mkdir -p /var/www/certbot
```

Make sure Nginx serves the challenge directory (the Section 9 config does):

```nginx
location /.well-known/acme-challenge/ {
    root /var/www/certbot;
    default_type "text/plain";
}
```

Then use the script:

```bash
cd sourcecode/section_10/working_solution
sudo DOMAIN=stocks.example.com \
     EMAIL=admin@example.com \
     WEBROOT=/var/www/certbot \
     ./generate_certificate.sh
```

Or with certbot directly:

```bash
sudo certbot certonly --webroot -w /var/www/certbot \
  -d stocks.example.com --email admin@example.com --agree-tos
```

The files appear under `/etc/letsencrypt/live/stocks.example.com/`:

```text
cert.pem        leaf only (rarely what Nginx wants)
chain.pem       intermediates
fullchain.pem   leaf + intermediates  ← ssl_certificate
privkey.pem     private key           ← ssl_certificate_key
```

If Nginx is not running yet, use standalone validation:

```bash
sudo systemctl stop nginx
sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
     ./generate_certificate.sh --standalone
sudo systemctl start nginx
```

Standalone binds port 80 temporarily. It will fail if another process owns the port, and it causes a brief outage on a live server. Webroot is the better long-term choice.

Test with staging first:

```bash
sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
     WEBROOT=/var/www/certbot ./generate_certificate.sh --staging --dry-run
```

The staging CA is untrusted by browsers and has separate rate limits. The script stores staging certificates under a `-staging` name so they cannot overwrite production files.

## 10.4 macOS: issue a certificate

For a public domain, install Certbot with Homebrew:

```bash
brew install certbot
```

Then run the script with a webroot or standalone mode. Homebrew's paths differ between Apple Silicon and Intel; set the config directory explicitly if you do not use `/etc/letsencrypt`:

```bash
sudo CERTBOT_CONFIG_DIR=/opt/homebrew/etc/letsencrypt \
  DOMAIN=stocks.example.com EMAIL=admin@example.com \
  WEBROOT=/opt/homebrew/var/www/certbot \
  ./generate_certificate.sh
```

For local development, mkcert is the right tool:

```bash
brew install mkcert
mkcert -install
mkcert -cert-file certs/local-dev.pem -key-file certs/local-dev-key.pem \
  localhost 127.0.0.1 ::1 djangofinsim.local
```

`mkcert -install` adds a locally generated root CA to your login keychain. Browsers on this machine now trust certificates signed by that CA. No other machine does. That is exactly what you want for `https://localhost:8443/`; it is exactly what you must not deploy to a public server.

macOS has no systemd timer. If you issue a public certificate on a Mac, schedule renewal with a launchd job or cron and reload Nginx:

```cron
17 3 * * * certbot renew --quiet --deploy-hook "brew services restart nginx"
```

For an internal demo, this is fine. For a public production site, a small Linux host is usually simpler and cheaper to operate.

## 10.5 Windows: issue a certificate

On Windows the practical public-certificate client is **win-acme** (`wacs.exe`). Download it from [win-acme.com](https://www.win-acme.com/) and run the interactive wizard once to understand the options, or use the companion batch file.

IIS path:

1. Install IIS and the site, with a physical root that answers HTTP on port 80.
2. Open inbound TCP 80 and 443 in Windows Firewall.
3. Run the script from an elevated Command Prompt:

```bat
generate_certificate.cmd
```

The batch file uses win-acme in `manual` target mode and writes PEM files:

```bat
wacs.exe --target manual --host stocks.example.com ^
  --validation filesystem --webroot C:\inetpub\wwwroot ^
  --accepttos --emailaddress admin@example.com ^
  --store pemfiles --pemfilespath C:\certs\djangofinsim
```

Output files include a `*-chain.pem` (use as the full chain) and a `*-key.pem` (private key). If you want win-acme to install directly into IIS, switch to an IIS installation target; the PEM route is included because it also works with Nginx for Windows and with a reverse proxy.

For local development:

```bat
mkcert -install
mkcert -cert-file certs\local-dev.pem -key-file certs\local-dev-key.pem ^
  localhost 127.0.0.1 ::1 djangofinsim.local
```

Set `MODE=mkcert` in the batch file's configuration block to use this branch.

Win-acme can create a Scheduled Task for renewal. Test it with `--test` (staging) first, then verify that the task runs as an account with access to the webroot and the certificate output directory. After renewal, reload IIS or Nginx. A certificate that renews silently but is never loaded by the web server is still an outage.

## 10.6 The companion scripts, line by line

`generate_certificate.sh` is deliberately verbose. The interesting parts:

**Strict mode.**

```bash
set -euo pipefail
```

Stop on errors, unset variables and failed pipelines. A certificate script that continues after a failed command can print "success" while leaving you with no certificate.

**Two modes.**

```bash
MODE="${MODE:-letsencrypt}"
case "$MODE" in
  letsencrypt|le|prod|production) MODE="letsencrypt" ;;
  mkcert|local|dev|development)   MODE="mkcert" ;;
  *) die "Unknown mode '$MODE'." ;;
esac
```

Environment variables make the script usable in automation; command-line flags make it usable by a human. Both are supported, and flags win because they are parsed after the defaults.

**Preflight checks.** The script checks that `certbot` or `mkcert` exists, that `DOMAIN` and `EMAIL` look sane, that the webroot exists, and that DNS resolves. It does **not** install packages or edit Nginx. Those are deliberate boundaries: a certificate tool should not silently mutate your web server.

**Idempotent issuance.** Certbot is called with `--keep-until-expiring`. A re-run with a valid certificate does nothing destructive. `--staging` uses a separate cert name. `--dry-run` tests without saving.

**No secrets in logs.** The script does not use `set -x`, because a trace could print an email address or token in CI logs.

**Clear output.** It prints the four files and the exact Nginx directives:

```text
Nginx: ssl_certificate /etc/letsencrypt/live/stocks.example.com/fullchain.pem;
Nginx: ssl_certificate_key /etc/letsencrypt/live/stocks.example.com/privkey.pem;
```

`generate_certificate.cmd` follows the same shape for Windows: configuration block at the top, explicit checks, win-acme or mkcert branch, PEM output, and an optional OpenSSL summary. Batch has no `set -e`; each external command is followed by `if errorlevel 1`, and the script exits non-zero on failure.

The scripts are **working solutions**, not skeletons. Read them, run `--help`, and try the failure paths (missing domain, missing tool, missing webroot). Error messages are part of the user interface.

## 10.7 Install, reload and verify

Point Nginx at the files:

```nginx
ssl_certificate     /etc/letsencrypt/live/stocks.example.com/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/stocks.example.com/privkey.pem;
ssl_trusted_certificate /etc/letsencrypt/live/stocks.example.com/chain.pem;
```

Then:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

`nginx -t` checks syntax and that the files are readable. `reload` is graceful; `restart` drops connections. Reload is usually what you want after a certificate change.

Verify from the outside:

```bash
curl -I https://stocks.example.com/
openssl s_client -connect stocks.example.com:443 \
  -servername stocks.example.com -showcerts </dev/null
```

Read the verification output. In some OpenSSL versions `s_client` exits 0 even when verification fails; use `-verify_return_error` or inspect the chain.

Inspect the certificate:

```bash
openssl x509 -in fullchain.pem -noout -subject -issuer -dates
openssl x509 -in fullchain.pem -noout -ext subjectAltName
```

Check that the private key matches:

```bash
openssl x509 -in fullchain.pem -pubkey -noout \
  | openssl pkey -pubin -outform DER | openssl dgst -sha256
openssl pkey -in privkey.pem -pubout -outform DER | openssl dgst -sha256
```

The two hashes must be identical. If they differ, the certificate and key are from different pairs; Nginx will fail to start or the TLS handshake will fail.

Browser checks:

- the padlock is present;
- the certificate viewer shows your domain in the SAN;
- the issuer chain ends at a public root;
- there are no mixed-content warnings;
- `http://` redirects to `https://`.

Use an external service (SSL Labs, `testssl.sh`) for a deeper review of protocols, ciphers, HSTS and chain issues.

## 10.8 Renewal and monitoring

A certificate is a subscription, not a one-off file.

**Linux.** Certbot's package installs `certbot.timer` (or a cron job). Check:

```bash
systemctl list-timers | grep certbot
sudo certbot renew --dry-run
```

Add a deploy hook:

```bash
# /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
#!/bin/sh
systemctl reload nginx
```

```bash
sudo chmod +x /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
```

**macOS.** Use a launchd job or cron, and reload Nginx in the same job. There is no systemd timer.

**Windows.** Win-acme creates a Scheduled Task. Verify it runs as the right account and that the web server is reloaded afterward.

**Monitoring.** Do not rely on renewal alone. Monitor:

- certificate expiry (alert at 21, 14 and 7 days);
- HTTPS availability from outside;
- the HTTP→HTTPS redirect;
- HSTS headers;
- the TLS handshake from at least two networks.

A simple expiry check:

```bash
echo | openssl s_client -connect stocks.example.com:443 \
  -servername stocks.example.com 2>/dev/null \
  | openssl x509 -noout -enddate
```

Automate it and alert. A monitoring system that checks only "is the page up" may not notice that the certificate expired if the browser is lenient or the probe ignores TLS errors.

## 10.9 The challenge, troubleshooting and extensions

**The challenge.** Obtain a signed certificate on each platform you can access: Linux with Certbot (webroot or standalone), macOS with mkcert for local development, Windows with win-acme or mkcert. Install the public certificate in Nginx or IIS, reload, and prove with `openssl s_client` that the served chain is valid. Then run a staging renewal with `--dry-run` and explain what would happen in production.

**`certbot: command not found`** — install Certbot; the script intentionally does not. On macOS, check that `/opt/homebrew/bin` or `/usr/local/bin` is on `PATH` for the shell running `sudo`.

**`Challenge failed` / `Connection refused`** — port 80 is closed, DNS points elsewhere, another virtual host answers, or the webroot path is wrong. Test the challenge URL from outside before blaming Certbot.

**`too many certificates already issued`** — you hit a rate limit while testing. Use staging (`--staging`) and wait for the production window to reset. Do not loop retries.

**`nginx: [emerg] cannot load certificate`** — the path is wrong, permissions deny the Nginx user, or you pointed at `privkey.pem` in the `ssl_certificate` directive. Check `nginx -t` output and file modes.

**Browser says "certificate not trusted" with mkcert** — the local CA is not installed on that machine. Run `mkcert -install` as your normal user; a root-installed CA and a user-installed CA can live in different trust stores.

**The certificate renewed but the browser shows the old one** — the web server was not reloaded, or it is serving a different certificate (another server block, another process, another host). Check `openssl s_client` against the exact hostname.

**Mixed content warnings** — the page is HTTPS but some asset URLs are `http://`. Fix the URLs or use protocol-relative/relative links; do not weaken the browser.

**Extend it.** Add a DNS-01 workflow for a wildcard certificate. Add multiple SANs. Add an ACME client in Python (`acme`/`certbot` libraries) and explain why a battle-tested client is usually better. Add a renewal hook that reloads Gunicorn and Nginx. Add certificate-expiry monitoring with Prometheus and Alertmanager. Add a local HTTPS reverse proxy with `mkcert` and a `.local` hostname. Add a CI job that lints the scripts with ShellCheck. Add a Windows test using `certutil` and a Linux test using `openssl verify`.

> **No skeleton for this section.** Certificates are operational state, not application code. The working solution is the two scripts and their README; there is nothing to scaffold. Copy them into your deployment repository, fill in the variables, and keep the private keys out of version control.
