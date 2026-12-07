#!/usr/bin/env bash
# =============================================================================
# generate_certificate.sh - obtain a TLS certificate for DjangoFinSim
# =============================================================================
#
# Two modes:
#
#   A. letsencrypt (default, production)
#      Uses certbot + the ACME protocol to obtain a publicly trusted
#      Let's Encrypt certificate for a real DNS domain. The browser trust chain
#      is: leaf certificate (your domain) -> Let's Encrypt intermediate ->
#      ISRG Root X1. Certbot writes the full chain for you.
#
#   B. mkcert (local development)
#      Uses mkcert to create a certificate signed by a local development CA.
#      Only machines that trust that local CA will accept it. Never use this
#      for a public server.
#
# Prerequisites are NOT installed automatically. You must install certbot or
# mkcert yourself (see the error messages / README.md).
#
# -----------------------------------------------------------------------------
# Let's Encrypt examples
# -----------------------------------------------------------------------------
#   # Webroot validation (Nginx/Apache already owns port 80):
#   sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
#        WEBROOT=/var/www/certbot ./generate_certificate.sh
#
#   # Standalone validation (certbot binds port 80 itself; stop Nginx first):
#   sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
#        ./generate_certificate.sh --standalone
#
#   # Test against Let's Encrypt staging without touching production limits:
#   sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
#        WEBROOT=/var/www/certbot ./generate_certificate.sh --staging --dry-run
#
# -----------------------------------------------------------------------------
# Local development examples
# -----------------------------------------------------------------------------
#   ./generate_certificate.sh --mode mkcert
#   DEV_DOMAIN=djangofinsim.local ./generate_certificate.sh --mode local
#
# DNS prerequisite for Let's Encrypt: an A (IPv4) and/or AAAA (IPv6) record for
# DOMAIN must already point at this server, and inbound TCP 80 (HTTP-01) must
# reach it. For webroot mode, the web server must serve
#   http://DOMAIN/.well-known/acme-challenge/<token>
# from WEBROOT. For standalone mode, port 80 must be free while certbot runs.
#
# This script is idempotent: certbot's --keep-until-expiring reuses a valid
# certificate, and the mkcert branch safely regenerates its local files.
# =============================================================================

set -euo pipefail
# Fail on unset variables, pipeline errors and command errors. Deliberately do
# not print command traces: they could expose an email address in CI logs.

# -----------------------------------------------------------------------------
# Defaults (every value can be overridden by an environment variable or flag)
# -----------------------------------------------------------------------------
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

MODE="${MODE:-letsencrypt}"                       # letsencrypt | mkcert
DOMAIN="${DOMAIN:-}"                              # e.g. stocks.example.com
EMAIL="${EMAIL:-}"                                # ACME account contact
WEBROOT="${WEBROOT:-}"                            # for --webroot validation
STANDALONE="${STANDALONE:-0}"                     # 1 = use --standalone
STAGING="${STAGING:-0}"                           # 1 = Let's Encrypt staging
DRY_RUN="${DRY_RUN:-0}"                           # 1 = certbot --dry-run
ASSUME_YES="${ASSUME_YES:-0}"                     # 1 = no mkcert CA prompt
CERTBOT_CONFIG_DIR="${CERTBOT_CONFIG_DIR:-/etc/letsencrypt}"
CERTS_DIR="${CERTS_DIR:-$SCRIPT_DIR/certs}"       # mkcert output directory
DEV_DOMAIN="${DEV_DOMAIN:-}"                      # extra local hostname(s)

# -----------------------------------------------------------------------------
# Small helpers
# -----------------------------------------------------------------------------
log()  { printf '[cert] %s\n' "$*"; }
warn() { printf '[cert] WARNING: %s\n' "$*" >&2; }
die()  { printf '[cert] ERROR: %s\n' "$*" >&2; exit 1; }

# Portable boolean test (macOS ships Bash 3.2, which lacks ${var,,}).
is_true() {
    case "$(printf '%s' "${1:-}" | tr '[:upper:]' '[:lower:]')" in
        1|true|yes|y|on) return 0 ;;
        *) return 1 ;;
    esac
}

