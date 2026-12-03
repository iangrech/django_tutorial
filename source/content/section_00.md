# Section 0 — Introduction: The Observatory

> **The brief.** Build a small but real stock-market observatory with Django. It will accept user input, talk to a finance API, store prices in PostgreSQL, authenticate and block users, draw charts, send email, show a head office on a map, and finally run behind HTTPS on a public server. Every section is a challenge. Every challenge ends with code you can run.

![Figure 1 — The tutorial roadmap: ten sections, one growing application.](images/fig00_roadmap.png)

*Figure 1 — The tutorial roadmap: ten sections, one growing application.*

## 0.1 The story and the promise

You have just joined a small investment research firm. The analysts have a problem that will feel familiar: stock prices arrive from several places, get copied into spreadsheets, and are never quite trustworthy. Your job is to build the **DjangoFinSim Observatory** — a Django website and API that captures data, stores it, explains it, protects it, and eventually publishes it to the world.

This is not a reference manual. It is a guided build. Each section begins with a task, explains the smallest amount of theory needed to understand the task, and then walks through the files and functions that solve it. You are expected to type the commands, run the code, break it, and fix it. The completed projects are included, but looking at the answer before trying is like reading the last page of a detective novel first.

The tutorial borrows the spirit of *A Curious Moon*: a working data engineer, real data, and a sequence of questions that become progressively more interesting. It does not borrow its subject matter or its text. Our data is financial, our protagonist is fictional, and every example is written for this book.

> **A promise.** By the end you will have touched every layer of a Django application: URLs, views, templates, forms, sessions, APIs, ORM models, migrations, PostgreSQL, authentication, permissions, charts, email, maps, static files, Gunicorn, Nginx, and TLS certificates.

## 0.2 How this tutorial works

Each section has the same rhythm:

1. **The brief** — the challenge, stated in plain language.
2. **The idea** — the concepts and vocabulary you need.
3. **The build** — numbered steps, file by file.
4. **The explanation** — what each function, URL and template tag does.
5. **The checkpoint** — commands to run and behaviour to verify.
6. **If you get stuck** — where the working solution lives and what to compare.

There are nine build sections plus this introduction, and a certificate laboratory at the end. The sections are cumulative in spirit: Section 1's form handling returns in Section 2, Section 2's finance adapter becomes Section 3's database loader, Section 3's models feed Sections 5–7. You can, however, open any section's `working_solution` and run it on its own.

Every section ships with two code folders:

| Folder | Purpose |
|---|---|
| `working_solution/` | A complete, runnable reference implementation of that section's challenges. |
| `skeleton/` | The same project shape with the interesting parts removed and marked `TODO`. Start here if you want to build it yourself. |

The book's four formats are generated from the same source. The Word and PDF editions add real page numbers to the table of contents and the index; the Markdown and HTML editions use clickable section links. A small **TOC** link at the end of each subsection brings you back to the table of contents, wherever you are.

## 0.3 The toolkit

You need the following:

- **Python 3.11 or newer.** Python 3.12 is used in the reference solutions.
- **A terminal.** macOS Terminal, Windows Terminal or PowerShell, or a Linux shell.
- **A code editor.** VS Code, PyCharm or any editor that understands Python.
- **A modern browser.** Chrome, Firefox, Edge or Safari.
- **Git** (recommended, not required).
- **PostgreSQL 16** from Section 3 onwards. Section 1 and 2 use SQLite so you can start immediately. Section 3 explains both a local PostgreSQL installation and a Docker option.

You do **not** need previous Django experience. You do need:

- variables, lists, dictionaries, functions, loops, conditionals and exceptions in Python;
- the idea of an HTTP request and response;
- basic SQL: `SELECT`, `INSERT`, `UPDATE`, `DELETE`, and a passing acquaintance with a primary key and a join.

You do **not** need a paid finance API key. Section 2 uses Yahoo Finance's public chart endpoint and includes a deterministic demo fallback for offline work. Section 7 uses a Google Maps key only if you want the real map; a fallback keeps the page useful without one.

## 0.4 Install and verify

### Step 1 — Check Python

```bash
python3 --version
```

On Windows the command is usually:

```bat
py --version
```

