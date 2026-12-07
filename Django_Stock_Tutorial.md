# Django by the Numbers

*A guided, hands-on Django tutorial for stock-market data*

**From the first request to a public HTTPS observatory**

The DjangoFinSim Project · First edition · 2026

---

<a id="toc"></a>

## Table of Contents

*Page numbers appear in the Word and PDF editions. Every entry is a clickable link.*

- [Introduction](#h_1)
  - [0.1 The story and the promise](#h_2)
  - [0.2 How this tutorial works](#h_3)
  - [0.3 The toolkit](#h_4)
  - [0.4 Install and verify](#h_5)
  - [0.5 Django in one page](#h_10)
  - [0.6 The stock data we will use](#h_11)
  - [0.7 Conventions and safety](#h_12)
  - [0.8 The shape of a Django project](#h_13)
  - [0.9 Checkpoint 0](#h_14)
  - [0.10 How to use the companion code](#h_15)
- [Section 1 — First Light: Forms, Views and Templates](#h_16)
  - [1.1 The challenge, in detail](#h_17)
  - [1.2 Create the project and the app](#h_18)
  - [1.3 URLs: from a path to Python](#h_20)
  - [1.4 Views: functions that answer requests](#h_21)
  - [1.5 Templates: HTML with placeholders](#h_22)
  - [1.6 Forms and validation](#h_23)
  - [1.7 Carrying state without cache](#h_24)
  - [1.8 Exact age arithmetic](#h_25)
  - [1.9 The result page and the final POST](#h_26)
  - [1.10 Challenge 2: sessions and pre-filled forms](#h_27)
  - [1.11 Comparing the two challenges](#h_28)
  - [1.12 Tests and checkpoint](#h_29)
  - [1.13 Troubleshooting and extensions](#h_30)
- [Section 2 — Contracts: Building and Consuming APIs](#h_31)
  - [2.1 Why an API on top of a website?](#h_32)
  - [2.2 The shape of a JSON API](#h_33)
  - [2.3 Install DRF and wire Swagger](#h_34)
  - [2.4 Challenge 1a: build a sentence from a mixed list](#h_35)
  - [2.5 Challenge 1b: the age endpoint](#h_36)
  - [2.6 Challenge 2: consuming the API from a web page](#h_37)
  - [2.7 Challenge 3: a current stock quote](#h_38)
  - [2.8 Documenting the quote operation](#h_39)
  - [2.9 Error handling, retries and timeouts](#h_40)
  - [2.10 Tests and checkpoint](#h_41)
  - [2.11 Troubleshooting and extensions](#h_42)
- [Section 3 — The Vault: PostgreSQL, Models and History](#h_43)
  - [3.1 From files to a database](#h_44)
  - [3.2 Set up PostgreSQL](#h_45)
  - [3.3 The schema](#h_49)
  - [3.4 Models: the Python view of the schema](#h_51)
  - [3.5 Migrations](#h_52)
  - [3.6 CRUD with the ORM](#h_53)
  - [3.7 Challenge 1: fetch and store a list of quotes](#h_54)
  - [3.8 Challenge 2: a historical price page](#h_55)
  - [3.9 The same data through the API](#h_56)
  - [3.10 Idempotency, time and money](#h_57)
  - [3.11 Tests and checkpoint](#h_58)
  - [3.12 Troubleshooting and extensions](#h_59)
- [Section 4 — The Gatehouse: Security and Administration](#h_60)
  - [4.1 The threat model, briefly](#h_61)
  - [4.2 Django's auth building blocks](#h_62)
  - [4.3 Challenge 1: require credentials](#h_63)
  - [4.4 Challenge 2: create a new user](#h_64)
  - [4.5 Challenge 3: block a user](#h_65)
  - [4.6 The admin site](#h_66)
  - [4.7 Security hardening beyond the login form](#h_67)
  - [4.8 Tests and checkpoint](#h_68)
  - [4.9 Troubleshooting and extensions](#h_69)
- [Section 5 — Talk Local: Internationalization, Regions and Locale](#h_70)
  - [5.1 The challenge: three locale tasks](#h_71)
  - [5.2 Internationalization, localization and locale](#h_72)
  - [5.3 Configure languages, catalogues and middleware](#h_73)
  - [5.4 Challenge 1: translate the interface](#h_75)
  - [5.5 Regions, currencies and honest rates](#h_78)
  - [5.6 Time zones and locale-aware dates](#h_79)
  - [5.7 Challenge 3: a locale-aware API](#h_80)
  - [5.8 Tests and checkpoint](#h_81)
  - [5.9 Troubleshooting and extensions](#h_82)
- [Section 6 — Seeing the Shape: Charts with Matplotlib](#h_83)
  - [6.1 Why generate the chart on the server?](#h_84)
  - [6.2 Matplotlib in a web process](#h_85)
  - [6.3 The chart service](#h_86)
  - [6.4 The endpoint and the period controls](#h_87)
  - [6.5 The data table below the chart](#h_88)
  - [6.6 Performance, caching and honesty](#h_89)
  - [6.7 Tests and checkpoint](#h_90)
  - [6.8 Troubleshooting and extensions](#h_91)
- [Section 7 — The Signal: Sending Email](#h_92)
  - [7.1 Transactional email vs marketing email](#h_93)
  - [7.2 Email backends: console, file, memory, SMTP](#h_94)
  - [7.3 The alert model](#h_95)
  - [7.4 The alert form and ownership](#h_97)
  - [7.5 Challenge 1: the check_alerts command](#h_98)
  - [7.6 Challenge 2: email the latest prices from the website](#h_100)
  - [7.7 Deliverability, privacy and trust](#h_101)
  - [7.8 Tests and checkpoint](#h_102)
  - [7.9 Troubleshooting and extensions](#h_103)
- [Section 8 — The Atlas: Putting Headquarters on a Map](#h_104)
  - [8.1 What maps need](#h_105)
  - [8.2 Add headquarters fields to the model](#h_106)
  - [8.3 Configure the Google Maps key](#h_107)
  - [8.4 The map template](#h_108)
  - [8.5 The no-key and no-coordinate fallbacks](#h_109)
  - [8.6 Server-side vs client-side geocoding](#h_110)
  - [8.7 Privacy, cost and reliability](#h_111)
  - [8.8 Tests and checkpoint](#h_112)
  - [8.9 Troubleshooting and extensions](#h_113)
- [Section 9 — Open to the World: Deploying on a Public Webserver](#h_114)
  - [9.1 What changes when the site is public](#h_115)
  - [9.2 Settings from the environment](#h_116)
  - [9.3 Gunicorn: the application server](#h_117)
  - [9.4 Nginx: TLS, headers and static files](#h_118)
  - [9.5 Docker](#h_119)
  - [9.6 Windows and macOS](#h_120)
  - [9.7 Challenge 1: obtain a signed certificate](#h_121)
  - [9.8 Health checks, static files and backups](#h_127)
  - [9.9 Security checklist and go-live](#h_128)
  - [9.10 Troubleshooting and extensions](#h_129)
- [Section 10 — The Padlock: A Signed-Certificate Laboratory](#h_130)
  - [10.1 What a signed certificate actually is](#h_131)
  - [10.2 ACME and Let's Encrypt](#h_132)
  - [10.3 Linux: issue a certificate](#h_133)
  - [10.4 macOS: issue a certificate](#h_134)
  - [10.5 Windows: issue a certificate](#h_135)
  - [10.6 The companion scripts, line by line](#h_136)
  - [10.7 Install, reload and verify](#h_137)
  - [10.8 Renewal and monitoring](#h_138)
  - [10.9 The challenge, troubleshooting and extensions](#h_139)

---

<a id="h_1"></a>

# Introduction

> **The brief.** Build a small but real stock-market observatory with Django. It will accept user input, talk to a finance API, store prices in PostgreSQL, authenticate and block users, draw charts, send email, show a head office on a map, and finally run behind HTTPS on a public server. Every section is a challenge. Every challenge ends with code you can run.

![Figure 1 — The tutorial roadmap: an introduction and ten build sections.](images/fig00_roadmap.png)

*Figure 1 — The tutorial roadmap: an introduction and ten build sections.*

<a id="h_2"></a>

## 0.1 The story and the promise

You have just joined a small investment research firm. The analysts have a problem that will feel familiar: stock prices arrive from several places, get copied into spreadsheets, and are never quite trustworthy. Your job is to build the **DjangoFinSim Observatory** — a Django website and API that captures data, stores it, explains it, protects it, and eventually publishes it to the world.

This is not a reference manual. It is a guided build. Each section begins with a task, explains the smallest amount of theory needed to understand the task, and then walks through the files and functions that solve it. You are expected to type the commands, run the code, break it, and fix it. The completed projects are included, but looking at the answer before trying is like reading the last page of a detective novel first.

The tutorial borrows the spirit of *A Curious Moon*: a working data engineer, real data, and a sequence of questions that become progressively more interesting. It does not borrow its subject matter or its text. Our data is financial, our protagonist is fictional, and every example is written for this book.

> **A promise.** By the end you will have touched every layer of a Django application: URLs, views, templates, forms, sessions, APIs, ORM models, migrations, PostgreSQL, authentication, permissions, charts, email, maps, static files, Gunicorn, Nginx, and TLS certificates.

[TOC](#toc)

<a id="h_3"></a>

## 0.2 How this tutorial works

Each section has the same rhythm:

1. **The brief** — the challenge, stated in plain language.
2. **The idea** — the concepts and vocabulary you need.
3. **The build** — numbered steps, file by file.
4. **The explanation** — what each function, URL and template tag does.
5. **The checkpoint** — commands to run and behaviour to verify.
6. **If you get stuck** — where the working solution lives and what to compare.

There are ten build sections plus this introduction, and a certificate laboratory at the end. The sections are cumulative in spirit: Section 1's form handling returns in Section 2, Section 2's finance adapter becomes Section 3's database loader, Section 3's models feed Sections 6–8. You can, however, open any section's `working_solution` and run it on its own.

Every section ships with two code folders:

| Folder | Purpose |
|---|---|
| `working_solution/` | A complete, runnable reference implementation of that section's challenges. |
| `skeleton/` | The same project shape with the interesting parts removed and marked `TODO`. Start here if you want to build it yourself. |

The book's four formats are generated from the same source. The Word and PDF editions add real page numbers to the table of contents and the index; the Markdown and HTML editions use clickable section links. A small **TOC** link at the end of each subsection brings you back to the table of contents, wherever you are.

[TOC](#toc)

<a id="h_4"></a>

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

You do **not** need a paid finance API key. Section 2 uses Yahoo Finance's public chart endpoint and includes a deterministic demo fallback for offline work. Section 8 uses a Google Maps key only if you want the real map; a fallback keeps the page useful without one.

[TOC](#toc)

<a id="h_5"></a>

## 0.4 Install and verify

<a id="h_6"></a>

### Step 1 — Check Python

```bash
python3 --version
```

On Windows the command is usually:

```bat
py --version
```

You should see Python 3.11 or later. If `python3` is not found, install Python from [python.org](https://www.python.org/downloads/) and make sure the option to add Python to `PATH` is selected on Windows.

<a id="h_7"></a>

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

<a id="h_8"></a>

### Step 3 — Install the tutorial's base packages

```bash
pip install "Django==5.0.*" requests python-dotenv
```

From Section 2 you will add `djangorestframework` and `drf-spectacular`; from Section 3, `psycopg[binary]`; from Section 6, `matplotlib`; from Section 9, `gunicorn` and `whitenoise`. Each section folder has its own `requirements.txt` so you always know what that version needs.

<a id="h_9"></a>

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

[TOC](#toc)

<a id="h_10"></a>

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

[TOC](#toc)

<a id="h_11"></a>

## 0.6 The stock data we will use

The observatory revolves around two ideas:

**A ticker** is a short symbol for a listed company: `AAPL` for Apple, `MSFT` for Microsoft, `GOOGL` for Alphabet, `AMZN` for Amazon, `TSLA` for Tesla. A ticker is a thing you can list in a dropdown.

**A price snapshot** is a fact: "at 2026-12-03 16:00 UTC, AAPL traded at 232.18 USD". Prices change, so a snapshot needs a timestamp. A ticker can have thousands of snapshots. That one-to-many relationship is the heart of Section 3.

For the age calculator in Section 1 we use dates of birth, not stock data, because it is a clean problem with a surprisingly subtle edge case: months do not all have the same number of days. The same "exact age" function becomes an API in Section 2.

We will use **Yahoo Finance's public chart endpoint** as the primary quote source. It requires no key for basic quotes, but it is an external service: it can rate-limit, change shape, or be unreachable. Every finance adapter in this book therefore has a **demo fallback**, clearly labelled so nobody mistakes fabricated data for market data. That is not a shortcut; it is good engineering. External dependencies fail, and a tutorial that cannot run offline is a poor tutorial.

> **Data is not advice.** Prices in this book are illustrative. The demo fallback is synthetic. Do not use this application to make investment decisions.

[TOC](#toc)

<a id="h_12"></a>

## 0.7 Conventions and safety

A few conventions make the commands easier to follow.

- Commands beginning with `$` are shell commands. Do not type the `$`.
- Commands beginning with `>` are Windows Command Prompt commands.
- Paths use forward slashes in prose, even on Windows. Python and Django accept forward slashes on Windows; PowerShell usually does too.
- Code blocks with a filename above them are files you should create or edit. Ellipses (`...`) mean "the surrounding code continues"; do not copy an ellipsis into Python.
- **Never commit secrets.** `SECRET_KEY`, database passwords, SMTP passwords, Google Maps keys and API tokens belong in environment variables or a local `.env` file that is excluded by `.gitignore`.
- **Never paste real brokerage credentials into a tutorial project.** We only read public quote data.

If you see a line such as `DEBUG = True` in a settings file, remember it is a development setting. Section 9 turns it off and explains why a public Django site with `DEBUG=True` leaks information.

[TOC](#toc)

<a id="h_13"></a>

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

[TOC](#toc)

<a id="h_14"></a>

## 0.9 Checkpoint 0

Before moving on, confirm all of the following:

1. `python --version` reports 3.11 or newer inside your activated virtual environment.
2. `python -c "import django; print(django.get_version())"` prints a 5.0.x version.
3. `django-admin startproject hello .` followed by `python manage.py runserver` shows the Django welcome page at `http://127.0.0.1:8000/`.
4. You know where your terminal's current directory is (`pwd` on macOS/Linux, `cd` on Windows).
5. You have a place to keep the section code — for example `~/djangofinsim/sourcecode/`.

If any of these fail, fix them before Section 1. Debugging a Django view is much harder when the Python environment itself is broken.

> **If you get stuck.** The code for this section's setup is not a project; it is the environment you just created. Compare your versions and commands with `sourcecode/section_1/working_solution/requirements.txt`, which records the packages used by the first working project.

[TOC](#toc)

<a id="h_15"></a>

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

Then open the URL printed in that section's README. Most later projects are PostgreSQL-ready; Section 5 uses SQLite by default. Set `USE_SQLITE=1` when you want a zero-configuration demo, as explained in their READMEs.

The skeleton is deliberately incomplete. It runs, but its pages contain TODOs instead of the finished behaviour. Read the TODO comments, write the missing function, and compare with `working_solution` only when you are ready. The fastest way to learn is to make the smallest change that turns a TODO into a working feature.

[TOC](#toc)

<a id="h_16"></a>

# Section 1 — First Light: Forms, Views and Templates

> **The brief.** Build a small Django website that asks for a person's name, surname, country and date of birth, then displays: **"Ada Lovelace from United Kingdom is 36 yrs and 6 months old."** Build it twice. In Challenge 1 nothing may be cached: a page reload starts again at the first question. In Challenge 2 the answers are cached in the Django session, pre-filled when you return, and editable.

This section assumes no Django experience. It is deliberately a little old-fashioned: server-rendered HTML, one field per page, ordinary form posts. That is the right foundation for everything that follows. APIs, authentication and charts will make much more sense once you have seen a request travel from a browser to a view and back.

<a id="h_17"></a>

## 1.1 The challenge, in detail

The final sentence has four inputs and two calculated numbers:

```text
<first name> <surname> from <country> is <YY> yrs and <MM> months old.
```

`YY` is the number of **completed** years and `MM` is the number of **completed** months after the last birthday. It is not `(today - birth_date) / 365`. If someone was born on 15 May 2000 and today is 14 May 2024, they are 23 years and 11 months old, not 24. If someone was born on 31 January, one month later is the last day of February, not 3 March.

The two challenges differ only in where the half-finished answers live between requests:

| | Challenge 1 | Challenge 2 |
|---|---|---|
| Where are earlier answers kept? | Hidden `<input>` fields in the next form | Django session |
| What happens on reload? | A GET arrives; the flow restarts at step 1 | The view reads the session; values remain |
| Can the user edit an earlier answer? | Only by starting again | Yes, revisit any step |
| Server-side state? | None for the capture itself | A session record |
| Good for | Learning HTTP and statelessness | Learning sessions and user experience |

The exact target sentence and age rules are the specification for both versions. The code that calculates the age is shared.

[TOC](#toc)

<a id="h_18"></a>

## 1.2 Create the project and the app

Create a new folder outside the tutorial's own source tree — for example `~/djangofinsim/section1` — and activate your virtual environment.

```bash
mkdir -p ~/djangofinsim/section1 && cd ~/djangofinsim/section1
python -m venv .venv
source .venv/bin/activate
pip install "Django==5.0.*"
django-admin startproject djangofinsim .
python manage.py startapp capture
```

The trailing dot in `startproject djangofinsim .` matters. It tells Django to create `manage.py` in the *current* directory rather than burying the project in a second `djangofinsim/` folder.

You should now have:

```text
section1/
├── manage.py
├── djangofinsim/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── capture/
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    ├── views.py
    └── migrations/
```

Two questions to ask of every Django file:

- **Project or app?** `djangofinsim/` is the project: global settings and the root URL map. `capture/` is the app: one feature.
- **Where does the code run?** Files in an app are ordinary Python modules. Django imports them when the server starts or when a request needs them, then calls the functions you have registered.

Register the app in `djangofinsim/settings.py`:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "capture",
]
```

Django already includes the session app. Challenge 2 will use it, and the database table for sessions is created by `migrate`. Run the first migration now:

```bash
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The rocket is Django's default welcome page. Stop the server with `Ctrl+C`.

<a id="h_19"></a>

### Where do templates live?

Django looks for templates in two places by default: each app's `templates/` folder, and any folder listed in `TEMPLATES[0]["DIRS"]`. This project puts shared templates in a project-level `templates/` folder and app templates in `capture/templates/capture/`. Add the shared folder to settings:

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
```

The name `capture/step_form.html` is a path relative to a `templates/` directory, not a filesystem path. `capture/templates/capture/step_form.html` is found when you ask for `capture/step_form.html`. The repeated `capture/` is a namespace and prevents two apps from both claiming `index.html`.

Create `templates/base.html` with the common shell: header, navigation, a `{% block content %}` and a footer. Child templates start with `{% extends "base.html" %}` and fill that block. The `{% load static %}` tag at the top makes `{% static 'css/styles.css' %}` work later.

[TOC](#toc)

<a id="h_20"></a>

## 1.3 URLs: from a path to Python

A URL configuration is a list of patterns. Each pattern either calls a view or includes another URLconf. Create `capture/urls.py` with an app namespace:

```python
from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = "capture"

urlpatterns = [
    path("", views.home, name="home"),
    path("challenge1/name/", views.challenge1_name, name="challenge1_name"),
    path("challenge1/surname/", views.challenge1_surname, name="challenge1_surname"),
    path("challenge1/country/", views.challenge1_country, name="challenge1_country"),
    path("challenge1/dob/", views.challenge1_dob, name="challenge1_dob"),
    path("challenge1/result/", views.challenge1_result, name="challenge1_result"),
    path("challenge2/name/", views.challenge2_name, name="challenge2_name"),
    # ... the rest of challenge 2 ...
]
```

Then include it in `djangofinsim/urls.py`:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("capture.urls")),
]
```

The `name=` argument is what templates use: `{% url 'capture:challenge1_name' %}` becomes `/challenge1/name/`. The `capture:` part is the namespace from `app_name`. Named URLs mean you can change a path in one file and every link in every template follows automatically.

A URL pattern does not serve a file. It maps an incoming request path to a Python callable. The callable receives a `request` object and returns an `HttpResponse` (or raises an exception, or redirects).

[TOC](#toc)

<a id="h_21"></a>

## 1.4 Views: functions that answer requests

A function-based view is the simplest kind of view. Here is the first step of Challenge 1:

```python
def challenge1_name(request):
    form = NameForm()
    return render(
        request,
        "capture/step_form.html",
        {
            "challenge_number": 1,
            "title": "What is your first name?",
            "form": form,
            "field": form["first_name"],
            "step_number": 1,
            "step_labels": ["Name", "Surname", "Country", "Date of birth"],
            "form_action": reverse("capture:challenge1_surname"),
            "submit_label": "Continue to surname",
        },
    )
```

Read it from the outside in:

- `request` contains the HTTP method, headers, POST data, session, and the user (when authentication is in use).
- `NameForm()` is an **unbound** form: no data has been submitted yet. It renders an empty field.
- `render(request, template, context)` combines a template with a dictionary and returns an `HttpResponse`. This is the most common ending to a Django view.
- `reverse("capture:challenge1_surname")` returns the URL for a named route. Using it in the context keeps the template free of hard-coded paths.
- `field` is a specific bound field. The template uses it to render the label, widget and errors in the right places.

The view does not know how the form will look. The template decides that. The view's job is to choose data and behaviour.

> **A view is not a web page.** A view is a Python function that returns a response. The page is produced by a template. Keeping the two separate makes it possible to return JSON from the same kind of function later.

[TOC](#toc)

<a id="h_22"></a>

## 1.5 Templates: HTML with placeholders

Django's template language is deliberately limited. It has variables (`{{ title }}`), tags (`{% if %}`, `{% for %}`, `{% url %}`), filters (`{{ value|length }}`), and blocks for inheritance. It does not run arbitrary Python. That restriction is a security feature: template authors cannot accidentally call arbitrary functions.

The shared step template is built around a form:

```django
{% extends "base.html" %}
{% block title %}{{ title }} · DjangoFinSim{% endblock %}

{% block content %}
<form method="post" action="{{ form_action }}" novalidate>
    {% csrf_token %}

    {% for hidden in form.hidden_fields %}
        {{ hidden }}
    {% endfor %}

    {% for field in form.visible_fields %}
        <div class="field">
            <label for="{{ field.id_for_label }}">{{ field.label }}</label>
            {{ field }}
            {% if field.help_text %}<p class="help-text">{{ field.help_text }}</p>{% endif %}
            {% for error in field.errors %}
                <p class="error">{{ error }}</p>
            {% endfor %}
        </div>
    {% endfor %}

    <button type="submit">{{ submit_label }}</button>
</form>
{% endblock %}
```

Six pieces of syntax are worth memorising:

1. **`{% extends %}`** must be the first tag. It says this template is a child of `base.html`. Content outside `{% block %}` tags is ignored.
2. **`{% csrf_token %}`** inserts a hidden security token. Django rejects a POST without it. This is Cross-Site Request Forgery protection, and it is required for every POST form.
3. **`{{ variable }}`** prints a value with HTML escaping. Use `{{ value|safe }}` only for HTML you generated yourself and trust.
4. **`{% for hidden in form.hidden_fields %}`** loops over the hidden inputs that carry the earlier answers. `{{ hidden }}` renders the complete `<input type="hidden">` tag.
5. **`{{ field.id_for_label }}`** gives the `id` that matches the label's `for` attribute. Clicking the label focuses the input, which is an accessibility win for free.
6. **`{% url 'capture:home' %}`** builds a URL from a view name, not from a hard-coded path. If the route changes, the link still works.

The reference template also renders a four-step progress indicator using `forloop.counter`, `{% if forloop.counter == step_number %}` and `aria-current`. Templates can do just enough logic for presentation without becoming a second application.

[TOC](#toc)

<a id="h_23"></a>

## 1.6 Forms and validation

HTML alone cannot guarantee that a date is valid or that a name is not blank. A browser's `required` attribute helps, but anyone can bypass the browser. Validation must happen on the server.

Django forms are classes that describe fields, widgets and cleaning rules. A `forms.CharField` becomes a text input; a `forms.DateField` parses `YYYY-MM-DD`; a `ChoiceField` generates a `<select>`. When you call `form.is_valid()`, Django:

1. converts the raw strings from `request.POST` into Python values;
2. runs field-level validators (`max_length`, date parsing, choices);
3. runs `clean_<field>()` methods for custom rules;
4. runs `clean()` for rules that involve more than one field;
5. stores the result in `form.cleaned_data`.

Here is the final-date form from Challenge 1:

```python
class DateOfBirthForm(forms.Form):
    first_name = forms.CharField(max_length=80, widget=forms.HiddenInput)
    surname = forms.CharField(max_length=80, widget=forms.HiddenInput)
    country = forms.CharField(max_length=80, widget=forms.HiddenInput)
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def clean_date_of_birth(self):
        value = self.cleaned_data["date_of_birth"]
        if value > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return value
```

A `clean_<field>` method must return the cleaned value. Raising `forms.ValidationError` attaches the message to that field, and the template displays it beside the input. This is exactly what happens when a user submits `2999-01-01`.

The hidden fields are declared as forms fields too. That is deliberate: they are validated on every step. An attacker who edits a hidden input to be empty or absurdly long gets a validation error rather than corrupt data. Never trust a hidden field just because the user cannot see it.

[TOC](#toc)

<a id="h_24"></a>

## 1.7 Carrying state without cache

Challenge 1 has no session and no server-side cache. The only place the answers live is the HTML form itself. This is the flow:

![Figure 3 — Challenge 1 carries the answers forward in hidden fields.](images/fig02_no_cache_flow.png)

*Figure 3 — Challenge 1 carries the answers forward in hidden fields.*

Step 1 collects the first name and posts to the surname URL. The surname view validates the incoming first name, then renders a form that contains a hidden input with that value plus the visible surname field. The action of that form posts to the country URL, and so on. At the result step, all four values arrive in one POST.

The surname view is the clearest example:

```python
def challenge1_surname(request):
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    name_form = NameForm(request.POST)
    if not name_form.is_valid():
        return redirect("capture:challenge1_name")

    form = SurnameForm(initial={"first_name": name_form.cleaned_data["first_name"]})
    return render(request, "capture/step_form.html", {
        "form": form,
        "field": form["surname"],
        "form_action": reverse("capture:challenge1_country"),
        # ... other context ...
    })
```

Why does a GET redirect to step 1? A browser reload of `POST /challenge1/surname/` is not a GET; it is a resubmission confirmation. But if the user bookmarks, pastes, or opens the URL later, that is a GET and there is no hidden data. The page has no way to reconstruct the journey, so it starts again. That is the required behaviour, and the `request.method != "POST"` guard implements it in one line.

Why not just put the data in the URL's query string? You could, but the values would be visible in browser history, logs and referrer headers, and the URLs would be ugly. For a learning exercise with a name and a birth date, hidden fields are the right size of tool. For real personal data, think carefully before putting it anywhere in a URL.

There is a small **audit model** in the working solution that records completed captures. It is not used to carry state between steps. It exists so the admin can see what was submitted and so you can practise a model and migration. Do not confuse an audit log with a cache. Challenge 1 still restarts on reload, even though the final submission is saved.

[TOC](#toc)

<a id="h_25"></a>

## 1.8 Exact age arithmetic

Age is calendar arithmetic, not decimal division:

![Figure 4 — Counting completed years and months on a calendar.](images/fig13_age_timeline.png)

*Figure 4 — Counting completed years and months on a calendar.*

The helper in `capture/age.py` avoids a third-party date library and makes the rules explicit:

```python
def completed_age(birth_date: date, on_date: date | None = None) -> Age:
    on_date = on_date or timezone.localdate()
    if birth_date > on_date:
        raise ValueError("A birth date cannot be in the future.")

    total_months = (
        (on_date.year - birth_date.year) * 12
        + (on_date.month - birth_date.month)
    )
    if _add_months(birth_date, total_months) > on_date:
        total_months -= 1

    years, months = divmod(max(total_months, 0), 12)
    return Age(years=years, months=months)
```

The algorithm counts *nominal* month boundaries, then steps back one month if the day-of-month has not been reached. The helper `_add_months` clamps to the end of the target month:

```python
def _add_months(value, months):
    month_index = value.year * 12 + (value.month - 1) + months
    year, zero_based_month = divmod(month_index, 12)
    month = zero_based_month + 1
    day = min(value.day, monthrange(year, month)[1])
    return date(year, month, day)
```

`monthrange(year, month)[1]` returns 28, 29, 30 or 31 depending on the month and leap year. That is why 31 January plus one month becomes 28 or 29 February rather than an invalid date. The result is a `dataclass` with `years` and `months`, and `age_sentence()` formats the required sentence. Keeping the calculation separate from the view means Section 2 can reuse it in an API without copying a single line.

[TOC](#toc)

<a id="h_26"></a>

## 1.9 The result page and the final POST

The result view accepts only a POST. It validates every hidden field and every visible value again, because a POST can arrive from anywhere:

```python
def challenge1_result(request):
    if request.method != "POST":
        return redirect("capture:challenge1_name")

    form = DateOfBirthForm(request.POST)
    if not form.is_valid():
        return render(request, "capture/step_form.html", {
            "form": form,
            "title": "Check your date of birth",
            # ...
        }, status=400)

    data = form.cleaned_data
    sentence = age_sentence(
        data["first_name"], data["surname"], data["country"], data["date_of_birth"]
    )
    return render(request, "capture/result.html", {"sentence": sentence})
```

Returning `status=400` for a validation failure is more honest than a generic 200. It tells monitoring tools and tests that this response is not a successful submission. The template still renders useful HTML, so the user sees the error instead of a blank page.

The result template is intentionally simple:

```django
<p class="eyebrow">Challenge 1 result</p>
<h1>{{ sentence }}</h1>
<p><a href="{% url 'capture:challenge1_name' %}">Start over</a></p>
```

That is the whole feature. It feels small, but it exercises routing, views, forms, validation, template context, CSRF and date logic. Everything else in Django is a variation on this pattern.

[TOC](#toc)

<a id="h_27"></a>

## 1.10 Challenge 2: sessions and pre-filled forms

Challenge 2 looks identical to the user, but the server remembers. Session state lives on the server, keyed by a cookie. The browser only holds the key; it never sees the stored dictionary in the clear.

![Figure 5 — Challenge 2 stores answers in the Django session and pre-fills them on return.](images/fig03_session_flow.png)

*Figure 5 — Challenge 2 stores answers in the Django session and pre-fills them on return.*

The Django session API is a dictionary-like object on `request`:

```python
def challenge2_name(request):
    initial = {"first_name": request.session.get(SESSION_FIRST_NAME, "")}
    form = SessionNameForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        request.session[SESSION_FIRST_NAME] = form.cleaned_data["first_name"]
        return redirect("capture:challenge2_surname")

    return render(request, "capture/step_form.html", {"form": form, ...})
```

Three things make this work:

- **`request.POST or None`** binds the form on a POST and leaves it unbound on a GET. On a GET, `initial` fills the fields with previously saved answers.
- **`request.session[...] = ...`** writes the value. Django saves the session at the end of the request; you do not call `save()` yourself.
- **`redirect()`** after a successful POST implements the POST–Redirect–GET pattern. The browser's next request is a GET, so refreshing the page does not duplicate the submission.

The session keys are constants such as `"capture2_first_name"`, not generic names like `"name"`. Namespacing prevents collisions when the site later stores alerts, filters or preferences in the same session.

A helper sends an incomplete journey to the earliest missing step:

```python
def _challenge2_missing_redirect(request):
    if not request.session.get(SESSION_FIRST_NAME):
        return redirect("capture:challenge2_name")
    if not request.session.get(SESSION_SURNAME):
        return redirect("capture:challenge2_surname")
    # ... country and date of birth ...
    return None
```

Each step calls it before rendering. A visitor who jumps straight to `/challenge2/result/` with an empty session is redirected to the start rather than shown a broken page. This is defensive usability: URLs are public, and users edit them.

The reset view is small and POST-only:

```python
@require_POST
def challenge2_reset(request):
    for key in (SESSION_FIRST_NAME, SESSION_SURNAME, SESSION_COUNTRY, SESSION_DOB):
        request.session.pop(key, None)
    return redirect("capture:challenge2_name")
```

A link that changes state should be a form button, not a bare `<a>` tag. Browsers, crawlers and link previewers may follow GET links at any time. `require_POST` turns an accidental GET into `405 Method Not Allowed` instead of silently wiping the session.

> **Session vs cache.** A Django session is a small, server-side dictionary tied to a browser cookie. A cache is a faster temporary store for arbitrary values, often shared. Sections 1 and 2 use sessions, not a cache. Later sections may cache expensive chart data, and that is a different decision with different invalidation rules.

[TOC](#toc)

<a id="h_28"></a>

## 1.11 Comparing the two challenges

The two flows produce the same sentence. The difference is architectural:

- **Challenge 1** trusts the form to carry state. It is stateless at the server, easy to reason about, and impossible to resume after a reload. It is a good fit for a single, linear, short-lived flow and for teaching HTTP.
- **Challenge 2** trusts a session keyed by a cookie. It supports editing, returning later, and richer wizards. It also introduces session expiry, cookie security and a server-side store that must be maintained.

A useful rule of thumb: if the data is sensitive, avoid hidden fields; use the session, and use HTTPS. If the flow must survive a server restart and be auditable, use the database. If it is a one-off calculation, do not store it at all.

[TOC](#toc)

<a id="h_29"></a>

## 1.12 Tests and checkpoint

Run the project's tests from the working solution:

```bash
cd sourcecode/section_1/working_solution
python manage.py check
python manage.py test
```

The tests cover leap days, month-end clamping, the exact sentence, the redirect-on-GET rule, hidden-field round-tripping and session pre-fill. Manual checks are just as important:

1. Complete Challenge 1. Confirm the sentence uses exact years and months.
2. At step 3, click the browser reload button. Confirm you are back at step 1.
3. Complete Challenge 2. Return to the first name page. Confirm the name is pre-filled.
4. Change the surname and check that the result updates.
5. Press "Start over" and confirm the session values disappear.
6. Submit a future date and confirm the error appears beside the field.
7. Open `/challenge1/result/` in a fresh tab. Confirm it redirects to step 1.

> **If you get stuck.** Compare your `djangofinsim/settings.py`, `capture/forms.py`, `capture/views.py`, `capture/urls.py` and `templates/capture/step_form.html` with the working solution. The skeleton contains the same files with TODO markers, which is a gentler starting point than an empty folder.

[TOC](#toc)

<a id="h_30"></a>

## 1.13 Troubleshooting and extensions

**`TemplateDoesNotExist`** — check `TEMPLATES[0]["DIRS"]`, the `APP_DIRS` flag, and the path inside `render()`. `capture/step_form.html` means `templates/capture/step_form.html` under an app or a configured template directory.

**`CSRF verification failed`** — you omitted `{% csrf_token %}` inside the `<form>`, or you are posting from a different origin. Add the tag; do not disable the middleware.

**`NoReverseMatch`** — a `{% url %}` name or namespace is wrong. Check `app_name = "capture"` and the `name=` values in `capture/urls.py`.

**The page reloads but the form is empty** — for Challenge 2, confirm the view passes `initial=` on GET and that the session key is written on POST. For Challenge 1, confirm `form.hidden_fields` is rendered in the template.

**The age is one month too high** — check the day-of-month comparison. The nominal month count must step back when the day has not yet been reached. Add a test for 15 May → 14 June.

**Extend it.** Add a back button that lets the user revisit a previous Challenge 2 step without losing later answers. Add a "years only" output format. Replace the country dropdown with a text field and a normaliser. Add a small profile page that lists the audit rows for the logged-in user. Each extension is a chance to practise a URL, a view and a template without starting a new project.

[TOC](#toc)

<a id="h_31"></a>

# Section 2 — Contracts: Building and Consuming APIs

> **The brief.** Turn the age calculator and sentence builder into a small JSON API, document it with Swagger, then use that API from a web page. Finally, connect to a public finance endpoint and show the current price of a stock the user types in.

An API is a contract. It says: send me this shape, and I will return that shape, with these status codes when something goes wrong. Once the contract is stable, the browser, a mobile app, a notebook or another service can all use it without knowing how the server is built. In this section the contract is small enough to read in one sitting, which makes it a good place to learn.

<a id="h_32"></a>

## 2.1 Why an API on top of a website?

In Section 1, the view built HTML directly. That is efficient for a human-facing page. It is a poor fit for a phone app or a JavaScript widget, which need data, not a finished page. An API returns data — usually JSON — and lets the client decide how to present it.

The two APIs in Challenge 1 are deliberately simple:

| Endpoint | Method | Input | Output |
|---|---|---|---|
| `/api/build-string/` | POST | `{"parts": ["Ada", "Lovelace", 42]}` | `{"result": "Ada Lovelace 42"}` |
| `/api/age/` | POST | `{"birth_date": "1990-05-20"}` | `{"age": "36 yrs and 6 months"}` |

The third endpoint, `/api/quote/`, reads a public finance source and returns the current price for a ticker. It has a different failure profile from the first two: the network can time out, the provider can rate-limit, and the payload can change. That is the point of the challenge.

![Figure 6 — The API layers: view, serializer, service and response.](images/fig04_api_layers.png)

*Figure 6 — The API layers: view, serializer, service and response.*

[TOC](#toc)

<a id="h_33"></a>

## 2.2 The shape of a JSON API

HTTP has **methods** (also called verbs). The ones you need are:

- **GET** — read something. Should not change server state.
- **POST** — create something or trigger an action. Used here to submit a list or a date.
- **PUT / PATCH** — replace or partially update something (Section 3).
- **DELETE** — remove something.

HTTP also has **status codes**. The useful subset:

| Code | Meaning | When we return it |
|---|---|---|
| 200 | OK | Valid request, valid result |
| 201 | Created | A new database row was created |
| 400 | Bad Request | Missing field, wrong type, invalid date |
| 401 | Unauthorized | Not logged in |
| 403 | Forbidden | Logged in, but not allowed |
| 404 | Not Found | No such ticker or page |
| 405 | Method Not Allowed | A GET on a POST-only endpoint |
| 429 | Too Many Requests | Rate limit exceeded (Section 9) |
| 500 | Server Error | A bug or an unhandled dependency failure |

A well-behaved API uses these codes instead of returning `200 OK` with an error message buried in the body. Clients, proxies and monitoring tools all understand status codes.

A **serializer** is the boundary between untyped input and trusted Python. It validates the JSON, converts types, and produces the response shape. In Django REST Framework (DRF), serializers look similar to Django forms but work with dictionaries and JSON.

[TOC](#toc)

<a id="h_34"></a>

## 2.3 Install DRF and wire Swagger

Install the API dependencies:

```bash
pip install djangorestframework drf-spectacular
```

Add them to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... Django apps ...
    "rest_framework",
    "drf_spectacular",
    "capture",
    "api",
]
```

Configure DRF and the schema generator in `djangofinsim/settings.py`:

```python
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
}

SPECTACULAR_SETTINGS = {
    "TITLE": "DjangoFinSim API",
    "DESCRIPTION": "Teaching API for strings, ages and market quotes.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
```

Create the app:

```bash
python manage.py startapp api
```

Wire the API into `djangofinsim/urls.py`:

```python
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="api-schema"),
        name="api-docs",
    ),
    path("api/", include("api.urls")),
    path("", include("capture.urls")),
]
```

**What Swagger is.** OpenAPI is a machine-readable description of an HTTP API: paths, methods, parameters, request bodies, response schemas and authentication. Swagger UI is a web page that reads that description and lets a human browse it and press **Try it out**. `drf-spectacular` generates the OpenAPI document from your DRF views and serializers; `SpectacularSwaggerView` serves the UI. You are not writing documentation by hand and hoping it stays true. The documentation is generated from the same code that serves the requests.

Open `http://127.0.0.1:8000/api/docs/` after you create the endpoints. You should see the three operations, their request bodies and their response shapes.

[TOC](#toc)

<a id="h_35"></a>

## 2.4 Challenge 1a: build a sentence from a mixed list

Create `api/serializers.py`. The request serializer is the contract for the body:

```python
import math
from rest_framework import serializers

class BuildStringRequestSerializer(serializers.Serializer):
    parts = serializers.ListField(
        child=serializers.JSONField(),
        allow_empty=False,
    )

    def validate_parts(self, parts):
        for part in parts:
            if isinstance(part, bool) or not isinstance(part, (str, int, float)):
                raise serializers.ValidationError(
                    "Each part must be a string or a number."
                )
            if isinstance(part, float) and not math.isfinite(part):
                raise serializers.ValidationError(
                    "Numbers must be finite (not NaN or infinity)."
                )
        return parts
```

`ListField(child=JSONField())` accepts any JSON value in the list; `validate_parts` narrows that to strings and finite numbers. Why reject booleans explicitly? In Python, `bool` is a subclass of `int`, so `True` would sneak through an `isinstance(part, (int, float))` check. JSON `true` is not a number, and the contract says strings and numbers, so it is rejected.

The view is tiny:

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(["POST"])
def build_string(request):
    serializer = BuildStringRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    result = " ".join(str(part) for part in serializer.validated_data["parts"])
    return Response({"result": result})
```

`@api_view(["POST"])` does three jobs: it restricts the HTTP method, gives you a DRF `request` with parsed JSON, and makes sure the function returns a DRF `Response`. `is_valid(raise_exception=True)` raises a `ValidationError`, which DRF converts into a `400` response with field-level JSON errors. You do not write a manual `if not valid: return Response(..., status=400)`.

The response contract is expressed in a second serializer:

```python
class BuildStringResponseSerializer(serializers.Serializer):
    result = serializers.CharField()
```

It is not used to validate the outgoing value at runtime, but it tells Swagger what the response looks like. Accurate response schemas are part of the API contract, not decoration.

[TOC](#toc)

<a id="h_36"></a>

## 2.5 Challenge 1b: the age endpoint

The age endpoint reuses `capture/age.py` from Section 1. That sharing is the point: business logic belongs in a plain Python module, not duplicated inside views.

```python
from capture.age import completed_age

class AgeRequestSerializer(serializers.Serializer):
    birth_date = serializers.DateField()

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Birth date cannot be in the future.")
        return value

@api_view(["POST"])
def age(request):
    serializer = AgeRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    value = completed_age(serializer.validated_data["birth_date"])
    return Response({"age": f"{value.years} yrs and {value.months} months"})
```

`serializers.DateField` accepts an ISO date such as `"1990-05-20"` and converts it to a `datetime.date`. An impossible date such as `"1990-02-31"` produces a 400 without any custom code. The custom validator adds the future-date rule. The response is a string, exactly as specified: `"36 yrs and 6 months"`.

Test it with `curl`:

```bash
curl -s -X POST http://127.0.0.1:8000/api/build-string/ \
  -H "Content-Type: application/json" \
  -d '{"parts": ["Hello", "world", 42, 3.5]}'
```

Expected:

```json
{"result": "Hello world 42 3.5"}
```

```bash
curl -s -X POST http://127.0.0.1:8000/api/age/ \
  -H "Content-Type: application/json" \
  -d '{"birth_date": "1990-05-20"}'
```

Expected, depending on today's date:

```json
{"age": "36 yrs and 6 months"}
```

A malformed body should return 400, not 500:

```bash
curl -i -X POST http://127.0.0.1:8000/api/age/ \
  -H "Content-Type: application/json" \
  -d '{"birth_date": "not-a-date"}'
```

Read the status line and the JSON error. This is how a client knows what to fix.

[TOC](#toc)

<a id="h_37"></a>

## 2.6 Challenge 2: consuming the API from a web page

Challenge 2 repeats Section 1's no-cache capture, but the final sentence is produced by calling the two APIs from JavaScript. The page is a single HTML document with four steps. The answers live in a JavaScript object in memory, not in a Django session and not in hidden inputs. Reloading the page starts again, which matches the "no cache" spirit.

The flow is:

1. The user enters a first name and surname; JavaScript stores them in an object.
2. The country is added.
3. The date of birth is added.
4. JavaScript calls `POST /api/build-string/` with the name, surname and country parts.
5. JavaScript calls `POST /api/age/` with the birth date.
6. The page composes: `<result of build-string> is <age> old.`

The fetch calls look like this:

```javascript
function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^|;\\s*)" + name + "=([^;]*)"));
  return match ? decodeURIComponent(match[2]) : "";
}

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(JSON.stringify(data));
  }
  return data;
}
```

Why the CSRF token? Django's CSRF protection applies to unsafe methods, including `POST`, even when the body is JSON. The JavaScript sends the token in the `X-CSRFToken` header. The token is available in the `csrftoken` cookie once the page has rendered `{% csrf_token %}` (or the view has called `ensure_csrf_cookie`). Without it, the request is rejected with 403.

The final calculation in the page:

```javascript
const built = await postJSON("/api/build-string/", {
  parts: [state.firstName, state.surname, "from", state.country],
});
const aged = await postJSON("/api/age/", { birth_date: state.dob });
result.textContent = `${built.result} is ${aged.age} old.`;
```

The page must handle failures. A network error, a 400 validation error or a provider outage should show a friendly message and a retry button, not a frozen spinner. This is a recurring theme: an API has more failure modes than a server-rendered page because two systems can fail.

> **Why use the API from the same Django project?** In a real system the page and API might be on different hosts. Doing it here demonstrates the separation without adding CORS, an extra server or a deployment problem. The browser still makes real HTTP requests and still has to handle real JSON.

[TOC](#toc)

<a id="h_38"></a>

## 2.7 Challenge 3: a current stock quote

The finance endpoint uses Yahoo Finance's public chart endpoint:

```text
https://query1.finance.yahoo.com/v8/finance/chart/AAPL?interval=1d&range=1d
```

The relevant fields are in `chart.result[0].meta`: `regularMarketPrice`, `currency` and `regularMarketTime`. The adapter in `api/finance.py` parses them, converts the timestamp to UTC ISO-8601, and returns a small dictionary:

```python
{
    "ticker": "AAPL",
    "price": 232.18,
    "currency": "USD",
    "as_of": "2026-12-03T21:00:00Z",
    "source": "Yahoo Finance",
}
```

The adapter has a **demo fallback**:

```python
def get_quote(ticker):
    ticker = ticker.upper()
    try:
        return fetch_live_quote(ticker)
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError):
        return demo_quote(ticker)
```

`demo_quote()` returns a stable price derived from the ticker's SHA-256 digest, a fixed timestamp, and `source: "Demo data (Yahoo Finance unavailable)"`. Stable matters: tests and screenshots do not change every time the network is down. A visible source field matters more: the user must never mistake a fallback for a live quote.

The endpoint validates the ticker with a regex before it touches the network:

```python
ticker = serializers.RegexField(regex=r"^[A-Za-z0-9.^=-]{1,20}$", max_length=20)
```

This is input validation, not security theatre. It prevents a user from injecting arbitrary path segments into the URL and keeps the upstream request predictable. It does not guarantee the ticker exists; Yahoo returns an error for that, and the fallback catches it.

The quote page at `/quote/` has a small form:

```django
<form method="get" action="{% url 'capture:quote' %}">
  <label for="ticker">Ticker</label>
  <input id="ticker" name="ticker" value="{{ ticker }}" placeholder="AAPL">
  <button type="submit">Get quote</button>
</form>
```

A GET form is correct here because the operation is a read. The view reads `request.GET.get("ticker")`, calls `get_quote()`, and renders the result with its source and timestamp. Using a GET also makes the result linkable and bookmarkable.

Try these:

```bash
curl -s "http://127.0.0.1:8000/api/quote/?ticker=AAPL"
curl -s "http://127.0.0.1:8000/api/quote/?ticker=NOTATICKER"
```

The second request still returns 200 with fallback data, because this tutorial treats an unavailable provider as a degraded success. In a production trading system you would choose differently: a 503 with `Retry-After` might be safer than fabricated prices. The correct behaviour depends on the contract and on what the client will do with the data. Document the choice.

> **Never treat this quote as executable market data.** Yahoo's public endpoint is not a licensed trading feed, may be delayed, and has no SLA. The fallback exists for learning, not for decisions.

[TOC](#toc)

<a id="h_39"></a>

## 2.8 Documenting the quote operation

Swagger should show the `ticker` query parameter and the five response fields. The `@extend_schema` decorator adds that metadata:

```python
@extend_schema(
    tags=["Market data"],
    summary="Get a current quote, with a labelled demo fallback",
    parameters=[OpenApiParameter(
        name="ticker", type=str,
        location=OpenApiParameter.QUERY, required=True,
    )],
    responses={200: QuoteResponseSerializer},
)
@api_view(["GET"])
def quote(request):
    ...
```

Run `python manage.py spectacular --file schema.yaml --validate` to check the generated document. A schema that validates is not proof that the API behaves, but it catches missing response declarations and malformed metadata early. In a larger project this command belongs in continuous integration.

[TOC](#toc)

<a id="h_40"></a>

## 2.9 Error handling, retries and timeouts

The finance call sets a four-second timeout and a descriptive `User-Agent`. Both are basic manners and basic resilience:

```python
requests.get(url, timeout=4, headers={"User-Agent": "djangofinsim-tutorial/1.0"})
```

Without a timeout, one slow provider can tie up a web worker indefinitely. A retry with exponential backoff is appropriate for transient failures, but only when the operation is safe to repeat. Reading a quote is safe; charging a credit card is not. If you add retries, cap them (for example three attempts) and add jitter so every client does not retry at the same instant.

Distinguish these cases in logs:

- **Network failure** — DNS, connection refused, timeout.
- **HTTP error** — 401, 403, 429, 500 from the provider.
- **Payload error** — JSON shape changed or the price is missing.
- **Business error** — the ticker does not exist.

The tutorial's single fallback is a teaching simplification. A production adapter would probably raise a typed exception and let the view decide between a stale cache, a 503 and a clear error page.

[TOC](#toc)

<a id="h_41"></a>

## 2.10 Tests and checkpoint

Run:

```bash
cd sourcecode/section_2/working_solution
python manage.py check
python manage.py test
```

The tests cover:

- a valid build-string request and its exact output;
- booleans, nulls and empty lists rejected with 400;
- a valid age request, an impossible date and a future date;
- the quote fallback when the provider fails, without making a real network call;
- the API capture page and quote page rendering.

Manual checks:

1. Open Swagger at `/api/docs/` and use **Try it out** on both POST endpoints.
2. Send a valid and an invalid request with `curl`; compare status codes.
3. Open `/api-capture/`, complete the four steps, and confirm the final sentence uses both APIs. Use the browser's Network tab to see the JSON requests.
4. Reload `/api-capture/`; confirm it starts again.
5. Open `/quote/`, try `AAPL`, then a nonsense ticker. Confirm the source field tells you when fallback data is being used.
6. Stop your network connection and retry the quote. Confirm the page still works with a clearly labelled fallback.

> **If you get stuck.** Compare `api/serializers.py`, `api/views.py`, `api/finance.py`, the API templates and the JavaScript with the working solution. The skeleton contains the URL wiring and the page shells, with TODO markers where the logic belongs.

[TOC](#toc)

<a id="h_42"></a>

## 2.11 Troubleshooting and extensions

**Swagger shows no endpoints** — check `DEFAULT_SCHEMA_CLASS`, that `api` is in `INSTALLED_APPS`, and that `api/urls.py` is included before the catch-all URLconf. Visit `/api/schema/` directly.

**403 on the JavaScript POST** — the CSRF cookie is missing or the header name is wrong. Render `{% csrf_token %}` in the page, read the `csrftoken` cookie, and send `X-CSRFToken`. Do not add `@csrf_exempt` to "fix" it.

**The quote is always demo data** — check your network, the provider's status, the response shape and the server logs. The fallback logs a warning with a traceback. Set `DEBUG=True` and inspect the terminal.

**Numbers come back as strings** — `build-string` deliberately stringifies every part with `str()`. If you need typed output, define a richer response contract.

**Extend it.** Add a `/api/health/` endpoint. Add a batch quote endpoint that accepts several tickers but is rate-limited. Return a 404 for an unknown ticker and update the Swagger schema. Add an API version prefix (`/api/v1/`) and explain what would break if you removed it. Add a unit test that mocks `requests.get` and asserts that the request URL and headers are correct.

[TOC](#toc)

<a id="h_43"></a>

# Section 3 — The Vault: PostgreSQL, Models and History

> **The brief.** Stop throwing data away. Design two PostgreSQL tables — one for tickers and one for price snapshots — and let Django use them. Write a script that fetches current quotes for a list of stocks and stores them. Then build a web page where a visitor picks a ticker from a drop-down and sees its stored price history.

The previous section fetched a price and displayed it. That is not an observatory; it is a window. To see a trend, compare dates, draw a chart and send an alert, prices must be stored with timestamps. This section introduces the relational model, Django's ORM, migrations, a plain PostgreSQL DDL script, a management command and a read-only API over the same rows.

The working project is standalone: it does not import Section 2's code. It starts a fresh `djangofinsim`-style project with a `stocks` app and an `api` app, and it defaults to PostgreSQL while supporting SQLite for a quick demo.

<a id="h_44"></a>

## 3.1 From files to a database

A spreadsheet is a database with poor discipline. A CSV file is a database with no constraints. A real database gives you:

- **types** — a price is numeric, not "twelve-ish";
- **constraints** — a ticker symbol is unique; a price cannot be null;
- **relationships** — every price belongs to a known ticker;
- **transactions** — a failed write leaves no half-finished state;
- **concurrent access** — two users can read while one writes;
- **indexes** — looking up one ticker's latest prices does not scan everything;
- **durability** — a crash does not silently lose the last hour.

Django's ORM is a Python layer over SQL. It is not a replacement for SQL. You will write Python (`Ticker.objects.get(...)`) most of the time, but you must understand the generated SQL to design indexes, diagnose slow pages and write a DDL script that means the same thing as the models.

[TOC](#toc)

<a id="h_45"></a>

## 3.2 Set up PostgreSQL

You have two good options. Choose one.

<a id="h_46"></a>

### Option A — Docker Compose (recommended for learning)

The working solution includes a `docker-compose.yml`:

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: stocks
      POSTGRES_USER: stocks
      POSTGRES_PASSWORD: stocks
    ports:
      - "5432:5432"
    volumes:
      - stock_data:/var/lib/postgresql/data
volumes:
  stock_data:
```

Start it:

```bash
cd sourcecode/section_3/working_solution
cp .env.example .env
docker compose up -d db
docker compose ps
```

The container reports healthy when PostgreSQL is ready. The data survives `docker compose down`; it is removed only if you also pass `-v`.

<a id="h_47"></a>

### Option B — a local PostgreSQL installation

On macOS with Homebrew:

```bash
brew install postgresql@16
brew services start postgresql@16
createdb stocks
psql -d stocks -c "CREATE USER stocks WITH PASSWORD 'stocks';"
psql -d stocks -c "GRANT ALL PRIVILEGES ON DATABASE stocks TO stocks;"
```

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl enable --now postgresql
sudo -u postgres psql -c "CREATE USER stocks WITH PASSWORD 'stocks';"
sudo -u postgres psql -c "CREATE DATABASE stocks OWNER stocks;"
```

On Windows, install the official PostgreSQL 16 installer, keep the default port 5432, and use pgAdmin or `psql` to create the database and user. Add `C:\Program Files\PostgreSQL\16\bin` to `PATH` if you want `psql` in every terminal.

The project reads `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, or a single `DATABASE_URL`. Copy `.env.example` to `.env` and adjust. Never commit `.env`.

<a id="h_48"></a>

### Option C — SQLite for a two-minute demo

```bash
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py seed_demo_data
USE_SQLITE=1 python manage.py runserver
```

SQLite is excellent for tests and classroom demos. It is not the target of this section. The DDL and the production settings are PostgreSQL-specific where it matters.

[TOC](#toc)

<a id="h_49"></a>

## 3.3 The schema

The data model is intentionally small:

![Figure 7 — Ticker and PriceSnapshot: a one-to-many relationship.](images/fig05_schema.png)

*Figure 7 — Ticker and PriceSnapshot: a one-to-many relationship.*

**`stocks_ticker`** holds one row per company or fund: a primary key, a unique symbol, a human-readable name, and a creation timestamp.

**`stocks_pricesnapshot`** holds one row per observation: a primary key, a foreign key to the ticker, a numeric price, a timezone-aware timestamp, and the source of the observation.

The unique constraint on `(ticker_id, observed_at)` is the most important design decision. It makes a loader **idempotent**: running `fetch_prices AAPL` twice in the same minute updates the existing row rather than creating a duplicate. Without it, every scheduled run would multiply the table and every chart would show phantom observations.

<a id="h_50"></a>

### The PostgreSQL DDL

The file is `db/schema.sql` in the working solution. Read it as the database's view of the truth:

```sql
BEGIN;

CREATE TABLE stocks_ticker (
    id          bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    symbol      varchar(16) NOT NULL UNIQUE,
    name        varchar(128) NOT NULL,
    created_at  timestamp with time zone NOT NULL DEFAULT now()
);

CREATE TABLE stocks_pricesnapshot (
    id           bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    ticker_id    bigint NOT NULL REFERENCES stocks_ticker(id) ON DELETE CASCADE,
    price        numeric(12, 4) NOT NULL,
    observed_at  timestamp with time zone NOT NULL,
    source       varchar(64) NOT NULL,
    CONSTRAINT uniq_price_ticker_observed_at UNIQUE (ticker_id, observed_at)
);

CREATE INDEX stocks_prices_ticker_obs_idx
    ON stocks_pricesnapshot (ticker_id, observed_at DESC);
CREATE INDEX stocks_prices_observed_idx
    ON stocks_pricesnapshot (observed_at);

COMMIT;
```

A few choices deserve explanation:

- **`numeric(12, 4)`** stores exact decimal values. Never use `float` for money. Binary floating point cannot represent `0.10` exactly, and repeated arithmetic accumulates error. Django's `DecimalField` maps to `numeric`.
- **`timestamp with time zone`** stores an instant, not a wall-clock reading. PostgreSQL normalises it to UTC internally. Django's `USE_TZ = True` plus `DateTimeField` produces this type. Store UTC; format in the user's timezone at the edge.
- **`ON DELETE CASCADE`** means deleting a ticker deletes its prices. That is convenient for a tutorial and dangerous in production. For an audit-sensitive system, use `RESTRICT` or a soft delete instead, and decide deliberately.
- **The composite index** on `(ticker_id, observed_at DESC)` matches the most common query: "the latest N prices for this ticker". PostgreSQL can walk the index backwards and stop after N rows.
- **The `observed_at` index** supports global time-range queries such as "everything fetched in the last hour".

Run the DDL manually only if you are provisioning a database outside Django:

```bash
psql "postgresql://stocks:stocks@localhost:5432/stocks" -f db/schema.sql
```

If you create the tables by hand, tell Django the initial migration is already applied:

```bash
python manage.py migrate --fake-initial
```

For a normal Django project, **do not run the DDL by hand**. Use migrations, which are versioned, reversible and able to carry data changes. The DDL script is included because seeing the SQL is educational and because some production environments require a DBA-reviewed schema script.

[TOC](#toc)

<a id="h_51"></a>

## 3.4 Models: the Python view of the schema

`stocks/models.py`:

```python
class Ticker(models.Model):
    symbol = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["symbol"]

    def __str__(self):
        return f"{self.symbol} — {self.name}"


class PriceSnapshot(models.Model):
    ticker = models.ForeignKey(Ticker, on_delete=models.CASCADE, related_name="prices")
    price = models.DecimalField(max_digits=12, decimal_places=4)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=64, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["ticker", "observed_at"],
                name="uniq_price_ticker_observed_at",
            )
        ]
        indexes = [
            models.Index(fields=["ticker", "-observed_at"]),
            models.Index(fields=["observed_at"]),
        ]
```

`ForeignKey` is the one-to-many relationship. `on_delete=models.CASCADE` mirrors the SQL. `related_name="prices"` gives you the reverse accessor: `ticker.prices.all()` returns that ticker's snapshots.

`__str__` is not cosmetic. It is what Django admin, shell output and error messages show. A useful `__str__` turns `PriceSnapshot object (42)` into `AAPL @ 232.1800 on 2026-12-03 16:00`.

`Meta.ordering = ["-observed_at"]` means every unsuffixed query returns newest first. That is convenient, but it is not free: ordering a large table without an index is expensive. The composite index covers it.

[TOC](#toc)

<a id="h_52"></a>

## 3.5 Migrations

Create and apply migrations:

```bash
python manage.py makemigrations stocks
python manage.py migrate
```

`makemigrations` reads the models, compares them with the migration history, and writes a Python file such as `stocks/migrations/0001_initial.py`. `migrate` applies the pending files to the database and records them in `django_migrations`.

Read `0001_initial.py`. You will see `CreateModel`, `AddField` and `AddConstraint` operations. The migration is code: it belongs in version control, it can be reviewed, and it must never be edited after it has been applied to a shared database. To change a schema later, create a new migration.

Useful commands:

```bash
python manage.py showmigrations stocks
python manage.py sqlmigrate stocks 0001
python manage.py makemigrations --check --dry-run
```

`sqlmigrate` prints the SQL that a migration will run. This is the bridge between the ORM and the DDL. If you are ever unsure what Django is about to do to your database, read this output before running `migrate`.

[TOC](#toc)

<a id="h_53"></a>

## 3.6 CRUD with the ORM

The four operations you already know in SQL have direct ORM equivalents.

**Create:**

```python
from stocks.models import Ticker, PriceSnapshot
from decimal import Decimal
from django.utils import timezone

apple = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
PriceSnapshot.objects.create(
    ticker=apple,
    price=Decimal("232.1800"),
    observed_at=timezone.now(),
    source="manual",
)
```

**Read:**

```python
Ticker.objects.all()
Ticker.objects.get(symbol="AAPL")
Ticker.objects.filter(name__icontains="apple")
apple.prices.order_by("-observed_at")[:30]
PriceSnapshot.objects.filter(observed_at__date=timezone.localdate())
```

**Update:**

```python
apple.name = "Apple Inc. (NASDAQ: AAPL)"
apple.save(update_fields=["name"])

PriceSnapshot.objects.filter(ticker=apple, source="manual").update(source="verified")
```

**Delete:**

```python
PriceSnapshot.objects.filter(observed_at__lt=cutoff).delete()
apple.delete()  # cascades to its snapshots
```

The ORM is lazy: `Ticker.objects.all()` builds a `QuerySet` but does not hit the database until you iterate, slice or serialise it. This is why you can chain filters cheaply. It is also why a template that loops over a queryset executes the query while the page is rendering.

Use `update_or_create` for idempotent writes:

```python
snapshot, created = PriceSnapshot.objects.update_or_create(
    ticker=ticker,
    observed_at=quote["observed_at"],
    defaults={"price": quote["price"], "source": quote["source"]},
)
```

`created` is `True` on insert and `False` on update. That boolean is useful for logging and for counting how many new rows a command actually added.

[TOC](#toc)

<a id="h_54"></a>

## 3.7 Challenge 1: fetch and store a list of quotes

The command lives at `stocks/management/commands/fetch_prices.py`. Django discovers any module in a `management/commands/` package and exposes it through `manage.py`. The file must define a `Command` class that inherits `BaseCommand`.

Add arguments:

```python
def add_arguments(self, parser):
    parser.add_argument("symbols", nargs="*", help="Ticker symbols, e.g. AAPL MSFT")
    parser.add_argument("--tickers", dest="ticker_option",
                        help="Comma-separated additional symbols.")
```

The handler collects, normalises and de-duplicates the symbols while preserving order:

```python
requested = list(options["symbols"])
if options["ticker_option"]:
    requested.extend(part.strip() for part in options["ticker_option"].split(",") if part.strip())
symbols = list(dict.fromkeys(s.upper() for s in requested if s.strip()))
if not symbols:
    raise CommandError("Provide at least one ticker.")
```

For each symbol:

```python
quote = fetch_quote(symbol)  # Yahoo, or labelled demo fallback
with transaction.atomic():
    ticker, _ = Ticker.objects.update_or_create(
        symbol=quote["symbol"],
        defaults={"name": quote.get("name") or symbol},
    )
    snapshot, created = PriceSnapshot.objects.update_or_create(
        ticker=ticker,
        observed_at=quote["observed_at"],
        defaults={"price": quote["price"], "source": quote["source"]},
    )
```

The `transaction.atomic()` block matters. If creating the ticker succeeds but creating the snapshot fails, the whole block rolls back. You never get a ticker with no price because of a partial write.

Run it:

```bash
python manage.py fetch_prices AAPL MSFT TSLA
python manage.py fetch_prices --tickers AAPL,MSFT,GOOGL
```

Then inspect the rows:

```bash
python manage.py shell
```

```python
from stocks.models import Ticker, PriceSnapshot
Ticker.objects.all()
PriceSnapshot.objects.count()
PriceSnapshot.objects.first()
```

The finance adapter in `stocks/services/finance.py` is the same pattern as Section 2: a live Yahoo request with a short timeout, a strict symbol regex, a deterministic demo fallback, and `source` values (`yahoo` or `demo`) that make the provenance visible. The command prints `DEMO` when the fallback is used.

`seed_demo_data` creates five familiar tickers and 30 business days of deterministic history:

```bash
python manage.py seed_demo_data
python manage.py seed_demo_data --days 90
```

The history is synthetic and clearly labelled. It exists so the charts and pages have something to show on a plane, in a classroom or behind a corporate proxy.

[TOC](#toc)

<a id="h_55"></a>

## 3.8 Challenge 2: a historical price page

The home page lists tickers in a drop-down and shows the latest stored price. The detail page is a normal Django view:

```python
def ticker_detail(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol.strip())
    try:
        limit = int(request.GET.get("limit", 30))
    except (TypeError, ValueError):
        limit = 30
    limit = max(1, min(limit, 200))
    prices = ticker.prices.all()[:limit]
    return render(request, "stocks/detail.html", {
        "ticker": ticker, "prices": prices, "limit": limit,
    })
```

`get_object_or_404` turns an unknown symbol into a proper 404 instead of a `DoesNotExist` traceback. `symbol__iexact` makes `aapl` and `AAPL` the same company. Clamping `limit` protects the server from `?limit=99999999`; never pass a user-supplied integer straight into a database query without a bound.

The home view annotates each ticker with its latest price using a correlated subquery:

```python
latest = PriceSnapshot.objects.filter(ticker=OuterRef("pk")).order_by("-observed_at")
tickers = Ticker.objects.annotate(
    latest_price=Subquery(latest.values("price")[:1]),
    latest_observed_at=Subquery(latest.values("observed_at")[:1]),
)
```

`OuterRef("pk")` refers to the ticker in the outer query. The subquery is evaluated per ticker, but the database optimiser handles it in one statement. The alternative — a Python loop calling `ticker.prices.first()` for every row — is the classic **N+1 query problem**. With five tickers it is invisible; with five hundred it is a performance incident.

The drop-down is a GET form:

```django
<form method="get" action="{% url 'stocks:home' %}">
  <label for="symbol">Choose a ticker</label>
  <select id="symbol" name="symbol" onchange="this.form.submit()">
    {% for ticker in tickers %}
      <option value="{{ ticker.symbol }}">{{ ticker.symbol }} — {{ ticker.name }}</option>
    {% endfor %}
  </select>
  <noscript><button type="submit">Show</button></noscript>
</form>
```

The view redirects `/?symbol=AAPL` to `/stocks/AAPL/`, which keeps the page canonical and bookmarkable. The drop-down works without JavaScript because of the `<noscript>` button; the `onchange` is an enhancement, not a requirement.

The table uses the `date` and `floatformat` filters:

```django
{{ snapshot.observed_at|date:"Y-m-d H:i" }}
{{ snapshot.price|floatformat:2 }}
```

Django stores UTC. The template formats it for display. If you add users in different timezones, activate their timezone with `timezone.activate()` and let the `date` filter handle the conversion.

[TOC](#toc)

<a id="h_56"></a>

## 3.9 The same data through the API

The `api` app exposes read-only endpoints:

```text
GET /api/tickers/
GET /api/prices/<symbol>/?limit=30
GET /api/quote/<symbol>/
GET /api/schema/
GET /api/docs/
```

The history endpoint uses a DRF serializer and a bounded query:

```python
@api_view(["GET"])
def price_history(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol.strip())
    limit = parse_limit(request.query_params.get("limit", "30"))
    snapshots = ticker.prices.all()[:limit]
    return Response(PriceSnapshotSerializer(snapshots, many=True).data)
```

The API and the HTML page read the same rows through the same ORM. The page adds HTML and CSS; the API adds JSON. This is the practical benefit of separating data access from presentation: there is one source of truth for "AAPL's history".

![Figure 8 — Every quote flows through one adapter into PostgreSQL, then out to the site and the API.](images/fig06_pipeline.png)

*Figure 8 — Every quote flows through one adapter into PostgreSQL, then out to the site and the API.*

[TOC](#toc)

<a id="h_57"></a>

## 3.10 Idempotency, time and money

Three details will save you from painful bugs later.

**Use timezone-aware datetimes.** `datetime.now()` without a timezone is ambiguous. Use `django.utils.timezone.now()` or `datetime(..., tzinfo=timezone.utc)`. A price observed at 16:00 in New York is not the same instant as 16:00 in London. Store the instant, format the local time at the edge.

**Use Decimal for prices.** Parse strings into `Decimal`, not `float`. `Decimal("0.1") + Decimal("0.2")` is exactly `0.3`; the float version is not. Database `numeric` and Django `DecimalField` preserve the scale you declare.

**Make every ingestion job idempotent.** A scheduler will retry. A deploy will restart the job. A human will run it twice. The unique constraint plus `update_or_create` turns "oops, duplicate" into "updated the same observation". Design for the second run from the beginning.

A useful diagnostic query in PostgreSQL:

```sql
SELECT t.symbol, count(*) AS snapshots, max(p.observed_at) AS latest
FROM stocks_pricesnapshot p
JOIN stocks_ticker t ON t.id = p.ticker_id
GROUP BY t.symbol
ORDER BY t.symbol;
```

Run it with `psql` to prove the ORM and the database agree. Reading the raw SQL every so often keeps you honest.

[TOC](#toc)

<a id="h_58"></a>

## 3.11 Tests and checkpoint

Run:

```bash
cd sourcecode/section_3/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover the unique constraint, command idempotency, the history page, the drop-down, API limits and the demo fallback. Manual checks:

1. Start PostgreSQL and run `python manage.py migrate`.
2. Run `python manage.py seed_demo_data`. Open `/` and confirm five tickers.
3. Select AAPL and confirm the history table is newest first.
4. Run `python manage.py fetch_prices AAPL` twice. Confirm the snapshot count does not explode.
5. Query the same data with `curl http://127.0.0.1:8000/api/prices/AAPL/?limit=5`.
6. Open `/api/docs/` and inspect the history operation.
7. Run `python manage.py sqlmigrate stocks 0001` and compare it with `db/schema.sql`.

> **If you get stuck.** Compare `stocks/models.py`, the migration, `db/schema.sql`, `stocks/services/finance.py`, the two management commands and `stocks/views.py` with the working solution. The skeleton has the project and models started but leaves the query, command and page logic as TODOs.

[TOC](#toc)

<a id="h_59"></a>

## 3.12 Troubleshooting and extensions

**`connection refused` on port 5432** — PostgreSQL is not running, or the port is different. `docker compose ps` and `pg_isready -h localhost -p 5432` tell you which.

**`password authentication failed`** — the `.env` values and the database user disagree. Test directly with `psql "postgresql://stocks:stocks@localhost:5432/stocks"`.

**`no such table`** — you ran the server without `migrate`, or pointed at a different database. Check `DATABASES` and `showmigrations`.

**Duplicate rows** — the unique constraint is missing, or the observation timestamp includes microseconds so "the same minute" is not actually the same value. Normalise timestamps before the upsert.

**Sorting is slow** — confirm the composite index exists with `\d stocks_pricesnapshot` in `psql`, and inspect the query plan with `EXPLAIN ANALYZE`.

**Extend it.** Add a `Market` model and relate it to `Ticker`. Add a `Currency` field and a conversion table. Implement retention: delete snapshots older than one year. Add pagination to the API. Add a bulk import command that reads a CSV and wraps it in a transaction. Add an `ingested_at` audit column and an ingestion log table.

[TOC](#toc)

<a id="h_60"></a>

# Section 4 — The Gatehouse: Security and Administration

> **The brief.** Put the observatory behind a login. Let a new visitor create an account. Give staff a way to block an account immediately — including ending a session that is already open. Then add the administrative tools and security settings that make those promises real.

A stock site that anyone can read is not necessarily wrong, but a stock site that anyone can administer is a catastrophe. This section is about the difference between **authentication** (who are you?), **authorisation** (what may you do?), and **administration** (how do trusted people manage the system without writing SQL by hand?). You will use Django's built-in auth system rather than inventing password storage, and you will add one small piece of custom middleware to make account blocking take effect at once.

![Figure 9 — Authentication, authorisation and immediate account blocking.](images/fig07_auth_flow.png)

*Figure 9 — Authentication, authorisation and immediate account blocking.*

<a id="h_61"></a>

## 4.1 The threat model, briefly

You are not building a bank, but the same categories of mistake apply:

| Risk | Example | Control in this section |
|---|---|---|
| Credential theft | Passwords stored in plain text | Django's password hashers and validators |
| Session hijacking | Cookie stolen over HTTP | HTTPS and `Secure` cookies (Section 9) |
| Cross-site request forgery | A malicious site posts to `/accounts/block/` | CSRF middleware and `{% csrf_token %}` |
| Privilege escalation | A normal user blocks an admin | Staff-only checks and `PermissionDenied` |
| Stale access | A blocked user keeps using an open session | Custom middleware and `is_active` |
| Enumeration | Login page reveals which usernames exist | Generic authentication errors |
| Brute force | Repeated password guesses | Rate limiting and account lockout (Section 9) |
| Information leakage | `DEBUG=True` tracebacks in public | `DEBUG=False` and custom error pages |

The goal is not to tick every box in one section. The goal is to know which box is which, and to avoid the beginner mistake of treating a login form as a complete security strategy.

[TOC](#toc)

<a id="h_62"></a>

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

[TOC](#toc)

<a id="h_63"></a>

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

[TOC](#toc)

<a id="h_64"></a>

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
- Email is optional here. Section 7 needs a real address to send alerts, so add a prompt and validation there if you want the full experience.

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

[TOC](#toc)

<a id="h_65"></a>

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

[TOC](#toc)

<a id="h_66"></a>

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

[TOC](#toc)

<a id="h_67"></a>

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
- Rate-limit login and registration. Django itself does not include a rate limiter; Section 9 discusses options such as a reverse-proxy limit or `django-axes`.
- Use Django's `check --deploy` before launch. It flags many of these settings, not all.

[TOC](#toc)

<a id="h_68"></a>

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

[TOC](#toc)

<a id="h_69"></a>

## 4.9 Troubleshooting and extensions

**The login page returns 404** — the auth URLconf is missing, or `LOGIN_URL` does not match the route name. Check `config/urls.py` and the `name=` argument.

**`next` redirects to an external site** — Django's `LoginView` validates the URL. If you implement your own redirect, use `url_has_allowed_host_and_scheme()`.

**Blocked user can still log in** — check that the view actually saves `is_active=False` and that no custom auth backend ignores the flag. Run `User.objects.get(username=...).is_active` in the shell.

**The middleware raises `AttributeError`** — it is running before session or auth middleware, or it is used in a context without a request. Keep the documented order and guard for `None`.

**Logout link returns 405** — it is a GET link. Replace it with a POST form in Django 5.

**Extend it.** Add email verification before activation. Add groups and a custom permission for "can view prices". Add a staff audit log model recording who blocked whom and when. Add a password-reset flow (Django provides views and templates). Add `django-axes` or a proxy rate limit for login. Add a custom user model in a fresh branch, and write down the migration steps you would need to get there from the default.

[TOC](#toc)

<a id="h_70"></a>

# Section 5 — Talk Local: Internationalization, Regions and Locale

> **The brief.** Make the stock dashboard feel local without forking it. Present the interface in English and Italian, let a signed-in user choose a region and time zone, show prices in the right currency and with the right number separators, format timestamps in the right zone, and make the JSON API answer in the caller's language. Store one canonical price; localise only at the edge.

An application that only speaks English and only shows dollars is not wrong for an English-speaking US audience. It is simply smaller than it needs to be. Internationalization is the work of making the software *capable* of other languages and conventions; localization is the work of supplying a particular language and its conventions. This section builds both, with one important rule: **do not duplicate the business logic per language**. The price stays a price. The instant stays an instant. Only the representation changes.

![Figure 10 — One request passes through language selection, a translation catalogue, the user's regional preferences and a single formatting layer.](images/fig15_locale_pipeline.png)

*Figure 10 — One request passes through language selection, a translation catalogue, the user's regional preferences and a single formatting layer.*

<a id="h_71"></a>

## 5.1 The challenge: three locale tasks

The working solution is a small, standalone Django project. It reuses the stock-dashboard idea and adds a `LocalePreference` model. The three tasks are cumulative:

1. **Translate the interface.** Provide English and Italian, language-prefixed URLs (`/en/...`, `/it/...`), a language switcher, translated template text, form labels and flash messages. The Italian catalogue must be a real `.po`/`.mo` pair, not a dictionary lookup hidden in a view.
2. **Respect regions and time zones.** Let a signed-in user choose `US`, `EU` or `UK` and a time zone. Display the stored USD price in the regional currency, with locale-correct separators and symbol placement, and display the observation time in the user's zone.
3. **Make the API locale-aware.** Return the same underlying data as JSON, but honour `Accept-Language`, accept `?lang=` and `?region=` overrides, and format the price and timestamp for that locale.

The reference project is in `sourcecode/section_5/working_solution`; the runnable scaffold is in `sourcecode/section_5/skeleton`.

[TOC](#toc)

<a id="h_72"></a>

## 5.2 Internationalization, localization and locale

The vocabulary matters because Django uses these words in specific ways.

- **Internationalization (i18n)** is designing the code so text can be translated and formats can change. Django's `gettext` integration, language-aware URLs, `LANGUAGES`, `LOCALE_PATHS` and locale-aware formatting are i18n tools.
- **Localization (l10n)** is the concrete adaptation: the Italian translation, the euro symbol, the comma decimal separator, the `Europe/Rome` time zone.
- **Locale** is a combination of language and regional conventions. `it` is a language; Italy is a region; `it-IT` would be a language-region locale. In this project, language and region are deliberately separate choices: a user may read Italian while preferring UK prices and London time.
- **Time zone** is not a language. `Europe/Malta` and `Europe/Rome` share a clock offset but are different identifiers. Store IANA names such as `Europe/Malta`, never a raw `+01:00` offset; offsets change with daylight saving.

Django separates several concerns:

| Concern | Django setting or tool | In this project |
|---|---|---|
| Available languages | `LANGUAGES` | English, Italian |
| Current language | `LocaleMiddleware`, URL prefix, cookie | `/en/`, `/it/` |
| Translation catalogue | `LOCALE_PATHS`, `.po`, `.mo` | `locale/it/LC_MESSAGES/` |
| Time zone | `TIME_ZONE`, `timezone.activate()` | default UTC, user override |
| Number/date formats | locale format modules, `formats` | `it` comma decimals |
| Currency | application concern | region-to-currency mapping |

Django does not have a built-in currency conversion service. That is application business logic, and this tutorial keeps it explicit, deterministic and labelled as illustrative.

[TOC](#toc)

<a id="h_73"></a>

## 5.3 Configure languages, catalogues and middleware

Start with the settings:

```python
LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", _("English")),
    ("it", _("Italian")),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
USE_I18N = True
USE_TZ = True
TIME_ZONE = "UTC"
LANGUAGE_COOKIE_NAME = "djangofinsim_language"
```

Three details are easy to miss:

- **`LANGUAGES` must list every language you support.** A URL prefix for a language not in this list is not recognised by the language switcher and falls back.
- **`LOCALE_PATHS` points at the directory containing language folders**, not at a single `.po` file.
- **`USE_TZ = True`** makes stored datetimes timezone-aware. A price observed at a moment in time must not become a different moment because a reader is in another country.

Add `LocaleMiddleware` after sessions and before common middleware:

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    # ...
]
```

`LocaleMiddleware` chooses the active language from the URL prefix, then the language cookie, then `Accept-Language`, then `LANGUAGE_CODE`. On `/it/stocks/AAPL/`, the prefix wins. On the API, which is outside the prefix, the `Accept-Language` header is the natural signal.

<a id="h_74"></a>

### Prefix the human-facing pages

The stock pages use `i18n_patterns`:

```python
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    path("accounts/login/", auth_views.LoginView.as_view(...), name="login"),
    path("i18n/", include("django.conf.urls.i18n")),
    path("api/", include("api.urls")),
    path("", RedirectView.as_view(url="/en/", permanent=False)),
]

urlpatterns += i18n_patterns(
    path("", include("stocks.urls")),
    prefix_default_language=True,
)
```

This produces `/en/`, `/en/preferences/`, `/it/`, `/it/stocks/AAPL/`, and so on. The API and login stay outside the prefix because they are not localized pages: the API negotiates a language, and the login form can use the active cookie.

`prefix_default_language=True` means even English has `/en/`. That makes URLs unambiguous and prevents an Italian cookie from changing what `/` means. The bare `/` redirects to `/en/`.

[TOC](#toc)

<a id="h_75"></a>

## 5.4 Challenge 1: translate the interface

Templates use Django's i18n tag library:

```django
{% load i18n %}
<h1>{% translate "Latest prices" %}</h1>
<p>
  {% blocktranslate with region=region_label currency=currency tz=preference.time_zone %}
  Region: {{ region }} · Currency: {{ currency }} · Time zone: {{ tz }}
  {% endblocktranslate %}
</p>
```

The rules:

- **`{% translate %}`** marks a short string for extraction and translation.
- **`{% blocktranslate %}`** is for sentences with variables. The variable names become placeholders such as `%(region)s` in the catalogue. Translators can reorder them without touching code.
- **`{% get_current_language as LANGUAGE_CODE %}`** gives the active language code. Use it for `<html lang="...">`; the working template does.
- **`{% get_available_languages as LANGUAGES %}`** gives the list for the switcher.

Python strings use `gettext` or `gettext_lazy`:

```python
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy as _lazy

messages.success(request, _("Preferences saved."))

class Region(models.TextChoices):
    US = "US", _lazy("United States")
```

Use **lazy** translations for strings evaluated at import time, such as model choices, form labels and settings. Use **non-lazy** `gettext` in a request path, where the active language is already known.

<a id="h_76"></a>

### Extract and compile the catalogue

```bash
python manage.py makemessages -l it --no-wrap
# edit locale/it/LC_MESSAGES/django.po
python manage.py compilemessages
```

`makemessages` scans Python and templates for translatable strings. `compilemessages` turns the human-editable `.po` file into the binary `.mo` file Django reads at runtime. The working solution commits both files so a reader does not need gettext installed just to run the project; contributors who change strings do.

A `.po` entry looks like this:

```po
msgid "Latest prices"
msgstr "Prezzi più recenti"

msgid "Showing prices in %(currency)s for %(region)s."
msgstr "Prezzi in %(currency)s per %(region)s."
```

Do not translate variable names or placeholders. Do preserve punctuation that belongs to the sentence. Do not concatenate translated fragments to build a sentence; word order differs. Give the translator a complete sentence.

<a id="h_77"></a>

### The language switcher

The switcher is a POST form:

```django
<form method="post" action="{% url 'set_language' %}">
  {% csrf_token %}
  <input type="hidden" name="next" value="{{ request.get_full_path }}">
  <select name="language" onchange="this.form.submit()">
    {% for code, name in LANGUAGES %}
      <option value="{{ code }}"{% if code == LANGUAGE_CODE %} selected{% endif %}>{{ name }}</option>
    {% endfor %}
  </select>
</form>
```

`set_language` is provided by `django.conf.urls.i18n`. It activates the chosen language, stores it in `LANGUAGE_COOKIE_NAME`, and redirects to `next` if that URL is safe. It is a POST because changing the language is a state change; a GET link could be followed by a crawler or prefetcher. The hidden `next` keeps the reader on the same page when possible.

[TOC](#toc)

<a id="h_78"></a>

## 5.5 Regions, currencies and honest rates

The database stores one canonical price in USD. A signed-in user has a `LocalePreference`:

```python
class LocalePreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    region = models.CharField(max_length=2, choices=Region.choices, default=Region.EU)
    time_zone = models.CharField(max_length=48, choices=TIMEZONE_CHOICES,
                                 default="Europe/Malta")
```

The region maps to a currency:

```python
REGION_CURRENCY = {"US": "USD", "EU": "EUR", "UK": "GBP"}
RATES = {"USD": Decimal("1.00"), "EUR": Decimal("0.92"), "GBP": Decimal("0.79")}
```

The rates are **illustrative**, not live market data. The working solution says so in code, in the README and in the interface. In a production system you would store a rate with its source and timestamp, refresh it from a provider, and handle stale rates. You would not silently use yesterday's number indefinitely.

The formatting service does the important work:

```python
def display_price(price_usd, currency, language=None):
    amount = (Decimal(price_usd) * RATES[currency]).quantize(Decimal("0.01"))
    return format_money(amount, currency, language)

def format_money(amount, currency, language=None):
    with translation.override(language) if language else nullcontext():
        text = formats.number_format(amount, decimal_pos=2,
                                     use_l10n=True, force_grouping=True)
        active = translation.get_language() or "en"
    symbol = CURRENCY_SYMBOL[currency]
    return f"{text} {symbol}" if active.startswith("it") else f"{symbol}{text}"
```

`number_format()` is the key: it uses the active locale's decimal separator and grouping separator. English produces `€1,234.56`; Italian produces `1.234,56 €`. Symbol placement is a display convention, not part of the number, so it is handled after formatting. The same underlying `Decimal` is used throughout; floats never touch money.

The preference form writes the region and time zone and redirects to the chosen language prefix:

```python
if form.is_valid():
    form.save()
    language = form.cleaned_data["language"]
    translation.activate(language)
    response = redirect(f"/{language}/")
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language)
    return response
```

A user can read Italian and choose UK prices. Language and region are independent on purpose.

![Figure 11 — One stored USD price becomes three honest regional representations.](images/fig16_region_matrix.png)

*Figure 11 — One stored USD price becomes three honest regional representations.*

[TOC](#toc)

<a id="h_79"></a>

## 5.6 Time zones and locale-aware dates

Every timestamp is stored with a time zone (effectively UTC in PostgreSQL and SQLite with `USE_TZ=True`). The display layer converts it:

```python
from zoneinfo import ZoneInfo
from django.utils import timezone, formats, translation

def format_observed_at(value, zone_name, language=None):
    local = timezone.localtime(value, ZoneInfo(zone_name))
    with translation.override(language) if language else nullcontext():
        return formats.date_format(local, "SHORT_DATETIME_FORMAT")
```

Two separate concepts are happening:

- **The instant** is fixed. The same observation is 16:00 UTC, 17:00 in Malta and 11:00 in New York on that date.
- **The format** is local. `SHORT_DATETIME_FORMAT` resolves to the date and time pattern of the active language, so Italian and English readers see familiar ordering and separators.

For a signed-in user, a small middleware activates the preferred time zone for the request:

```python
class UserTimeZoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            timezone.activate(preference_for(request.user).time_zone)
        try:
            return self.get_response(request)
        finally:
            timezone.deactivate()
```

The `finally` matters: worker threads are reused across requests, and a leftover timezone would leak into the next user's page. The API formats each timestamp explicitly instead of relying on request state, so it is correct for anonymous callers too.

> **A word on dates.** Do not store localized strings. Store an instant and a timezone identifier, format at the edge, and pass ISO-8601 in APIs when a machine will consume it. Human-facing strings and machine-facing timestamps are different contracts.

[TOC](#toc)

<a id="h_80"></a>

## 5.7 Challenge 3: a locale-aware API

The API endpoint lives outside the language prefix:

```text
GET /api/prices/AAPL/?lang=it&region=EU
```

It uses the same formatting service as the HTML page:

```python
language = request.query_params.get("lang") or request.LANGUAGE_CODE or "en"
language = language.split("-")[0].lower()
region = request.query_params.get("region") or preference.region

with translation.override(language):
    return Response({
        "symbol": ticker.symbol,
        "price": display_price(snapshot.price_usd, currency_for(region), language),
        "currency": currency_for(region),
        "observed_at": format_observed_at(snapshot.observed_at, zone_name, language),
        "language": language,
        "region": region,
    })
```

The response for `lang=it&region=EU` contains values such as:

```json
{
  "symbol": "AAPL",
  "price": "92,00 €",
  "price_usd": "100.0000",
  "currency": "EUR",
  "observed_at": "07/12/2026 17:00",
  "language": "it",
  "region": "EU",
  "time_zone": "Europe/Malta"
}
```

Two contracts are visible: `price` is for humans, `price_usd` is a canonical machine value. In a larger API you would also return an ISO-8601 timestamp field such as `observed_at_iso`, and document that localised fields are for display only. The Swagger page at `/api/docs/` is generated by `drf-spectacular`; it documents the query parameters and response shape.

The API demonstrates the difference between the two language signals:

- `?lang=it` is explicit and wins.
- Without `?lang`, `Accept-Language: it` is used by `LocaleMiddleware`.
- Without either, the fallback is English.

`LocaleMiddleware` is doing the header negotiation; the endpoint only has to read `request.LANGUAGE_CODE`.

[TOC](#toc)

<a id="h_81"></a>

## 5.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_5/working_solution
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py test
```

The suite covers:

- English and Italian dashboard rendering;
- the language switcher setting the language cookie;
- the preference form saving region, time zone and language;
- dollar/euro/pound symbol placement and locale separators;
- grouping and decimal separators (`€1,234.56` versus `1.234,56 €`);
- time-zone conversion for the same instant;
- translation activation with `override()`;
- API `Accept-Language`, explicit `?lang`, explicit `?region`, invalid regions and unknown tickers;
- seed data and demo-user idempotency.

Manual checks:

1. Visit `/en/` and `/it/`; confirm the navigation, labels and flash messages translate.
2. Change the language selector; confirm the cookie and the URL prefix.
3. Open Preferences, choose EU / Europe/Malta / Italian; confirm the redirect to `/it/` and euro formatting.
4. Change to US / New York / English; confirm dollar formatting and a different observation time.
5. Call `/api/prices/AAPL/?lang=it&region=EU`; confirm `price` uses a comma and `€`.
6. Call the same endpoint with header `Accept-Language: it` and no `lang`; confirm Italian.
7. Open `/api/docs/` and inspect the query parameters.
8. Break a `.po` placeholder deliberately; confirm `compilemessages` reports it. Restore it.

> **If you get stuck.** Compare `config/settings.py`, `config/urls.py`, `stocks/models.py`, `stocks/middleware.py`, `stocks/services/formatting.py`, `stocks/views.py`, `api/views.py`, the templates and `locale/it/LC_MESSAGES/django.po` with the working solution. The skeleton has the routes, models and page shells but leaves the catalogue, preference flow and formatting functions as TODOs.

[TOC](#toc)

<a id="h_82"></a>

## 5.9 Troubleshooting and extensions

**Every string stays English** — the `.mo` file is missing, stale, or the language is not in `LANGUAGES`. Run `compilemessages`, confirm `LOCALE_PATHS`, and visit `/it/` explicitly.

**The language switcher returns 405** — it is a GET link. Use a POST form with `{% csrf_token %}` and a `next` field.

**The URL prefix is ignored** — `i18n_patterns` is missing, `LocaleMiddleware` is in the wrong position, or a custom URLconf bypasses the prefix.

**Prices look American in Italian** — the code is using `floatformat` or a Python f-string rather than `formats.number_format()`; `floatformat` does not apply territorial separators. Keep formatting in one service and test both locales.

**A timestamp is one hour off** — a fixed offset or the server timezone was used instead of the IANA zone. Store UTC, convert with `zoneinfo`/`timezone.localtime()`, and test a daylight-saving boundary.

**`gettext` at import time shows English** — a non-lazy translation was evaluated before the request language was active. Use `gettext_lazy` for module-level strings.

**The API ignores `Accept-Language`** — `LocaleMiddleware` is missing, the header is absent, or the endpoint overrides the language unconditionally. Keep an explicit precedence order and document it.

**Extend it.** Add a third language and its catalogue. Add a language cookie banner. Localise the admin (Django ships many translations). Add a currency provider with caching and stale-rate warnings. Add `observed_at_iso` to the API and a versioned contract. Add locale-aware sorting with `django.contrib.postgres` collations. Add right-to-left layout for a language such as Arabic and test the whole page, not just one label. Add screenshot tests for the `/en/` and `/it/` pages. Add a translation coverage check to CI.

[TOC](#toc)

<a id="h_83"></a>

# Section 6 — Seeing the Shape: Charts with Matplotlib

> **The brief.** On the stock page, draw a line chart of stored prices. Let the visitor choose the last day, week, month or year. The chart must be generated on the server, returned as an image, and work even when there is no data.

Numbers in a table are precise but hard to read. A chart is a compression algorithm for the eye: it turns hundreds of observations into a shape. The challenge is not "call a plotting library". It is choosing an honest range, handling missing data, keeping the endpoint fast enough, and making the image accessible.

![Figure 12 — The chart page: range controls, a server-generated line, and recent values.](images/fig08_chart.png)

*Figure 12 — The chart page: range controls, a server-generated line, and recent values.*

<a id="h_84"></a>

## 6.1 Why generate the chart on the server?

There are two common approaches.

**Client-side charts** (Chart.js, D3, Plotly) send the data as JSON and draw in the browser. They are interactive, can show tooltips on hover, and offload work to the visitor's machine. They also require JavaScript, expose the raw data to the page, and add a large dependency.

**Server-side charts** (Matplotlib, Plotly static export) render a PNG or SVG on the server. They work without JavaScript, are easy to email or include in a report, and keep the rendering logic in Python. They are static images: no hover tooltips unless you add an image map or overlay.

This section uses server-side Matplotlib because it fits the book's progression: the same price table that feeds the HTML page can feed an image endpoint, and the chart is immediately usable in an email (Section 7) or a PDF. In a dashboard with heavy interaction, a client-side library is often the better choice. The architecture question is more important than the library.

[TOC](#toc)

<a id="h_85"></a>

## 6.2 Matplotlib in a web process

Matplotlib is designed for scripts and notebooks, not web workers. Three rules keep it safe:

1. **Use the `Agg` backend.** It renders to a buffer without needing a display. Set it before importing `pyplot`:
   ```python
   import matplotlib
   matplotlib.use("Agg")
   ```
   The working solution imports `Figure` and `FigureCanvasAgg` directly and never imports `pyplot`, which avoids global state and is the cleanest choice in a server process.

2. **Set a writable config directory.** Matplotlib wants a font cache. In a container or a service with a read-only home directory, set `MPLCONFIGDIR` before importing Matplotlib:
   ```python
   os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "stock_tracker_matplotlib"))
   ```

3. **Never write per-request files to disk.** Render into a `BytesIO` and return the bytes. A file per request is a cleanup bug waiting to happen, and concurrent requests would collide on the same filename:
   ```python
   buffer = BytesIO()
   canvas.print_png(buffer)
   return buffer.getvalue()
   ```

Matplotlib objects are not thread-safe in every respect. Each request creates its own `Figure` and `Canvas`; do not reuse a global figure across requests. If chart generation becomes CPU-heavy, move it to a queue and cache the result (see 6.6).

Install it:

```bash
pip install "matplotlib>=3.8,<4"
```

On a minimal Linux server you may also need the `libfreetype` and font packages. The `python:3.12-slim` Docker image in Section 9 includes a note about this.

[TOC](#toc)

<a id="h_86"></a>

## 6.3 The chart service

The service lives at `stocks/services/charts.py`. It has one public job: turn a symbol, a set of snapshots and a period into a PNG buffer. The view does not know about colours; the service does not know about HTTP.

```python
PERIODS = {
    "1d": {"label": "Last day", "days": 1, "date_format": "%H:%M"},
    "1w": {"label": "Last week", "days": 7, "date_format": "%a %d %b"},
    "1m": {"label": "Last month", "days": 30, "date_format": "%d %b"},
    "1y": {"label": "Last year", "days": 365, "date_format": "%b %Y"},
}
```

`normalise_period()` is a tiny allow-list:

```python
def normalise_period(value):
    return value if value in PERIODS else DEFAULT_PERIOD
```

Never pass a user-supplied period directly into a date calculation or a template without validating it. An allow-list is simpler and safer than trying to parse arbitrary values.

`period_start()` returns the inclusive start of the range:

```python
def period_start(period, now=None):
    reference = now or timezone.now()
    return reference - timedelta(days=PERIODS[normalise_period(period)]["days"])
```

The view filters in the database, not in Python:

```python
snapshots = ticker.prices.filter(
    observed_at__gte=period_start(period)
).order_by("observed_at")
```

This matters. Loading every snapshot in the table and slicing in Python works in a tutorial with 30 rows and fails in production with 3 million. Let the database do the range filter; the index on `(ticker_id, observed_at)` is built for exactly this query.

The renderer sorts the rows by time (even though the database query is already ordered, the service is reusable), converts `Decimal` to `float`, and draws:

```python
times = [...]
prices = [float(snapshot.price) for snapshot in snapshots]

figure = Figure(figsize=(9, 4.2), dpi=110, facecolor="#ffffff")
canvas = FigureCanvasAgg(figure)
ax = figure.add_subplot(111)
ax.plot(times, prices, color="#2563eb", linewidth=2)
ax.fill_between(times, prices, min(prices), color="#2563eb", alpha=0.08)
```

The `min(prices)` baseline is a subtle choice. Filling down to zero would exaggerate changes for a stock that trades around $200; filling down to the minimum shows the shape of the range. Label the y-axis so the reader knows the scale. A chart that starts at a non-zero baseline can mislead, but a $200 stock chart starting at zero is a flat line. Financial charts conventionally use a zoomed y-axis; the title and labels must make that clear. There is no neutral choice; there is only an honest one.

Date formatting changes by period:

```python
ax.xaxis.set_major_locator(AutoDateLocator(minticks=3, maxticks=7))
ax.xaxis.set_major_formatter(DateFormatter(PERIODS[period]["date_format"]))
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.2f}"))
```

`AutoDateLocator` chooses sensible tick positions; `DateFormatter` controls the label format. The y-axis uses a dollar format with thousands separators. These small details make a chart look professional and prevent misreading `232.1` as `2321`.

The empty state is a rendered PNG, not a 404:

```python
if not rows:
    return _empty_chart(symbol, period)
```

The template could check `has_data` and show a text message instead, and it does. The PNG fallback matters because the `<img>` tag may be opened directly or embedded elsewhere. A broken image icon is a worse user experience than a clear "No price data yet" placeholder.

[TOC](#toc)

<a id="h_87"></a>

## 6.4 The endpoint and the period controls

The page is `/stocks/<symbol>/?period=1m`. The image is `/stocks/<symbol>/chart.png?period=1m`. Keeping them separate means the browser can cache the image independently (or not, as we choose) and the page can re-render its text without regenerating the chart.

```python
@login_required
def chart_png(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    period = normalise_period(request.GET.get("period"))
    snapshots = ticker.prices.filter(
        observed_at__gte=period_start(period)
    ).order_by("observed_at")

    buffer = render_price_chart(ticker.symbol, snapshots, period=period)
    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    response["Cache-Control"] = "no-store, max-age=0"
    return response
```

`content_type="image/png"` is required. Without it, the browser may try to download the bytes or display them as text. `Cache-Control: no-store` is deliberately conservative while learning: fresh data should appear immediately. In production, a short cache (`max-age=60`) with a cache-busting period key is often better. Decide based on how often prices change and how expensive rendering is.

The page passes a list of choices to the template:

```python
context = {
    "period": period,
    "period_label": PERIODS[period]["label"],
    "period_choices": period_choices(period),
    "snapshots": snapshots,
    "has_data": bool(snapshots),
    "latest": snapshots[0] if snapshots else None,
}
```

The template renders links:

```django
{% for choice in period_choices %}
  <a class="period-button{% if choice.selected %} is-active{% endif %}"
     href="?period={{ choice.key }}"
     {% if choice.selected %}aria-current="page"{% endif %}>
    {{ choice.label }}
  </a>
{% endfor %}

{% if has_data %}
  <img class="price-chart"
       src="{% url 'chart_png' ticker.symbol %}?period={{ period }}"
       alt="Line chart of {{ ticker.symbol }} prices for {{ period_label|lower }}"
       width="990" height="462">
{% endif %}
```

The `alt` text is not optional. A chart is an image; a screen-reader user needs a description. The `width` and `height` attributes reserve layout space and prevent the page from jumping when the image loads. The `aria-current="page"` attribute tells assistive technology which range is active. This is the kind of small detail that separates a demo from a usable product.

The links use a relative query string (`?period=1w`), so they preserve the current path automatically. If you add more query parameters later, build the URL with `request.GET.urlencode()` or a small helper rather than concatenating strings.

[TOC](#toc)

<a id="h_88"></a>

## 6.5 The data table below the chart

The reference page keeps the table. A chart is a summary; the table is the evidence. Each row shows the observation time, price and source. The source column matters: if a row says `demo`, the visitor knows the point was generated locally.

The table also gives the page a no-JavaScript, copyable, screen-readable representation of the same data. This is good practice for accessibility and for testing: a test can assert the row text without decoding a PNG.

[TOC](#toc)

<a id="h_89"></a>

## 6.6 Performance, caching and honesty

A chart request does real work: query, sort, layout, rasterise. At low traffic it is invisible. At high traffic it can become the most expensive endpoint on the site. Options, in increasing order of complexity:

1. **Cache the PNG for a short period.** Use a cache key of `symbol + period + latest_observation_id`. A new snapshot invalidates the key naturally.
2. **Cache the underlying queryset** or a downsampled series. Do not cache user-specific data without a user key.
3. **Precompute daily summaries** in a table or materialised view. A one-year chart rarely needs every minute.
4. **Move generation off the request path** for large ranges and email reports: generate once, store the PNG, serve it.
5. **Use SVG** if you need crisp scaling and smaller files for line charts. Matplotlib can write SVG to a buffer; the trade-off is larger DOM and potential font issues.

Django's cache framework makes option 1 straightforward:

```python
from django.core.cache import cache

key = f"chart:{ticker.symbol}:{period}:{latest_id}"
png = cache.get(key)
if png is None:
    png = render_price_chart(...).getvalue()
    cache.set(key, png, timeout=120)
```

Measure before optimising. A chart of 30 points is fast; a chart of 500,000 points is a different problem. Downsample with a documented method (for example, keep the first and last point of each bucket plus the min and max) so the shape is not lost.

Two sources of dishonesty to avoid:

- **Missing data.** A line drawn between two points a month apart implies observations in between that may not exist. If there are gaps, show markers or break the line. Matplotlib will happily connect across a gap; you must decide whether that is truthful.
- **Axis truncation.** A zoomed y-axis makes small moves look dramatic. Label the axis and consider a note such as "y-axis starts at the range minimum". For a tutorial, this is a design decision; for a financial product, it is a disclosure issue.

[TOC](#toc)

<a id="h_90"></a>

## 6.7 Tests and checkpoint

Run:

```bash
cd sourcecode/section_6/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover:

- login required on the stock pages;
- the list page and latest price;
- the detail page containing all four period controls, the chart image URL and the data table;
- invalid period fallback to one month;
- the no-data state;
- the chart endpoint returning a real PNG (`\x89PNG` header) for data, no data and all four periods;
- a 404 for an unknown ticker;
- the API and Swagger page still working.

Manual checks:

1. Open `/stocks/AAPL/` and confirm the line matches the table.
2. Switch to "Last week" and "Last year"; confirm the URL, the active button and the image all change.
3. Edit the URL to `?period=banana`; confirm it falls back to last month instead of raising an error.
4. Open `/stocks/AAPL/chart.png?period=1m` directly; confirm the browser displays the image.
5. Create a ticker with no snapshots and open its page; confirm the empty state and placeholder image.
6. Resize the browser to a narrow width; confirm the image scales and the table remains readable.

> **If you get stuck.** Compare `stocks/services/charts.py`, `stocks/views.py`, the two stock templates and the chart tests with the working solution. The skeleton wires the image URL but leaves the service and period filtering as TODOs.

[TOC](#toc)

<a id="h_91"></a>

## 6.8 Troubleshooting and extensions

**`ImportError: Cannot load backend 'TkAgg'`** — Matplotlib is trying to use a GUI backend. Set `Agg` before importing pyplot, or import `Figure`/`FigureCanvasAgg` directly as the working solution does.

**The chart is empty for "Last day"** — the seed data is daily at 16:00 UTC, and "last day" may not contain a point depending on the current time. Seed more frequent demo data or use a wider range.

**The image is a broken icon** — check the endpoint's content type, the URL in the template, and whether an exception was rendered as HTML with status 500. Open the image URL directly.

**The chart colours are wrong in dark mode** — the PNG has a white background by design. If the site supports dark mode, generate a dark variant or place the image on a white card.

**Memory grows over time** — close figures explicitly (`plt.close(figure)`) if you use pyplot, and avoid retaining buffers. The working solution creates a new `Figure` per request and lets it be collected; large-scale use should still be load-tested.

**Extend it.** Add a volume chart below the price chart. Add a moving average line. Add a date-range picker and validate it. Add a "download CSV" link for the visible range. Cache the PNG with a latest-snapshot key. Add a chart to the email in Section 7 as an inline image. Replace Matplotlib with an interactive client chart and compare the trade-offs in a short design note.

[TOC](#toc)

<a id="h_92"></a>

# Section 7 — The Signal: Sending Email

> **The brief.** Watch prices while nobody is looking. Create a command that emails a user when a stock goes above or below a chosen value. Then add a button to the website that emails the signed-in user a list of the latest stock prices.

Email is the oldest reliable notification channel on the internet. It is asynchronous, works on every device, leaves a record, and does not require the user to keep a browser tab open. It is also easy to get wrong: duplicate storms, missing SPF records, blocking SMTP calls inside a web request, and alerts that fire on every scheduled run are all common failures. This section builds the smallest useful alert system and names the production concerns it does not solve.

![Figure 13 — A price alert moves from a rule to a quote check to an email.](images/fig09_email.png)

*Figure 13 — A price alert moves from a rule to a quote check to an email.*

<a id="h_93"></a>

## 7.1 Transactional email vs marketing email

Django is a good fit for **transactional email**: a message triggered by one user's action or one user's rule. Password resets, receipts, alert notifications and price summaries are transactional. Bulk newsletters are a different problem: list management, unsubscribe links, rendering across email clients, deliverability analytics and anti-spam compliance.

This section sends plain-text transactional messages. Plain text is not a compromise; it is often the most reliable format, and it is easy to test. If you add HTML, always include a text alternative and do not rely on images for essential information.

The two challenges have different triggers:

| Challenge | Trigger | Recipient | Content |
|---|---|---|---|
| 1 — price alert | Scheduled command sees a threshold met | The alert owner | One ticker, price, threshold, direction |
| 2 — email prices | User presses a button | The signed-in user | Latest stored price for every ticker |

The first is asynchronous and must be idempotent. The second is synchronous: the user is waiting, so it must be fast and must fail visibly.

[TOC](#toc)

<a id="h_94"></a>

## 7.2 Email backends: console, file, memory, SMTP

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

[TOC](#toc)

<a id="h_95"></a>

## 7.3 The alert model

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

<a id="h_96"></a>

### "Crossed" is doing some work here

The method is called `is_crossed_by`, but it actually answers "is the current price on the alert side of the threshold?" A true crossing alert would need the previous price (or previous evaluation) and would trigger only on the transition from below to above, or above to below. That is a more precise rule and a good extension:

- store `last_observed_price` and `last_side` on the alert;
- evaluate on each run;
- trigger only when `last_side` differs from the current side;
- decide what to do on the first run (probably notify only if already crossed, or wait for a transition).

The tutorial uses the simpler "current price meets the condition" rule so the behaviour is easy to test. Be explicit in the UI and documentation about which rule you implemented. An alert that fires every day while a price stays high is still useful as a reminder, but it is not the same as a one-shot crossing.

[TOC](#toc)

<a id="h_97"></a>

## 7.4 The alert form and ownership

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

[TOC](#toc)

<a id="h_98"></a>

## 7.5 Challenge 1: the `check_alerts` command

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

<a id="h_99"></a>

### Scheduling it

On Linux/macOS, cron:

```cron
*/15 * * * * cd /srv/djangofinsim && /srv/djangofinsim/.venv/bin/python manage.py check_alerts >> /var/log/djangofinsim-alerts.log 2>&1
```

On Windows, Task Scheduler can run the same command with the virtual environment's `python.exe`. Section 9 discusses systemd timers and container schedulers. Whatever the scheduler, make the command **idempotent within the cooldown** and make it safe to run manually at the same time as the scheduled run. A database row lock or a "last run" marker can prevent concurrent evaluation if that matters; for this tutorial, the cooldown and the low stakes are enough.

[TOC](#toc)

<a id="h_100"></a>

## 7.6 Challenge 2: email the latest prices from the website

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

[TOC](#toc)

<a id="h_101"></a>

## 7.7 Deliverability, privacy and trust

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

[TOC](#toc)

<a id="h_102"></a>

## 7.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_7/working_solution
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

[TOC](#toc)

<a id="h_103"></a>

## 7.9 Troubleshooting and extensions

**No email appears** — check `EMAIL_BACKEND`. The console backend prints to the terminal running the server or command; the locmem backend stores messages in memory for tests only. Run the command directly and read stdout.

**`SMTPAuthenticationError`** — the username/password is wrong, or the provider requires an app password and TLS. Test the credentials with a mail client before blaming Django.

**The same alert emails every run** — the cooldown is not being saved. Check that `last_triggered_at` is set only after a successful send and that `ALERT_COOLDOWN_HOURS` is greater than the scheduler interval.

**The button returns 405** — it is a GET link, or the URLconf points at the wrong view. Use a POST form.

**Emails go to spam** — configure SPF, DKIM and DMARC, use a reputable provider, and avoid link-heavy messages. This is not a code bug you can fix with a header.

**Extend it.** Add alert pausing and resuming. Add a verification email on registration. Add a "test email" button in development. Add a true crossing rule with a stored previous side. Add per-user daily digest instead of one email per alert. Add an unsubscribe token. Add a delivery log model recording alert id, recipient, status and timestamp, and expose it in the admin.

[TOC](#toc)

<a id="h_104"></a>

# Section 8 — The Atlas: Putting Headquarters on a Map

> **The brief.** When a visitor opens a stock, show the company's head office on a Google Map with a pin at its coordinates. Store the address and coordinates with the ticker. Make the page work even when no map API key is configured.

A price is a number. A location is a story. The head office tells you where the company is anchored, which regulator and timezone apply, and what the commute looks like. This section adds geospatial data to the model, renders a map, and treats the map key as the secret it is.

![Figure 14 — The stock page with a head-office pin and address card.](images/fig10_map.png)

*Figure 14 — The stock page with a head-office pin and address card.*

<a id="h_105"></a>

## 8.1 What maps need

To put a pin on a map you need three things:

1. **Coordinates** — latitude and longitude. A pin is a point, not an address.
2. **A map provider** — Google Maps, OpenStreetMap, Mapbox, Apple MapKit and others.
3. **A client-side key or a server-side proxy** — Google Maps JavaScript API requires a key; OpenStreetMap tiles generally do not.

Addresses and coordinates are different kinds of data. An address is human-readable and may change; a coordinate is a precise point (within the accuracy of the geocoder). Store both. The address is what you show; the coordinates are what you plot. Do not geocode on every page view: it costs money, adds latency, and produces a different point if the provider's data changes. Geocode once, review it, store it.

Google Maps has two relevant products:

- **Maps JavaScript API** — an interactive map rendered by JavaScript in the browser. It supports markers, info windows, gestures and custom styling. This is what the tutorial uses when a key is present.
- **Maps Embed API / Static Maps API** — an iframe URL or a static image. Simpler, but less interactive and still typically keyed/billed.

The fallback in the working solution is an OpenStreetMap embed. It is not a Google Map, and the page says so. That honesty is important: a map that silently changes provider can mislead a user about coverage, data and terms.

[TOC](#toc)

<a id="h_106"></a>

## 8.2 Add headquarters fields to the model

The migration `0002_ticker_hq_location.py` adds four fields:

```python
class Ticker(models.Model):
    symbol = models.CharField(max_length=12, unique=True)
    name = models.CharField(max_length=120)

    hq_name = models.CharField(max_length=160, blank=True)
    hq_address = models.CharField(max_length=255, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
```

Why `Decimal` rather than `FloatField`? Latitude and longitude are not money, but decimal storage gives you exact round-tripping and predictable display. A six-decimal longitude is precise to roughly 10 centimetres at the equator; that is plenty for a headquarters. `max_digits=9, decimal_places=6` allows values from -999.999999 to 999.999999, which comfortably covers -180 to 180 and -90 to 90. Validation at the application boundary is still needed:

```python
def clean(self):
    if self.latitude is not None and not -90 <= self.latitude <= 90:
        raise ValidationError({"latitude": "Latitude must be between -90 and 90."})
    if self.longitude is not None and not -180 <= self.longitude <= 180:
        raise ValidationError({"longitude": "Longitude must be between -180 and 180."})
```

Model `clean()` is not called automatically by `save()`. Call `full_clean()` in forms, admin or a data import, or implement database check constraints. Add the constraint in a migration if the data must be valid at the database level.

A helper property keeps templates readable:

```python
@property
def has_hq_location(self):
    return self.latitude is not None and self.longitude is not None
```

The seed command fills five real head offices:

| Ticker | Headquarters | Coordinates |
|---|---|---|
| AAPL | Apple Park, Cupertino | 37.334900, -122.009000 |
| MSFT | Microsoft Redmond Campus | 47.639600, -122.128400 |
| GOOGL | Googleplex, Mountain View | 37.422000, -122.084100 |
| AMZN | Amazon HQ, Seattle | 47.622500, -122.336200 |
| TSLA | Tesla Giga Texas, Austin | 30.223400, -97.617300 |

Run:

```bash
python manage.py seed_demo_data
```

The command uses `update_or_create`, so running it twice does not duplicate tickers and keeps the coordinates current.

[TOC](#toc)

<a id="h_107"></a>

## 8.3 Configure the Google Maps key

Create an API key in the Google Cloud Console:

1. Create or select a project.
2. Enable **Maps JavaScript API**.
3. Create an API key under **Credentials**.
4. **Restrict the key** to your site's HTTP referrers: `http://127.0.0.1:8000/*` for development and `https://your-domain.example/*` for production.
5. Restrict the key to the Maps JavaScript API only.
6. Set a budget and quota alert. A leaked unrestricted key can generate a large bill.

Put the key in `.env`, never in Git:

```env
GOOGLE_MAPS_API_KEY=your-restricted-key
```

`settings.py` reads it:

```python
GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")
```

The template branches on the key and on the presence of coordinates. If either is missing, it does not emit the Google script tag at all.

> **A browser key is public by design.** It will be visible in the page source. Restrictions, quotas and billing alerts are the controls. Do not try to "hide" it in JavaScript; that is not possible. Do not use a server key for the JavaScript API.

[TOC](#toc)

<a id="h_108"></a>

## 8.4 The map template

The page provides a container with the coordinates in data attributes:

```django
<div id="hq-map" class="map"
     data-latitude="{{ ticker.latitude|default:'' }}"
     data-longitude="{{ ticker.longitude|default:'' }}"
     data-label="{{ ticker.hq_name|default:ticker.symbol|escapejs }}"></div>
```

When a key and coordinates exist, the page initialises the map:

```html
<script>
  function initHqMap() {
    const node = document.getElementById("hq-map");
    const position = {
      lat: parseFloat(node.dataset.latitude),
      lng: parseFloat(node.dataset.longitude)
    };
    const map = new google.maps.Map(node, {
      center: position,
      zoom: 14,
      mapTypeControl: false,
      streetViewControl: false
    });
    new google.maps.Marker({
      position: position,
      map: map,
      title: node.dataset.label
    });
  }
</script>
<script async defer
  src="https://maps.googleapis.com/maps/api/js?key={{ google_maps_api_key|urlencode }}&callback=initHqMap&loading=async"></script>
```

What each part does:

- **`google.maps.Map`** attaches a map to the `div`. `center` and `zoom` are required.
- **`google.maps.Marker`** places the pin. `title` becomes the hover tooltip.
- **`callback=initHqMap`** tells the Maps loader to call your function when the API is ready. Without it, `google` may be undefined.
- **`loading=async`** lets the browser load the script without blocking the rest of the page.
- **`|urlencode`** escapes the key. **`|escapejs`** makes the label safe inside a JavaScript string. These filters matter; a quote in an address should not break the page.
- **`async defer`** are HTML attributes. `async` downloads in parallel; `defer` runs after parsing. The callback is the reliable synchronisation point.

The API key is rendered into the page. If the template is cached and shared between users, that is fine — it is the same public key. Do not put a server-side secret in a cached page.

[TOC](#toc)

<a id="h_109"></a>

## 8.5 The no-key and no-coordinate fallbacks

The template has three branches:

1. **Key + coordinates** → Google Maps JavaScript API.
2. **Coordinates, no key** → an OpenStreetMap embed with a marker, plus a visible note: "Google Maps key not configured."
3. **No coordinates** → a placeholder explaining that the location has not been recorded.

The fallback uses an iframe:

```django
<iframe
  class="map"
  title="OpenStreetMap location of {{ ticker.hq_name|escape }}"
  src="https://www.openstreetmap.org/export/embed.html?bbox={{ map_bbox|urlencode }}&amp;layer=mapnik&amp;marker={{ ticker.latitude }},{{ ticker.longitude }}"
  loading="lazy"></iframe>
```

`map_bbox` is built in the view as a small box around the point:

```python
context["map_bbox"] = (
    f"{lng - 0.01:.4f},{lat - 0.01:.4f},{lng + 0.01:.4f},{lat + 0.01:.4f}"
)
```

OpenStreetMap's embed uses `west,south,east,north`, not the more familiar `south,west,north,east`. The order is easy to get wrong; the map appears in the wrong place or zooms to the ocean. Read the provider's documentation, and test with a known point.

The iframe `title` is required for accessibility. `loading="lazy"` defers loading until the map is near the viewport, which improves page speed. The fallback still makes a request to `openstreetmap.org` when it is displayed; mention that in a privacy notice if your site has one.

Why not silently use Google without a key? Because the JavaScript API will fail, often with a console error or a grey box. A clear fallback is a better user experience and a better teaching example.

[TOC](#toc)

<a id="h_110"></a>

## 8.6 Server-side vs client-side geocoding

The tutorial stores coordinates, so no geocoding happens at request time. If you need to turn an address into coordinates:

- **Geocode once, at data-entry time.** Review the result, store it, and record the provider and accuracy.
- **Do not geocode in a page view.** It is a network call, often billed, and can fail.
- **Do not geocode in a template.** Templates are for presentation.
- **Cache and rate-limit** any geocoding API you use.
- **Respect terms of service.** Google's geocoding results have caching and display restrictions; read them before storing coordinates long-term.

A management command is the right place:

```python
class Command(BaseCommand):
    def handle(self, *args, **options):
        for ticker in Ticker.objects.filter(latitude__isnull=True):
            result = geocode(ticker.hq_address)
            ticker.latitude = result.lat
            ticker.longitude = result.lng
            ticker.save(update_fields=["latitude", "longitude"])
```

Add a `--dry-run`, logging, retries and a review step. A wrong coordinate is worse than no coordinate because it looks authoritative.

[TOC](#toc)

<a id="h_111"></a>

## 8.7 Privacy, cost and reliability

Maps are third-party content. When a visitor loads the page, their browser contacts Google or OpenStreetMap, sending the page URL, IP address and browser details. That may be personal data under privacy laws. Disclose it in your privacy policy, and consider a click-to-load map so the request happens only after consent.

Cost control for Google Maps:

- restrict the key by HTTP referrer and API;
- set quotas and budget alerts;
- don't load the API on pages that do not show a map;
- consider a static map image for simple pins;
- cache the map page, not the key;
- monitor usage.

Reliability:

- the map script can be blocked by an ad blocker or a corporate proxy;
- the page must remain usable without it — the address and coordinates are already visible;
- a JavaScript error in the map initialiser must not break the rest of the page;
- test the no-key branch in CI (the working tests do).

The tests assert that rendering the page makes **no server-side network calls**. The template emits URLs; the browser fetches them. This is an important distinction: your Django tests should not depend on Google being reachable, and your server should not proxy map tiles unless you have a reason.

[TOC](#toc)

<a id="h_112"></a>

## 8.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_8/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover:

- headquarters fields and the `has_hq_location` property;
- the map container and address in the page;
- the OpenStreetMap fallback when no key is set;
- the Google script tag when a key is present;
- the placeholder when coordinates are missing;
- no server-side network request when rendering;
- case-insensitive symbol lookup;
- the seed command creating realistic locations and remaining idempotent;
- the API exposing the headquarters fields.

Manual checks:

1. Run the server with no key and open `/stocks/AAPL/`; confirm the address, coordinates and OSM fallback.
2. Add a restricted key to `.env`, restart, and confirm the Google map and pin.
3. Open the browser console; confirm there are no map errors.
4. Open a ticker with no coordinates; confirm the placeholder.
5. Check the page source for `maps.googleapis.com` only when the key is configured.
6. Test on a narrow screen; confirm the map has a usable height and does not overflow.

> **If you get stuck.** Compare the model and migration, the seed command, `TickerDetailView`, `ticker_detail.html` and the map tests with the working solution. The skeleton leaves the HQ fields and the map container in place but marks the view context and script branches as TODOs.

[TOC](#toc)

<a id="h_113"></a>

## 8.9 Troubleshooting and extensions

**The map is grey** — the key is invalid, restricted to the wrong referrer, or the Maps JavaScript API is not enabled. Open the browser console and the Network tab. Check the Google Cloud project.

**`RefererNotAllowedMapError`** — add `http://127.0.0.1:8000/*` and your production origin to the key restrictions. Do not remove restrictions to "fix" it.

**The pin is in the ocean** — latitude and longitude are swapped, or the bbox order for OSM is wrong. Latitude is -90 to 90; longitude is -180 to 180. Check a known point.

**The map code runs before `google` exists** — the callback is missing or the script is not actually loaded because the key was empty. Use the callback, and do not initialise on `DOMContentLoaded` alone.

**The iframe is blocked** — a Content Security Policy or an iframe-embedding header is preventing it. Add the provider to `frame-src` if you have a CSP, and check the provider's embedding terms.

**Extend it.** Add a "Open in Google Maps" link. Add a second pin for a data centre. Cluster multiple offices. Replace the marker with a custom SVG. Add a "use my location" button (with permission). Add a click-to-load consent wrapper. Add a management command that geocodes missing addresses with a dry-run and stores the provider. Add a static fallback image from a tile server you control.

[TOC](#toc)

<a id="h_114"></a>

# Section 9 — Open to the World: Deploying on a Public Webserver

> **The brief.** Take the observatory out of `runserver` and put it on the public internet. Run Django behind Gunicorn, put Nginx in front for TLS, serve static files, use PostgreSQL, keep secrets out of code, add health checks and backups, and obtain a signed certificate on Linux, macOS and Windows.

Up to now the site has been a well-kept secret on `127.0.0.1`. A public deployment is not one command; it is a set of promises: the process restarts, the database survives a reboot, the certificate renews, static files load, secrets are not in Git, and an error page does not reveal the source code. This section walks through the production shape and gives you the artefacts to reproduce it. The certificate challenge is developed in depth in Section 10.

![Figure 15 — The public route: browser → TLS → Nginx → Gunicorn → Django → PostgreSQL.](images/fig11_deploy.png)

*Figure 15 — The public route: browser → TLS → Nginx → Gunicorn → Django → PostgreSQL.*

<a id="h_115"></a>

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

[TOC](#toc)

<a id="h_116"></a>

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

[TOC](#toc)

<a id="h_117"></a>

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

[TOC](#toc)

<a id="h_118"></a>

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

[TOC](#toc)

<a id="h_119"></a>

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

[TOC](#toc)

<a id="h_120"></a>

## 9.6 Windows and macOS

The stack is the same; the process supervisor changes.

**Windows.** Gunicorn does not run on Windows. Use **Waitress**:

```bat
.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
```

Keep it running with NSSM or Task Scheduler. Terminate TLS with IIS + ARR (reverse proxy) or Nginx for Windows. Bind only 80/443 publicly; keep 8000 on localhost. PostgreSQL runs as a Windows service.

**macOS.** Gunicorn works. Use `launchd` for persistence (the deploy README includes a plist example) and Nginx from Homebrew for TLS. macOS is fine for a demo or internal deployment; a public production site is usually cheaper and easier to operate on Linux or a managed platform.

**All three.** The application's environment variables, database schema, Gunicorn/WSGI entry point and certificate files are the same concepts. Only the service manager and TLS terminator differ.

[TOC](#toc)

<a id="h_121"></a>

## 9.7 Challenge 1: obtain a signed certificate

A **signed certificate** is a file that binds a public key to a domain name and is signed by a certificate authority (CA) the browser trusts. It is not enough to encrypt traffic; the signature is what makes the padlock meaningful. A self-signed certificate encrypts, but every browser shows a warning because no public CA vouches for it.

There are two useful paths:

| Path | Use it for | Trust |
|---|---|---|
| Let's Encrypt / ACME | A real public domain | Publicly trusted, free, 90-day certificates, renew automatically |
| mkcert | Local development | Trusted only on machines where you installed the local CA |
| Win-acme (Windows) | A real public domain on Windows/IIS | Publicly trusted (uses Let's Encrypt) |

<a id="h_122"></a>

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

<a id="h_123"></a>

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

<a id="h_124"></a>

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

<a id="h_125"></a>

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

<a id="h_126"></a>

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

[TOC](#toc)

<a id="h_127"></a>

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

[TOC](#toc)

<a id="h_128"></a>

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

[TOC](#toc)

<a id="h_129"></a>

## 9.10 Troubleshooting and extensions

**502 Bad Gateway from Nginx** — Gunicorn is down, bound to the wrong address, or timed out. Check `systemctl status djangofinsim`, `journalctl -u djangofinsim`, and `curl http://127.0.0.1:8000/healthz/`.

**Static files are unstyled in production** — you did not run `collectstatic`, or `STATIC_ROOT`/WhiteNoise is misconfigured. Check `python manage.py findstatic css/styles.css --verbosity 2`.

**CSRF verification failed after deployment** — `CSRF_TRUSTED_ORIGINS` is missing the HTTPS origin, or the proxy is not forwarding `Host`/`X-Forwarded-Proto` correctly.

**Redirect loop** — `SECURE_SSL_REDIRECT` is on and Django does not know the request is HTTPS. Set `SECURE_PROXY_SSL_HEADER` and the proxy header; do not turn off HTTPS.

**Certificate renews but the browser shows the old one** — Nginx was not reloaded after renewal, or the `ssl_certificate` path points at a different file. Check the deploy hook and `openssl s_client`.

**Database connection exhaustion** — `CONN_MAX_AGE` keeps connections alive; with many Gunicorn workers this can exceed PostgreSQL's limit. Use a pooler (PgBouncer) or tune the limits.

**Extend it.** Add a CI pipeline that runs tests and `check --deploy` on every push. Add a staging environment with a staging certificate. Add Sentry or another error tracker. Add structured JSON logs. Add PgBouncer. Add a CDN for static files. Add a status page. Add a blue/green or rolling deployment. Add an infrastructure-as-code definition (Terraform, Ansible) so the server is reproducible.

[TOC](#toc)

<a id="h_130"></a>

# Section 10 — The Padlock: A Signed-Certificate Laboratory

> **The brief.** Obtain a real, signed TLS certificate. Use Let's Encrypt for a public domain and mkcert for local development. Do it on Linux, macOS and Windows, verify the chain, install it, and make renewal boring. The companion for this section is a well-commented shell script and a Windows batch script — no Django skeleton.

A certificate is the part of HTTPS that users actually notice: the padlock. Encryption without identity is not enough; an attacker can encrypt traffic to a fake site. The signature on a certificate is a third party saying, "this public key belongs to this domain". This section makes that sentence concrete.

![Figure 16 — A certificate chain from root to leaf, and the client that proves the domain.](images/fig12_tls_chain.png)

*Figure 16 — A certificate chain from root to leaf, and the client that proves the domain.*

<a id="h_131"></a>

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

[TOC](#toc)

<a id="h_132"></a>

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

[TOC](#toc)

<a id="h_133"></a>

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

[TOC](#toc)

<a id="h_134"></a>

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

[TOC](#toc)

<a id="h_135"></a>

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

[TOC](#toc)

<a id="h_136"></a>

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

[TOC](#toc)

<a id="h_137"></a>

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

[TOC](#toc)

<a id="h_138"></a>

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

[TOC](#toc)

<a id="h_139"></a>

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

[TOC](#toc)

---

# Index

### A

- **ACME protocol** — [10.2](#h_132), [10.3](#h_133), [10.4](#h_134), [10.5](#h_135)
- **Age calculation** — [1.8](#h_25), [2.5](#h_36), [2.1](#h_32)
- **API (Application Programming Interface)** — [2.1](#h_32), [2.2](#h_33), [3.9](#h_56)
- **API keys** — [2.7](#h_38), [8.3](#h_107), [9.2](#h_116)
- **Authentication** — [4.2](#h_62), [4.3](#h_63)
- **Authorisation** — [4.1](#h_61), [4.5](#h_65), [7.4](#h_97)
- **Accept-Language** — [5.7](#h_80)

### B

- **Backups** — [9.8](#h_127)
- **Blocking users** — [4.5](#h_65), [4.6](#h_66)

### C

- **Certbot** — [9.7](#h_121), [10.2](#h_132), [10.3](#h_133), [10.4](#h_134)
- **Certificates, signed** — [9.7](#h_121), [10.1](#h_131), [10.2](#h_132)
- **Charts** — [6.1](#h_84), [6.3](#h_86)
- **CI/CD** — [9.9](#h_128)
- **Code blocks** — [1.5](#h_22)
- **CORS** — [2.6](#h_37)
- **CSRF protection** — [1.5](#h_22), [2.6](#h_37), [4.7](#h_67)
- **Currency conversion** — [5.5](#h_78)

### D

- **Database indexes** — [3.3](#h_49), [3.10](#h_57)
- **Decimal vs float** — [3.10](#h_57)
- **Demo fallback** — [2.7](#h_38), [3.7](#h_54), [7.5](#h_98)
- **Django admin** — [4.6](#h_66)
- **Django project structure** — [0.8](#h_13), [1.2](#h_18)
- **Docker** — [3.2](#h_45), [9.5](#h_119)
- **Daylight saving time** — [5.6](#h_79)

### E

- **Email alerts** — [7.3](#h_95), [7.5](#h_98)
- **Email deliverability** — [7.7](#h_101)
- **Environment variables** — [9.2](#h_116)
- **Exact age** — [1.8](#h_25), [2.5](#h_36)

### F

- **Foreign keys** — [3.4](#h_51)
- **Forms and validation** — [1.6](#h_23), [1.7](#h_24)

### G

- **GET and POST** — [1.7](#h_24), [2.2](#h_33)
- **Google Maps** — [8.3](#h_107), [8.4](#h_108)
- **Gunicorn** — [9.3](#h_117)
- **gettext** — [5.4](#h_75)

### H

- **Health checks** — [9.8](#h_127)
- **HSTS** — [4.7](#h_67), [9.4](#h_118)
- **HTTP status codes** — [2.2](#h_33)
- **HTTPS** — [9.7](#h_121), [10.1](#h_131)

### I

- **Idempotency** — [3.10](#h_57), [7.5](#h_98)
- **Indexes (database)** — [3.3](#h_49), [3.10](#h_57)
- **Installation** — [0.4](#h_5), [1.2](#h_18)
- **Internationalization (i18n)** — [5.2](#h_72), [5.3](#h_73)

### J

- **JSON** — [2.2](#h_33), [2.3](#h_34)

### L

- **Let's Encrypt** — [9.7](#h_121), [10.2](#h_132)
- **Languages and language switching** — [5.3](#h_73), [5.4](#h_75)
- **LocalePreference** — [5.5](#h_78)
- **Localization (l10n)** — [5.2](#h_72), [5.6](#h_79)
- **Locale-aware API** — [5.7](#h_80)
- **Logging** — [9.8](#h_127)

### M

- **Management commands** — [3.7](#h_54), [7.5](#h_98)
- **Matplotlib** — [6.2](#h_85), [6.3](#h_86)
- **Migrations** — [3.5](#h_52)
- **mkcert** — [9.7](#h_121), [10.6](#h_136)
- **Models** — [3.4](#h_51)

### N

- **Number formatting** — [5.6](#h_79)
- **Nginx** — [9.4](#h_118)

### O

- **ORM** — [3.6](#h_53), [3.9](#h_56)

### P

- **Passwords** — [4.2](#h_62), [4.4](#h_64)
- **PostgreSQL** — [3.2](#h_45), [3.3](#h_49)
- **Price snapshots** — [3.3](#h_49), [3.4](#h_51)
- **PriceAlert** — [7.3](#h_95)

### Q

- **QuerySets** — [3.6](#h_53), [3.8](#h_55)

### R

- **Regions and currencies** — [5.5](#h_78)
- **Rate limiting** — [2.9](#h_40), [4.7](#h_67)
- **Registration** — [4.4](#h_64)
- **REST** — [2.1](#h_32), [2.2](#h_33)

### S

- **Sessions** — [1.10](#h_27), [1.11](#h_28)
- **Skeletons** — [0.2](#h_3), [0.10](#h_15)
- **SMTP** — [7.2](#h_94)
- **SQL injection** — [4.7](#h_67)
- **Static files** — [9.8](#h_127)
- **Swagger** — [2.3](#h_34), [2.8](#h_39)
- **Systemd** — [9.3](#h_117)

### T

- **Time zones** — [5.6](#h_79)
- **Translation catalogues** — [5.4](#h_75)
- **Tables** — [1.5](#h_22), [3.3](#h_49)
- **Templates** — [1.5](#h_22)
- **Tests** — [1.12](#h_29), [2.10](#h_41), [3.11](#h_58), [4.8](#h_68), [5.8](#h_81), [6.7](#h_90), [7.8](#h_102), [8.8](#h_112)
- **TLS** — [9.7](#h_121), [10.1](#h_131), [10.2](#h_132)
- **Tokens and sessions** — [1.10](#h_27), [4.7](#h_67)
- **Troubleshooting** — [1.13](#h_30), [2.11](#h_42), [3.12](#h_59), [4.9](#h_69), [5.9](#h_82), [6.8](#h_91), [7.9](#h_103), [8.9](#h_113), [9.10](#h_129), [10.9](#h_139)

### U

- **URL routing** — [1.3](#h_20)

### V

- **View functions** — [1.4](#h_21)
- **Virtual environments** — [0.4](#h_5)

### W

- **Win-acme** — [9.7](#h_121), [10.5](#h_135)

### Y

- **Yahoo Finance** — [2.7](#h_38), [3.7](#h_54)