usage() {
    cat <<'USAGE'
Usage: sudo ./generate_certificate.sh [options]

Modes:
  --mode letsencrypt   Publicly trusted certificate via certbot (default).
  --mode mkcert        Local development certificate via mkcert.

Let's Encrypt options:
  --domain DOMAIN      Domain name (or set DOMAIN). Required.
  --email EMAIL        ACME account email (or set EMAIL). Required.
  --webroot DIR        Serve HTTP-01 challenges from DIR (or set WEBROOT).
  --standalone         Let certbot bind port 80 instead of using a webroot.
  --staging            Use the Let's Encrypt staging CA (untrusted cert).
  --dry-run            Ask certbot to test without saving a certificate.
  --config-dir DIR     Certbot config directory (default /etc/letsencrypt).

mkcert options:
  --yes                Install the mkcert local CA without prompting.
  (DEV_DOMAIN=name1,name2 adds extra hostnames; CERTS_DIR changes output.)

Other:
  -h, --help           Show this help.

Environment variables:
  MODE DOMAIN EMAIL WEBROOT STANDALONE STAGING DRY_RUN ASSUME_YES
  CERTBOT_CONFIG_DIR CERTS_DIR DEV_DOMAIN

Examples:
  sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
       WEBROOT=/var/www/certbot ./generate_certificate.sh
  sudo DOMAIN=stocks.example.com EMAIL=admin@example.com \
       ./generate_certificate.sh --standalone
  ./generate_certificate.sh --mode mkcert
USAGE
}

# -----------------------------------------------------------------------------
# Argument parsing
# -----------------------------------------------------------------------------
while [[ $# -gt 0 ]]; do
    case "$1" in
        --mode)
            [[ $# -ge 2 ]] || die "--mode needs a value (letsencrypt or mkcert)."
            MODE="$2"; shift 2 ;;
        --mode=*) MODE="${1#*=}"; shift ;;
        --domain)
            [[ $# -ge 2 ]] || die "--domain needs a value."
            DOMAIN="$2"; shift 2 ;;
        --domain=*) DOMAIN="${1#*=}"; shift ;;
        --email)
            [[ $# -ge 2 ]] || die "--email needs a value."
            EMAIL="$2"; shift 2 ;;
        --email=*) EMAIL="${1#*=}"; shift ;;
        --webroot)
            [[ $# -ge 2 ]] || die "--webroot needs a directory."
            WEBROOT="$2"; shift 2 ;;
        --webroot=*) WEBROOT="${1#*=}"; shift ;;
        --config-dir)
            [[ $# -ge 2 ]] || die "--config-dir needs a directory."
            CERTBOT_CONFIG_DIR="$2"; shift 2 ;;
        --config-dir=*) CERTBOT_CONFIG_DIR="${1#*=}"; shift ;;
        --standalone) STANDALONE=1; shift ;;
        --staging) STAGING=1; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        --yes|-y) ASSUME_YES=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) die "Unknown option: $1 (try --help)." ;;
    esac
done

# Normalise mode aliases: "local"/"dev" are friendlier names for mkcert.
MODE="$(printf '%s' "$MODE" | tr '[:upper:]' '[:lower:]')"
case "$MODE" in
    letsencrypt|le|prod|production) MODE="letsencrypt" ;;
    mkcert|local|dev|development)   MODE="mkcert" ;;
    *) die "Unknown mode '$MODE'. Use 'letsencrypt' or 'mkcert'." ;;
esac

