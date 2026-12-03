@echo off
REM ===========================================================================
REM generate_certificate.cmd - obtain a TLS certificate on Windows
REM ===========================================================================
REM
REM Two modes:
REM   MODE=letsencrypt  Publicly trusted certificate via win-acme (wacs.exe).
REM                     Recommended for a real domain. Uses ACME HTTP-01
REM                     validation through a site/webroot served on port 80.
REM   MODE=mkcert       Local development certificate via mkcert. Trusted only
REM                     on machines that trust mkcert's local CA.
REM
REM Prerequisites are NOT installed automatically. Download/install them first:
REM   win-acme:  https://www.win-acme.com/  (wacs.exe)
REM   mkcert:    https://github.com/FiloSottile/mkcert/releases
REM   OpenSSL:   optional, for verification (Git for Windows includes it)
REM
REM Run this file from an elevated Command Prompt for the win-acme branch.
REM Edit the variables in the CONFIGURATION block, then run:
REM   generate_certificate.cmd
REM
REM DNS prerequisite for win-acme: DOMAIN must have an A/AAAA record pointing
REM at this server and inbound TCP 80 must reach the site/webroot. For IIS,
REM point WEBROOT at the site's physical path. Certificates are written as PEM
REM files (fullchain + private key) to CERT_DIR for Nginx/other servers, and
REM win-acme can optionally install into IIS if you change the target.
REM ===========================================================================
setlocal EnableExtensions EnableDelayedExpansion

REM ----------------------------- CONFIGURATION ------------------------------
REM mode: letsencrypt or mkcert
set "MODE=letsencrypt"

REM Public production values (replace all placeholders)
set "DOMAIN=stocks.example.com"
set "EMAIL=admin@example.com"
set "WEBROOT=C:\inetpub\wwwroot"

REM win-acme executable and PEM output directory
set "WACS=C:\tools\win-acme\wacs.exe"
set "CERT_DIR=%~dp0certs"

REM Set to 1 to use the Let's Encrypt staging server (untrusted test cert)
set "STAGING=0"

REM Local mkcert values
set "DEV_DOMAIN=djangofinsim.local"
set "LOCAL_DIR=%~dp0certs"
REM --------------------------- END CONFIGURATION ----------------------------

if /I "%MODE%"=="letsencrypt" goto :letsencrypt
if /I "%MODE%"=="mkcert" goto :mkcert
if /I "%MODE%"=="local" goto :mkcert
echo [cert] ERROR: Unknown MODE "%MODE%". Use letsencrypt or mkcert.
exit /b 1

REM ===========================================================================
REM Let's Encrypt via win-acme
REM ===========================================================================
:letsencrypt
echo [cert] Mode: Let's Encrypt via win-acme

if "%DOMAIN%"=="" (
  echo [cert] ERROR: Set DOMAIN in the CONFIGURATION block.
  exit /b 1
)
if "%EMAIL%"=="" (
  echo [cert] ERROR: Set EMAIL in the CONFIGURATION block.
  exit /b 1
)
if "%DOMAIN%"=="stocks.example.com" (
  echo [cert] ERROR: Replace the placeholder DOMAIN with your real domain.
  exit /b 1
)
if "%EMAIL%"=="admin@example.com" (
  echo [cert] ERROR: Replace the placeholder EMAIL with a real address.
  exit /b 1
)
if not exist "%WACS%" (
  echo [cert] ERROR: win-acme was not found at "%WACS%".
  echo [cert] Download it from https://www.win-acme.com/ and update the WACS variable.
  echo [cert] This script intentionally does not install packages.
  exit /b 1
)
if not exist "%WEBROOT%" (
  echo [cert] ERROR: WEBROOT "%WEBROOT%" does not exist.
  echo [cert] Point it at the IIS site root that serves http://%DOMAIN%/.well-known/acme-challenge/
  exit /b 1
)

if not exist "%CERT_DIR%" mkdir "%CERT_DIR%"

echo [cert] DNS prerequisite: %DOMAIN% must resolve to this server.
echo [cert] Port 80 must be open and the WEBROOT must answer ACME challenges.
echo [cert] Requesting certificate with win-acme. Existing certificates are renewed automatically.
echo.