You should see Python 3.11 or later. If `python3` is not found, install Python from [python.org](https://www.python.org/downloads/) and make sure the option to add Python to `PATH` is selected on Windows.

### Step 2 — Choose a workspace and create a virtual environment

macOS or Linux:

```bash
mkdir -p ~/djangofinsim && cd ~/djangofinsim
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Windows PowerShell:

```powershell
mkdir $HOME\djangofinsim
cd $HOME\djangofinsim
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If PowerShell refuses to run the activation script, run this once in the same window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Step 3 — Install the tutorial's base packages

```bash
pip install "Django==5.0.*" requests python-dotenv
```

From Section 2 you will add `djangorestframework` and `drf-spectacular`; from Section 3, `psycopg[binary]`; from Section 5, `matplotlib`; from Section 8, `gunicorn` and `whitenoise`. Each section folder has its own `requirements.txt` so you always know what that version needs.

### Step 4 — Verify the installation

```bash
python -c "import django; print(django.get_version())"
```

You should see a version beginning with `5.0`. Now create a throwaway project to confirm the command-line tool works:

```bash
django-admin startproject hello .
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and look for the Django rocket. Press `Ctrl+C` to stop the server. You can delete this throwaway project later; do not run it inside the tutorial folder.

> **Port already in use?** Run `python manage.py runserver 8001` and use `http://127.0.0.1:8001/` instead. On macOS, port 5000 is often taken by AirPlay; 8000 is usually safe.

## 0.5 Django in one page

Django is a **web framework**: a collection of Python tools that turn an HTTP request into an HTTP response. The request comes from a browser, a mobile app, or `curl`. Django's job is to find the right Python code, run it, and return something — usually HTML, sometimes JSON, sometimes an image.

The flow looks like this:

![Figure 2 — The Django request/response cycle.](images/fig01_http_cycle.png)

*Figure 2 — The Django request/response cycle.*

The five pieces you will meet in Section 1:

| Piece | File or folder | Question it answers |
|---|---|---|
| Project | `manage.py`, `config/` | How is this whole site configured? |
| App | `capture/`, `stocks/`, `api/` | What feature does this part provide? |
| URL configuration | `urls.py` | Which path runs which view? |
| View | `views.py` | What should happen for this request? |
| Template | `templates/` | What HTML should the user see? |
| Model | `models.py` | What data do we store, and how? |

A Django **project** is the site. A project contains one or more **apps**. An app is a reusable bundle of related functionality: `stocks` for price data, `accounts` for users, `api` for the JSON interface. This separation is not bureaucracy; it keeps a large site understandable.

Two more terms will appear immediately:

- **Migration** — a Python file that tells Django how to change the database schema. You do not edit tables by hand in a Django app; you change `models.py`, run `makemigrations`, then `migrate`.
- **ORM** — the Object-Relational Mapper. Instead of writing `SELECT * FROM stocks_ticker`, you write `Ticker.objects.all()`. Section 3 shows both the ORM and the SQL it generates.

## 0.6 The stock data we will use

The observatory revolves around two ideas:

**A ticker** is a short symbol for a listed company: `AAPL` for Apple, `MSFT` for Microsoft, `GOOGL` for Alphabet, `AMZN` for Amazon, `TSLA` for Tesla. A ticker is a thing you can list in a dropdown.

**A price snapshot** is a fact: "at 2026-12-03 16:00 UTC, AAPL traded at 232.18 USD". Prices change, so a snapshot needs a timestamp. A ticker can have thousands of snapshots. That one-to-many relationship is the heart of Section 3.

For the age calculator in Section 1 we use dates of birth, not stock data, because it is a clean problem with a surprisingly subtle edge case: months do not all have the same number of days. The same "exact age" function becomes an API in Section 2.

We will use **Yahoo Finance's public chart endpoint** as the primary quote source. It requires no key for basic quotes, but it is an external service: it can rate-limit, change shape, or be unreachable. Every finance adapter in this book therefore has a **demo fallback**, clearly labelled so nobody mistakes fabricated data for market data. That is not a shortcut; it is good engineering. External dependencies fail, and a tutorial that cannot run offline is a poor tutorial.

> **Data is not advice.** Prices in this book are illustrative. The demo fallback is synthetic. Do not use this application to make investment decisions.

## 0.7 Conventions and safety

A few conventions make the commands easier to follow.

- Commands beginning with `$` are shell commands. Do not type the `$`.
- Commands beginning with `>` are Windows Command Prompt commands.
- Paths use forward slashes in prose, even on Windows. Python and Django accept forward slashes on Windows; PowerShell usually does too.
- Code blocks with a filename above them are files you should create or edit. Ellipses (`...`) mean "the surrounding code continues"; do not copy an ellipsis into Python.
- **Never commit secrets.** `SECRET_KEY`, database passwords, SMTP passwords, Google Maps keys and API tokens belong in environment variables or a local `.env` file that is excluded by `.gitignore`.
- **Never paste real brokerage credentials into a tutorial project.** We only read public quote data.

If you see a line such as `DEBUG = True` in a settings file, remember it is a development setting. Section 8 turns it off and explains why a public Django site with `DEBUG=True` leaks information.

## 0.8 The shape of a Django project

By the end of Section 3 the folder tree will look approximately like this:

```text
djangofinsim/
├── manage.py
├── requirements.txt
├── .env.example
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── stocks/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── services/
│   │   ├── finance.py
│   │   ├── charts.py
│   │   └── mailer.py
│   ├── management/commands/
│   │   ├── fetch_prices.py
│   │   ├── seed_demo_data.py
│   │   └── check_alerts.py
│   ├── templates/stocks/
│   └── static/stocks/
├── api/
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
└── templates/
    └── base.html
```

Do not create all of this at once. Each section adds what it needs. The tree is a map, not a starting command.

## 0.9 Checkpoint 0

Before moving on, confirm all of the following:

1. `python --version` reports 3.11 or newer inside your activated virtual environment.
2. `python -c "import django; print(django.get_version())"` prints a 5.0.x version.
3. `django-admin startproject hello .` followed by `python manage.py runserver` shows the Django welcome page at `http://127.0.0.1:8000/`.
4. You know where your terminal's current directory is (`pwd` on macOS/Linux, `cd` on Windows).
5. You have a place to keep the section code — for example `~/djangofinsim/sourcecode/`.

If any of these fail, fix them before Section 1. Debugging a Django view is much harder when the Python environment itself is broken.

> **If you get stuck.** The code for this section's setup is not a project; it is the environment you just created. Compare your versions and commands with `sourcecode/section_1/working_solution/requirements.txt`, which records the packages used by the first working project.

## 0.10 How to use the companion code

Each section folder has the following structure:

```text
section_1/
├── working_solution/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   ├── capture/
│   └── README.md
└── skeleton/
    └── ... the same shape, with TODOs
```

To run any working solution:

```bash
cd sourcecode/section_1/working_solution
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open the URL printed in that section's README. Section 3 and later projects default to PostgreSQL; set `USE_SQLITE=1` when you want a zero-configuration demo, as explained in their READMEs.

The skeleton is deliberately incomplete. It runs, but its pages contain TODOs instead of the finished behaviour. Read the TODO comments, write the missing function, and compare with `working_solution` only when you are ready. The fastest way to learn is to make the smallest change that turns a TODO into a working feature.