# =============================================================================
# MODE A: Let's Encrypt (publicly trusted, production)
# =============================================================================
run_letsencrypt() {
    log "Mode: Let's Encrypt (certbot)"

    [[ -n "$DOMAIN" ]] || die \
        "DOMAIN is required. Example: sudo DOMAIN=stocks.example.com EMAIL=you@example.com WEBROOT=/var/www/certbot $0"

    [[ -n "$EMAIL" ]] || die \
        "EMAIL is required for the ACME account (expiry notices). Example: EMAIL=admin@example.com"

    # Keep validation intentionally conservative: certbot handles IDNs with
    # punycode, but we reject URLs, ports and wildcard shorthand here.
    if [[ ! "$DOMAIN" =~ ^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$ ]] || [[ "$DOMAIN" != *.* ]]; then
        die "DOMAIN '$DOMAIN' does not look like a public DNS name (no scheme, slash or port)."
    fi
    if [[ ! "$EMAIL" =~ ^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$ ]]; then
        die "EMAIL '$EMAIL' does not look like a valid email address."
    fi

    # Certbot writes under /etc/letsencrypt and binds port 80; run as root.
    if [[ "$(id -u)" -ne 0 ]]; then
        die "Let's Encrypt mode needs root. Re-run with sudo, preserving your variables, e.g.:
  sudo DOMAIN=$DOMAIN EMAIL=$EMAIL WEBROOT=${WEBROOT:-/var/www/certbot} $0"
    fi

    command -v certbot >/dev/null 2>&1 || die \
        "certbot was not found. Install it yourself, then re-run this script:
  Ubuntu/Debian: sudo apt update && sudo apt install -y certbot
  Fedora/RHEL:   sudo dnf install -y certbot
  macOS:         brew install certbot
This script intentionally does not install packages."

    if is_true "$STANDALONE" && [[ -n "$WEBROOT" ]]; then
        die "Choose one validation method: WEBROOT or --standalone, not both."
    fi
    if [[ -z "$WEBROOT" ]] && ! is_true "$STANDALONE"; then
        die "Choose a validation method:
  * set WEBROOT=/var/www/certbot (recommended; Nginx keeps running), or
  * pass --standalone (certbot binds port 80; stop Nginx/Apache first)."
    fi

    if [[ -n "$WEBROOT" ]]; then
        [[ -d "$WEBROOT" ]] || die "WEBROOT '$WEBROOT' is not a directory."
        [[ -r "$WEBROOT" ]] || die "WEBROOT '$WEBROOT' is not readable by $(id -un)."
        log "Webroot validation: $WEBROOT"
        log "Make sure your web server serves /.well-known/acme-challenge/ from that directory."
    else
        log "Standalone validation: certbot will bind TCP port 80."
        # Best-effort warning only; certbot itself will report a bind failure.
        if command -v lsof >/dev/null 2>&1 && lsof -nP -iTCP:80 -sTCP:LISTEN >/dev/null 2>&1; then
            warn "Something is already listening on port 80. Stop/reload it before certbot runs."
        elif command -v ss >/dev/null 2>&1 && ss -ltn 2>/dev/null | grep -q ':80[[:space:]]'; then
            warn "Something is already listening on port 80. Stop/reload it before certbot runs."
        fi
    fi

    # DNS is mandatory for HTTP-01. This is a warning, not a hard failure:
    # split-horizon DNS, IPv6-only hosts and proxies can still work.
    log "Checking DNS for $DOMAIN (best effort)..."
    dns_addresses=""
    if command -v dig >/dev/null 2>&1; then
        dns_addresses="$( {
            dig +short +time=3 +tries=1 A "$DOMAIN" 2>/dev/null || true
            dig +short +time=3 +tries=1 AAAA "$DOMAIN" 2>/dev/null || true
        } | grep -E '^[0-9A-Fa-f:.]+$' || true )"
    elif command -v getent >/dev/null 2>&1; then
        dns_addresses="$(getent hosts "$DOMAIN" 2>/dev/null | awk '{print $1}' || true)"
    elif command -v dscacheutil >/dev/null 2>&1; then
        dns_addresses="$(dscacheutil -q host -a name "$DOMAIN" 2>/dev/null \
            | awk '/^ip_address:/ {print $2}' || true)"
    elif command -v host >/dev/null 2>&1; then
        dns_addresses="$(host "$DOMAIN" 2>/dev/null | awk '/has address/ {print $4}' || true)"
    else
        warn "No DNS lookup tool (dig/getent/host) found; skipping the preflight check."
    fi

    if [[ -n "$dns_addresses" ]]; then
        log "DNS resolves to: $(printf '%s ' $dns_addresses)"
        log "Confirm that this is the public IP of THIS server, not a proxy/CDN that blocks HTTP-01."
    else
        warn "Could not resolve $DOMAIN. Create its A/AAAA record first; certbot will fail otherwise."
    fi

    # Use a separate cert name for staging so a test certificate can never
    # overwrite a real production certificate under live/$DOMAIN.
    local cert_name="$DOMAIN"
    if is_true "$STAGING"; then
        cert_name="${DOMAIN}-staging"
    fi

    log "Requesting certificate for $DOMAIN via certbot (cert-name: $cert_name)..."
    certbot_args=(
        certonly
        --non-interactive
        --agree-tos
        --email "$EMAIL"
        --cert-name "$cert_name"
        --domains "$DOMAIN"
        --keep-until-expiring
        --config-dir "$CERTBOT_CONFIG_DIR"
    )
    if [[ -n "$WEBROOT" ]]; then
        certbot_args+=(--webroot --webroot-path "$WEBROOT")
    else
        certbot_args+=(--standalone)
    fi
    is_true "$STAGING" && certbot_args+=(--staging)
    is_true "$DRY_RUN" && certbot_args+=(--dry-run)

    if ! certbot "${certbot_args[@]}"; then
        die "certbot failed. Check:
  * DNS points at this server and ports 80/443 are open.
  * No other service is holding port 80 (standalone mode).
  * WEBROOT contains a writable .well-known/acme-challenge directory.
  * Let's Encrypt rate limits: https://letsencrypt.org/docs/rate-limits/"
    fi

    if is_true "$DRY_RUN"; then
        log "Dry run finished. No certificate was saved (remove --dry-run for a real run)."
        return 0
    fi

    local cert_base="$CERTBOT_CONFIG_DIR/live/$cert_name"
    local cert_file="$cert_base/cert.pem"
    local chain_file="$cert_base/chain.pem"
    local fullchain_file="$cert_base/fullchain.pem"
    local key_file="$cert_base/privkey.pem"

    [[ -f "$fullchain_file" ]] || die "certbot succeeded but $fullchain_file is missing. Check --config-dir."
    [[ -f "$key_file" ]] || die "certbot succeeded but $key_file is missing."

    # Print paths that map directly onto Nginx/Apache directives. The private
    # key must stay root-only (certbot already sets 0600).
    log "Certificate obtained."
    printf '\n'
    printf '  Certificate (leaf):      %s\n' "$cert_file"
    printf '  Intermediate chain:      %s\n' "$chain_file"
    printf '  Full chain (use this):   %s\n' "$fullchain_file"
    printf '  Private key (0600):      %s\n' "$key_file"
    printf '\n'
    log "Nginx: ssl_certificate $fullchain_file;"
    log "Nginx: ssl_certificate_key $key_file;"
    log "Reload the web server after changing config: sudo systemctl reload nginx"
    log "Renewal test: sudo certbot renew --dry-run"
    log "Automatic renewal is normally handled by certbot.timer or a cron job."

    if is_true "$STAGING"; then
        warn "This is a STAGING certificate. Browsers will not trust it. Re-run without --staging for production."
    fi

    if command -v openssl >/dev/null 2>&1; then
        log "Certificate summary:"
        openssl x509 -in "$fullchain_file" -noout -subject -issuer -dates 2>/dev/null || true
    fi
}