set "WACS_TEST="
if "%STAGING%"=="1" set "WACS_TEST=--test"

REM --target manual + --store pemfiles: write PEM files without changing IIS.
REM Switch to --installation iis if you want win-acme to bind the certificate.
"%WACS%" ^
  --target manual ^
  --host "%DOMAIN%" ^
  --validation filesystem ^
  --webroot "%WEBROOT%" ^
  --accepttos ^
  --emailaddress "%EMAIL%" ^
  --store pemfiles ^
  --pemfilespath "%CERT_DIR%" ^
  %WACS_TEST%

if errorlevel 1 (
  echo.
  echo [cert] ERROR: win-acme failed. Check:
  echo   * DNS for %DOMAIN% points here and port 80 is reachable.
  echo   * WEBROOT serves /.well-known/acme-challenge/ over HTTP.
  echo   * No other site on port 80 intercepts the request.
  echo   * Let's Encrypt rate limits: https://letsencrypt.org/docs/rate-limits/
  exit /b 1
)

echo.
echo [cert] Certificate files written to: %CERT_DIR%
dir /b "%CERT_DIR%\*.pem"
echo.
echo [cert] Use the *-chain.pem file as fullchain and the *-key.pem file as the
echo [cert] private key in Nginx/IIS. Keep the private key restricted.
if "%STAGING%"=="1" echo [cert] WARNING: staging certificate - browsers will not trust it.
echo [cert] Renewal: create a Scheduled Task that runs wacs.exe --renew --baseuri https://acme-v02.api.letsencrypt.org/
echo [cert] and reload your web server. Test with wacs.exe --renew --test first.
goto :verify

REM ===========================================================================
REM Local development via mkcert
REM ===========================================================================
:mkcert
echo [cert] Mode: mkcert local development certificate

where mkcert >nul 2>&1
if errorlevel 1 (
  echo [cert] ERROR: mkcert was not found on PATH.
  echo [cert] Download it from https://github.com/FiloSottile/mkcert/releases
  echo [cert] This script intentionally does not install packages.
  exit /b 1
)

if not exist "%LOCAL_DIR%" mkdir "%LOCAL_DIR%"

for /f "delims=" %%i in ('mkcert -CAROOT') do set "CAROOT=%%i"
if not exist "%CAROOT%\rootCA.pem" (
  echo [cert] mkcert's local CA is not installed.
  echo [cert] Installing it now; this adds a local root CA to your user trust store.
  mkcert -install
  if errorlevel 1 (
    echo [cert] ERROR: mkcert -install failed.
    exit /b 1
  )
)

set "MKCERT_NAMES=localhost 127.0.0.1 ::1"
if not "%DEV_DOMAIN%"=="" set "MKCERT_NAMES=%MKCERT_NAMES% %DEV_DOMAIN%"

echo [cert] Generating local certificate for: %MKCERT_NAMES%
mkcert -cert-file "%LOCAL_DIR%\local-dev.pem" -key-file "%LOCAL_DIR%\local-dev-key.pem" %MKCERT_NAMES%
if errorlevel 1 (
  echo [cert] ERROR: mkcert failed.
  exit /b 1
)

echo.
echo [cert] Certificate: %LOCAL_DIR%\local-dev.pem
echo [cert] Private key: %LOCAL_DIR%\local-dev-key.pem
echo [cert] mkcert CA:  %CAROOT%\rootCA.pem
echo [cert] This certificate is for local development only; never deploy it publicly.
goto :verify

REM ===========================================================================
REM Optional verification
REM ===========================================================================
:verify
where openssl >nul 2>&1
if errorlevel 1 (
  echo [cert] OpenSSL not found on PATH; skipping automatic verification.
  echo [cert] You can inspect the PEM files with certutil or install Git for Windows.
  goto :end
)

if /I "%MODE%"=="letsencrypt" (
  for %%f in ("%CERT_DIR%\*-chain.pem") do (
    echo [cert] Certificate summary for %%~nxf:
    openssl x509 -in "%%~f" -noout -subject -issuer -dates
  )
) else (
  echo [cert] Certificate summary for local-dev.pem:
  openssl x509 -in "%LOCAL_DIR%\local-dev.pem" -noout -subject -issuer -dates
)

:end
endlocal
exit /b 0
