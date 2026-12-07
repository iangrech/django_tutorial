# Django by the Numbers

A guided, hands-on Django tutorial for developers who already know some Python
and basic SQL. The running example is **DjangoFinSim Observatory**, a stock-market
site that grows from a four-step form into a PostgreSQL-backed application with
APIs, authentication, charts, email, maps, deployment and signed TLS
certificates.

![The DjangoFinSim dashboard you build: latest prices, a chart and a head-office map.](images/fig14_dashboard.png)

The tutorial is deliberately built in the spirit of *A Curious Moon* — a
working data engineer, real questions, and a solution you can run — while using
an original story, original text and stock-market data instead of Cassini.

## The four editions

| Format | File | Notes |
|---|---|---|
| Word | [Django_Stock_Tutorial.docx](Django_Stock_Tutorial.docx) | Clickable TOC and index with real page numbers; running header/footer. |
| PDF | [Django_Stock_Tutorial.pdf](Django_Stock_Tutorial.pdf) | 78 pages; links preserved; page numbering starts on the first tutorial page. |
| Markdown | [Django_Stock_Tutorial.md](Django_Stock_Tutorial.md) | Single source-style document with clickable TOC and index. |
| HTML | [Django_Stock_Tutorial.html](Django_Stock_Tutorial.html) | Single self-contained page; 14 embedded figures; no external assets. |

The Word and PDF editions have a table of contents at the top, an index at the
end, page numbers in the footer, and the header **“Guided Hands-on Django
Tutorial”** on tutorial pages only. Every subsection ends with a small
**TOC** hyperlink back to the contents.

## How to read it

1. Read the Introduction to set up Python and understand the project shape.
2. Work through Sections 1–9 in order. Each section starts with a task, then
   walks through the files, functions, Django syntax and template syntax.
3. Use Section 10 to obtain and verify a signed TLS certificate.
4. Try the `skeleton/` first; compare with `working_solution/` when stuck.
5. Use the index at the end of the Word/PDF edition to jump to a topic.

## Companion code

Each section has its own standalone project. Sections 1–9 have both a complete
solution and a runnable skeleton:

```text
sourcecode/
├── section_1/
│   ├── working_solution/     # complete four-step forms, no-cache + session
│   └── skeleton/             # same structure with TODOs
├── section_2/                # APIs, Swagger, API-driven capture, Yahoo quote
├── section_3/                # PostgreSQL, models, DDL, history page
├── section_4/                # login, registration, blocking, admin
├── section_5/                # i18n, regions, currencies and time zones
├── section_6/                # Matplotlib charts with 1D/1W/1M/1Y ranges
├── section_7/                # price alerts and emailed price list
├── section_8/                # Google Maps head-office pin with OSM fallback
├── section_9/                # production settings, Gunicorn/Nginx/Docker
└── section_10/
    └── working_solution/     # certificate scripts; no skeleton by design
```

Every project has its own `README.md` with exact run commands. The
PostgreSQL-ready projects support a quick SQLite demo with `USE_SQLITE=1`;
Section 5 uses SQLite by default.

### Run a working solution

```bash
cd sourcecode/section_1/working_solution
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

For the PostgreSQL-ready projects with SQLite:

```bash
export USE_SQLITE=1                # Windows: set USE_SQLITE=1
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

### Section 10 certificate scripts

```bash
cd sourcecode/section_10/working_solution
./generate_certificate.sh --help
```

- Linux/macOS: `generate_certificate.sh` (Let's Encrypt/certbot or local mkcert).
- Windows: `generate_certificate.cmd` (win-acme or mkcert).
- Read `README.md` there before running either. Both scripts are intentionally
  non-destructive, do not install packages and never print private keys.

## Validation performed

- Sections 1–9 working solutions: `manage.py check` clean and **219 tests
  passing** in total (17, 40, 21, 39, 17, 14, 39, 13 and 19).
- Sections 1–9 skeletons: `manage.py check` clean.
- Section 10 shell script: `bash -n` clean.
- PDF: 86 pages, 16 figures, clickable TOC and index, page numbers verified
  against heading pages.
- HTML: all TOC/index heading links resolve; all 16 images embedded.

Tests use SQLite and mock external network calls. The working projects include
PostgreSQL configuration, Docker Compose files, DDL scripts and production
assets, but a live PostgreSQL server, Docker, Nginx and a public DNS name were
not available in the build environment. Those steps are documented for the
reader to run.

## Notes and caveats

- **Yahoo Finance** is a public endpoint, not a licensed trading feed. Every
  adapter has a clearly labelled deterministic demo fallback so the tutorial
  works offline. Do not use the output for investment decisions.
- **Google Maps** needs a restricted browser key in `GOOGLE_MAPS_API_KEY`.
  Without one, Section 8 renders a labelled OpenStreetMap fallback.
- **Email** defaults to Django's console backend. Real delivery needs SMTP
  credentials and a domain with SPF/DKIM/DMARC.
- **Certificates** require a real domain and public DNS for Let's Encrypt;
  mkcert is for local development only.
- Never commit `.env`, production secrets, private keys or certificate
  material. The per-section `.gitignore` files are a starting point, not a
  substitute for a secret manager.

## Rebuilding the documents

The source lives under `source/`:

- `source/content/section_00.md` … `section_10.md` — tutorial text.
- `source/make_images.py` — regenerates all figures.
- `source/build_tutorial.py` — builds Markdown, HTML and DOCX.
- `source/extract_page_map.py` — reads a rendered PDF and maps heading pages.
- `source/build/page_map.json` — the page map used for the current Word/PDF
  editions.

```bash
python source/make_images.py
python source/build_tutorial.py                       # first pass
# convert DOCX -> PDF, then:
python source/extract_page_map.py rendered.pdf source/build/headings.json source/build/page_map.json
python source/build_tutorial.py --page-map source/build/page_map.json
```

The PDF is produced from the DOCX with the Office conversion tool; that step
requires the provided tooling in this environment.

---

*The DjangoFinSim Project · First edition · 2026*