# =============================================================================
# MODE B: mkcert (local development only)
# =============================================================================
run_mkcert() {
    log "Mode: mkcert (local development certificate)"

    command -v mkcert >/dev/null 2>&1 || die \
        "mkcert was not found. Install it yourself, then re-run this script:
  macOS:   brew install mkcert nss
  Linux:   see https://github.com/FiloSottile/mkcert (package or release)
  Windows: choco install mkcert  (or use generate_certificate.cmd)
This script intentionally does not install packages."

    if [[ "$(id -u)" -eq 0 ]]; then
        warn "You are running as root. mkcert may install its CA into root's trust store instead of your user's."
        warn "Prefer running this mode as your normal desktop user."
    fi

    # mkcert-generated certificates are trusted only by machines that trust its
    # local root CA. They are NOT publicly trusted and must not be deployed to
    # a public server.
    local caroot
    caroot="$(mkcert -CAROOT)"
    if [[ ! -f "$caroot/rootCA.pem" ]]; then
        log "mkcert's local CA is not installed yet."
        log "It will be added to your user trust store; this changes your browser/system trust settings."
        if ! is_true "$ASSUME_YES"; then
            if [[ -t 0 ]]; then
                read -r -p "Install the mkcert local CA now? [y/N] " answer
                case "$answer" in
                    y|Y|yes|YES) ;;
                    *) die "Cancelled. Re-run with --yes to install the local CA non-interactively." ;;
                esac
            else
                die "No interactive terminal to confirm CA installation. Re-run with --yes."
            fi
        fi
        mkcert -install
    fi

    mkdir -p "$CERTS_DIR"
    chmod 700 "$CERTS_DIR"

    # localhost, loopback IPs and optional extra development hostnames.
    local names=(localhost 127.0.0.1 ::1)
    local extra="${DEV_DOMAIN:-$DOMAIN}"
    if [[ -n "$extra" ]]; then
        local old_ifs="$IFS"
        local IFS=','
        local item
        for item in $extra; do
            # Trim surrounding whitespace without external tools.
            item="${item#"${item%%[![:space:]]*}"}"
            item="${item%"${item##*[![:space:]]}"}"
            [[ -n "$item" ]] && names+=("$item")
        done
        IFS="$old_ifs"
    fi

    local cert_file="$CERTS_DIR/local-dev.pem"
    local key_file="$CERTS_DIR/local-dev-key.pem"

    log "Generating certificate for: ${names[*]}"
    # mkcert overwrites the output files, so repeated runs are safe.
    mkcert -cert-file "$cert_file" -key-file "$key_file" "${names[@]}"

    chmod 644 "$cert_file"
    chmod 600 "$key_file"

    printf '\n'
    printf '  Certificate:  %s\n' "$cert_file"
    printf '  Private key:  %s (0600)\n' "$key_file"
    printf '  mkcert CA:    %s/rootCA.pem\n' "$caroot"
    printf '\n'
    log "Trust this certificate only on development machines that trust mkcert's CA."
    log "Use it with the Django/Nginx development server; do NOT use it in production."
    log "Nginx: ssl_certificate $cert_file;"
    log "Nginx: ssl_certificate_key $key_file;"

    if command -v openssl >/dev/null 2>&1; then
        log "Certificate summary:"
        openssl x509 -in "$cert_file" -noout -subject -issuer -dates 2>/dev/null || true
    fi
}

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
case "$MODE" in
    letsencrypt) run_letsencrypt ;;
    mkcert)      run_mkcert ;;
esac
