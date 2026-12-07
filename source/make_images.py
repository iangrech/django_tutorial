#!/usr/bin/env python3
"""Generate every figure used by the tutorial (PNG, 160 dpi)."""
import os, textwrap
from pathlib import Path
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".mplcache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Polygon, Circle
import matplotlib.dates as mdates
import numpy as np
from datetime import datetime, timedelta

OUT = Path(__file__).resolve().parents[1] / "images"
OUT.mkdir(exist_ok=True)

NAVY="#0B2545"; TEAL="#134074"; BLUE="#2F6690"; SKY="#D9E7F2"; ICE="#F3F7FA"
SAND="#F4EBD0"; GOLD="#E9A23B"; CORAL="#D95D39"; GREEN="#2A9D8F"; GREY="#5C6773"; LIGHT="#E8EDF2"; WHITE="#FFFFFF"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#CBD5E1",
    "savefig.facecolor": WHITE,
})

def canvas(w=14, h=8, title=None, subtitle=None):
    fig = plt.figure(figsize=(w, h), dpi=160)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, facecolor=WHITE, edgecolor="none"))
    if title:
        ax.text(0.55, h-0.55, title, fontsize=21, weight="bold", color=NAVY, va="center")
    if subtitle:
        ax.text(0.57, h-1.02, subtitle, fontsize=11.5, color=GREY, va="center")
    return fig, ax

def box(ax, x, y, w, h, title="", body="", fc=SKY, ec=BLUE, tc=NAVY, fs=11.5, bfs=9.5,
        bold=True, lw=1.4, rounded=0.16, title_dy=0.0, body_color=NAVY, align="center", icon=None):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.015,rounding_size={rounded}",
                       linewidth=lw, edgecolor=ec, facecolor=fc, zorder=2)
    ax.add_patch(p)
    cx = x + w/2 if align == "center" else x + 0.22
    ty = y + h - 0.35 + title_dy
    if icon:
        ax.text(cx, y + h - 0.34, icon, ha="center", va="center", fontsize=fs+4, zorder=3)
        ty = y + h - 0.72
    if title:
        ax.text(cx, ty, title, ha="center" if align=="center" else "left", va="center",
                fontsize=fs, weight="bold" if bold else "normal", color=tc, zorder=3)
    if body:
        ax.text(cx, y + h/2 - (0.12 if title else 0), body, ha="center" if align=="center" else "left",
                va="center", fontsize=bfs, color=body_color, zorder=3, linespacing=1.35)

def arrow(ax, x1, y1, x2, y2, color=BLUE, lw=2.0, style="-|>", rad=0.0, ls="-"):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=16,
                        linewidth=lw, color=color, connectionstyle=f"arc3,rad={rad}", zorder=1,
                        linestyle=ls)
    ax.add_patch(a)

def pill(ax, x, y, w, h, text, fc=NAVY, tc=WHITE, fs=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.16",
                                fc=fc, ec="none", zorder=4))
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=fs, color=tc, zorder=5)

def footnote(ax, w, text):
    ax.text(w-0.4, 0.28, text, ha="right", va="center", fontsize=7.8, color="#8A97A6")

# ---------------------------------------------------------------- roadmap
def fig_roadmap():
    fig, ax = canvas(16, 10, "The flight plan", "An introduction and ten build sections. One stock-market observatory, built one request at a time.")
    cards = [
        ("0", "Introduction", "Set up tools\nand the story", ICE, BLUE),
        ("1", "Django basics", "Multi-page forms,\nno cache", SKY, BLUE),
        ("2", "APIs + Swagger", "JSON, DRF,\nfinance quotes", "#E5F2EF", GREEN),
        ("3", "Postgres", "Schema, ORM,\nhistory", "#FBF1DE", GOLD),
        ("4", "Security", "Login, register,\nblock users", "#FBE7E1", CORAL),
        ("5", "Locale", "i18n, regions,\ncurrencies", "#E8F1F8", BLUE),
        ("6", "Charts", "Matplotlib\nprice history", "#E9E4F4", "#6D5AA8"),
        ("7", "Email", "Alerts and\nprice emails", "#E5F2EF", GREEN),
        ("8", "Maps", "Google Maps\nhead office pin", "#FBF1DE", GOLD),
        ("9", "Deployment", "Nginx, TLS,\npublic server", "#FBE7E1", CORAL),
        ("10", "Certificates", "Let's Encrypt\nlab", "#E9E4F4", "#6D5AA8"),
    ]
    x0, y0, bw, bh, gx, gy = 0.7, 6.55, 3.55, 2.05, 0.25, 0.30
    for i, (num, name, desc, fc, ec) in enumerate(cards):
        row, col = divmod(i, 4)
        x = x0 + col*(bw+gx); y = y0 - row*(bh+gy)
        if num == "0":
            box(ax, x, y, bw, bh, "Introduction", "", fc=fc, ec=ec, fs=11.5, bfs=10)
            ax.text(x+bw/2, y+bh*0.36, desc, ha="center", va="center", fontsize=9.2, color="#43505E")
        else:
            box(ax, x, y, bw, bh, f"Section {num}", name, fc=fc, ec=ec, fs=10.5, bfs=10.2)
            ax.text(x+bw/2, y+bh*0.33, desc, ha="center", va="center", fontsize=9.2, color="#43505E")
            ax.add_patch(Circle((x+0.36, y+bh-0.34), 0.23, facecolor=ec, edgecolor="none", zorder=4))
            ax.text(x+0.36, y+bh-0.34, num, ha="center", va="center", fontsize=9.8, color=WHITE, weight="bold", zorder=5)
        if col < 3 and i < len(cards)-1:
            arrow(ax, x+bw+0.02, y+bh/2, x+bw+gx-0.02, y+bh/2, color=ec, lw=1.6)
    ax.text(0.7, 1.2, "Each section ends with a challenge; each challenge ends with working code you can run.",
            fontsize=10, color=GREY, va="center")
    footnote(ax, 16, "Roadmap")
    fig.savefig(OUT/"fig00_roadmap.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- http cycle
def fig_http_cycle():
    fig, ax = canvas(14, 8.2, "One request, six jobs", "Django is a traffic controller. The browser asks; Django routes, fetches, renders and answers.")
    # central request
    items = [
        (1.0, 5.4, "Browser", "GET /stocks/AAPL/", SKY, BLUE),
        (5.1, 5.4, "URL dispatcher", "urls.py → view", "#E5F2EF", GREEN),
        (9.2, 5.4, "View", "views.py\nread query params", "#FBF1DE", GOLD),
        (9.2, 2.3, "Model / ORM", "models.py\nSQL under the hood", "#FBE7E1", CORAL),
        (5.1, 2.3, "Template", "HTML + {{ variables }}", "#E9E4F4", "#6D5AA8"),
        (1.0, 2.3, "Response", "200 OK + HTML", SKY, BLUE),
    ]
    for x, y, t, b, fc, ec in items:
        box(ax, x, y, 3.4, 1.35, t, b, fc=fc, ec=ec, fs=12, bfs=9.2)
    # arrows cycle
    arrow(ax, 4.42, 6.07, 5.07, 6.07, color=BLUE)
    arrow(ax, 8.52, 6.07, 9.17, 6.07, color=BLUE)
    arrow(ax, 10.9, 5.38, 10.9, 3.7, color=BLUE)
    arrow(ax, 9.17, 2.97, 8.53, 2.97, color=BLUE)
    arrow(ax, 5.07, 2.97, 4.43, 2.97, color=BLUE)
    arrow(ax, 2.7, 2.3, 2.7, 2.25, color=BLUE, style="-", lw=0.1)
    arrow(ax, 1.0, 2.97, 0.7, 2.97, color=BLUE, style="-", lw=0.1)
    # return arrow around left
    arrow(ax, 2.68, 2.28, 2.68, 1.5, color=BLUE, rad=0)
    arrow(ax, 2.68, 1.5, 12.4, 1.5, color=BLUE, rad=0)
    arrow(ax, 12.4, 1.5, 12.4, 6.6, color=BLUE, rad=0)
    ax.text(7.3, 1.25, "The cycle repeats on every click, form post, API call or page refresh.", fontsize=9.5, color=GREY, ha="center")
    ax.text(7.3, 7.5, "1  Ask", fontsize=10, color=BLUE, weight="bold", ha="center")
    ax.text(7.3, 4.15, "2  Answer", fontsize=10, color=BLUE, weight="bold", ha="center")
    # code note
    box(ax, 0.7, 0.5, 12.65, 0.65, "", "A view is a Python function or class. A URL pattern maps a path to it. A template turns data into HTML.",
        fc=ICE, ec="#D6E2EC", fs=9, bfs=9.3, align="left")
    footnote(ax, 14, "Request / response cycle")
    fig.savefig(OUT/"fig01_http_cycle.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- no-cache flow
def fig_no_cache():
    fig, ax = canvas(15, 8, "Challenge 1: carry the answers in the form", "No session, no cache. Every step posts hidden fields forward, so a reload really does start again.")
    steps = [
        ("1  Name", "First name\nSurname", "hidden: —"),
        ("2  Country", "Country", "hidden: first, surname"),
        ("3  Date of birth", "Date of birth", "hidden: first, surname, country"),
        ("4  Result", "Age sentence", "hidden: all four answers"),
    ]
    x = 0.7
    for i, (t, b, hid) in enumerate(steps):
        fc = ["#E5F2EF", "#FBF1DE", "#FBE7E1", "#E9E4F4"][i]
        ec = [GREEN, GOLD, CORAL, "#6D5AA8"][i]
        box(ax, x, 3.65, 3.1, 2.05, t, b, fc=fc, ec=ec, fs=12, bfs=10.3)
        ax.text(x+1.55, 3.28, hid, fontsize=8.4, color=GREY, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.25", facecolor=WHITE, edgecolor="none"))
        if i < 3:
            arrow(ax, x+3.12, 4.65, x+3.55, 4.65, color=BLUE)
        x += 3.55
    ax.text(0.85, 2.55, "POST", fontsize=9, color=BLUE, weight="bold")
    ax.text(4.4, 2.55, "POST", fontsize=9, color=BLUE, weight="bold")
    ax.text(7.95, 2.55, "POST", fontsize=9, color=BLUE, weight="bold")
    # reload callout
    box(ax, 4.3, 1.25, 6.4, 0.95, "", "Reload / bookmark any step  →  Django sees a fresh GET  →  you start at step 1.",
        fc="#FBE7E1", ec=CORAL, bfs=9.4)
    ax.text(0.8, 1.6, "Trade-off", fontsize=11, weight="bold", color=CORAL, va="center")
    ax.text(0.8, 1.25, "The state lives\nin the browser.", fontsize=9, color=GREY, va="center")
    footnote(ax, 15, "No-cache flow")
    fig.savefig(OUT/"fig02_no_cache_flow.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- session flow
def fig_session():
    fig, ax = canvas(15, 8, "Challenge 2: let the server remember", "A session id in a cookie points at a server-side store. Reload the page and the answers are still there.")
    box(ax, 0.8, 4.0, 4.2, 2.2, "Browser", "sessionid=8f3a…\nforms pre-filled\n“Update” and “Start over”", fc=SKY, ec=BLUE, fs=13, bfs=10)
    box(ax, 5.9, 4.0, 3.9, 2.2, "Django session", "request.session\ncapture.first_name\ncapture.country ...", fc="#E5F2EF", ec=GREEN, fs=13, bfs=10)
    box(ax, 10.7, 4.0, 3.4, 2.2, "Session store", "database / Redis\nkey → serialised dict", fc="#FBF1DE", ec=GOLD, fs=13, bfs=10)
    arrow(ax, 5.02, 5.35, 5.86, 5.35, color=BLUE)
    ax.text(5.44, 5.55, "cookie", fontsize=8.5, color=GREY, ha="center")
    arrow(ax, 5.86, 4.75, 5.02, 4.75, color=BLUE)
    ax.text(5.44, 4.5, "session data", fontsize=8.5, color=GREY, ha="center")
    arrow(ax, 9.82, 5.1, 10.66, 5.1, color=BLUE)
    # flow below
    labels = [("GET /challenge2/name/", "read session → prefill"), ("POST", "validate → write session"), ("reload", "read again → same values"), ("Start over", "session.flush() → empty")]
    xs = [0.8, 4.6, 8.4, 12.2]
    for i, ((a, b), x) in enumerate(zip(labels, xs)):
        box(ax, x, 1.6, 3.3, 1.15, a, b, fc=ICE, ec="#C9D8E5", fs=9.8, bfs=8.7)
        if i < 3:
            arrow(ax, x+3.32, 2.17, x+3.78, 2.17, color=BLUE, lw=1.4)
    ax.text(7.5, 3.35, "The browser never sees the data store — only an opaque session key.", ha="center", fontsize=9.5, color=GREY)
    footnote(ax, 15, "Session flow")
    fig.savefig(OUT/"fig03_session_flow.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- API layers
def fig_api_layers():
    fig, ax = canvas(15, 9.2, "Section 2: an API is a contract", "One JSON shape in, one JSON shape out. Swagger is the readable menu of that contract.")
    box(ax, 0.7, 4.9, 3.4, 2.1, "Client", "browser JavaScript\ncurl\nSwagger UI", fc=SKY, ec=BLUE, fs=13, bfs=10)
    box(ax, 5.0, 6.2, 4.1, 1.35, "DRF view", "APIView / @api_view\nHTTP 200 / 400", fc="#E5F2EF", ec=GREEN, fs=12, bfs=9.4)
    box(ax, 5.0, 4.5, 4.1, 1.35, "Serializer", "validate types,\nrequired fields, dates", fc="#FBF1DE", ec=GOLD, fs=12, bfs=9.4)
    box(ax, 5.0, 2.8, 4.1, 1.35, "Service", "pure Python logic\nage / build string", fc="#FBE7E1", ec=CORAL, fs=12, bfs=9.4)
    box(ax, 10.45, 4.5, 3.8, 2.1, "JSON response", '{"age":\n "36 yrs and 6 months"}', fc="#E9E4F4", ec="#6D5AA8", fs=12, bfs=10)
    box(ax, 10.45, 2.8, 3.8, 1.35, "Finance adapter", "Yahoo chart API\nlabelled demo fallback", fc=ICE, ec=BLUE, fs=11, bfs=8.8)
    arrow(ax, 4.12, 5.95, 4.97, 6.75, color=BLUE)
    arrow(ax, 4.12, 5.6, 4.97, 5.2, color=BLUE)
    arrow(ax, 5.0, 6.05, 5.0, 5.9, color=GREEN, lw=1.5)
    arrow(ax, 5.0, 5.55, 5.0, 5.15, color=GOLD, lw=1.5)
    arrow(ax, 5.0, 4.25, 5.0, 4.2, color=CORAL, lw=1.5)
    arrow(ax, 9.12, 3.45, 10.42, 4.8, color=BLUE, rad=-0.15)
    arrow(ax, 9.12, 6.55, 10.42, 5.8, color=BLUE)
    ax.text(7.1, 2.15, "Swagger: /api/docs/", fontsize=10.5, color=NAVY, weight="bold", ha="center")
    ax.text(7.1, 1.8, "same endpoints, generated documentation, “Try it out”", fontsize=9, color=GREY, ha="center")
    ax.text(2.4, 4.35, "Contract", fontsize=11, weight="bold", color=NAVY)
    ax.text(2.4, 4.0, "request → response", fontsize=9, color=GREY)
    footnote(ax, 15, "API layers")
    fig.savefig(OUT/"fig04_api_layers.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- ERD
def fig_erd():
    fig, ax = canvas(14.5, 8.6, "Section 3: two tables, one relationship", "A ticker is a thing. A price snapshot is a fact about that thing at a moment in time.")
    # ticker
    box(ax, 0.7, 2.2, 4.4, 4.6, "", "", fc=WHITE, ec=BLUE, lw=1.8)
    ax.add_patch(Rectangle((0.7, 6.05), 4.4, 0.75, facecolor=BLUE, edgecolor="none", zorder=4))
    ax.text(2.9, 6.42, "stocks_ticker", color=WHITE, fontsize=13, weight="bold", ha="center", va="center", zorder=5)
    rows = [("PK", "id", "bigserial"), ("UK", "symbol", "varchar(12)"), ("", "name", "varchar(120)"), ("", "created_at", "timestamptz")]
    for i, (k, n, t) in enumerate(rows):
        yy = 5.65 - i*0.78
        ax.text(1.0, yy, k, fontsize=8.2, color=GOLD, weight="bold")
        ax.text(1.55, yy, n, fontsize=10.4, color=NAVY)
        ax.text(4.55, yy, t, fontsize=8.8, color=GREY, ha="right")
        ax.plot([0.85, 4.95], [yy-0.22, yy-0.22], color="#E8EDF2", lw=0.8)
    # price snapshot
    box(ax, 8.4, 1.5, 5.5, 5.3, "", "", fc=WHITE, ec=GREEN, lw=1.8)
    ax.add_patch(Rectangle((8.4, 6.05), 5.5, 0.75, facecolor=GREEN, edgecolor="none", zorder=4))
    ax.text(11.15, 6.42, "stocks_pricesnapshot", color=WHITE, fontsize=13, weight="bold", ha="center", va="center", zorder=5)
    rows2 = [("PK", "id", "bigserial"), ("FK", "ticker_id", "→ ticker.id"), ("", "price", "numeric(12,4)"), ("", "observed_at", "timestamptz"), ("", "source", "varchar(40)")]
    for i, (k, n, t) in enumerate(rows2):
        yy = 5.65 - i*0.78
        ax.text(8.75, yy, k, fontsize=8.2, color=GOLD, weight="bold")
        ax.text(9.32, yy, n, fontsize=10.4, color=NAVY)
        ax.text(13.62, yy, t, fontsize=8.8, color=GREY, ha="right")
        ax.plot([8.55, 13.75], [yy-0.22, yy-0.22], color="#E8EDF2", lw=0.8)
    # relationship
    ax.plot([5.12, 6.45], [4.55, 4.55], color=GOLD, lw=2.2)
    ax.plot([6.45, 6.45], [4.55, 4.15], color=GOLD, lw=2.2)
    ax.plot([6.45, 8.38], [4.15, 4.15], color=GOLD, lw=2.2)
    ax.text(5.2, 4.78, "1", fontsize=12, color=GOLD, weight="bold")
    ax.text(8.16, 4.36, "N", fontsize=12, color=GOLD, weight="bold")
    ax.text(6.6, 4.65, "one ticker has many snapshots", fontsize=8.8, color=GREY)
    ax.text(0.85, 1.3, "Unique together: (ticker_id, observed_at)  →  fetching the same minute twice updates instead of duplicating.", fontsize=9.2, color=GREY)
    # future alert table faded
    box(ax, 8.4, 0.45, 5.5, 0.65, "", "Later: PriceAlert(user, ticker, threshold, direction) — Section 7", fc="#F6F8FA", ec="#D6DEE7", bfs=8.2)
    footnote(ax, 14.5, "Entity relationship")
    fig.savefig(OUT/"fig05_schema.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- pipeline
def fig_pipeline():
    fig, ax = canvas(15, 8, "Section 3: the price pipeline", "Fetch, normalise, store, read. Idempotent commands make a scheduler safe to run again.")
    stages = [
        ("Scheduler", "cron / Task Scheduler\nor manual run", SKY, BLUE),
        ("fetch_prices", "Django management\ncommand", "#E5F2EF", GREEN),
        ("Finance adapter", "Yahoo chart API\n→ demo fallback", "#FBF1DE", GOLD),
        ("PostgreSQL", "ticker + snapshot\nunique constraint", "#FBE7E1", CORAL),
        ("Django / API", "ORM queries,\nhistorical table", "#E9E4F4", "#6D5AA8"),
    ]
    x = 0.6
    for i, (t, b, fc, ec) in enumerate(stages):
        box(ax, x, 4.0, 2.55, 2.05, t, b, fc=fc, ec=ec, fs=11, bfs=8.8)
        if i < 4:
            arrow(ax, x+2.57, 5.02, x+2.95, 5.02, color=ec)
        x += 2.95
    ax.annotate("", xy=(3.4, 3.6), xytext=(12.8, 3.6), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2, linestyle="--"))
    ax.text(8.1, 3.32, "repeat every N minutes — same ticker + same observation slot must not duplicate", ha="center", fontsize=9, color=GREY)
    box(ax, 1.0, 1.65, 5.5, 0.95, "", "Website: dropdown → history table", fc=ICE, ec=BLUE, fs=9.6)
    box(ax, 8.1, 1.65, 5.5, 0.95, "", "API: /api/prices/AAPL/?limit=90", fc=ICE, ec=BLUE, fs=9.6)
    ax.text(0.9, 1.1, "The web page and the JSON endpoint read the same rows. That is the point of the database.", fontsize=9.3, color=GREY)
    footnote(ax, 15, "Price pipeline")
    fig.savefig(OUT/"fig06_pipeline.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- auth flow
def fig_auth():
    fig, ax = canvas(15, 9.2, "Section 4: who gets in, and who gets shown the door",
                     "Authentication proves identity. Authorisation decides what that identity may do.")
    # separators
    for y in [6.15, 4.3, 2.4]:
        ax.plot([0.5, 14.5], [y, y], color="#E8EDF2", lw=1)
    # sign-in row
    ax.text(0.7, 7.05, "Visitor", fontsize=10, color=GREY, weight="bold")
    box(ax, 2.0, 6.6, 2.9, 0.85, "login form", "username + password", fc=SKY, ec=BLUE, fs=10, bfs=8.4)
    box(ax, 5.6, 6.6, 2.9, 0.85, "authenticate()", "check credentials", fc="#E5F2EF", ec=GREEN, fs=10, bfs=8.4)
    box(ax, 9.2, 6.6, 3.4, 0.85, "is_active?", "blocked account → no session", fc="#FBE7E1", ec=CORAL, fs=10, bfs=8.4)
    arrow(ax, 4.92, 7.02, 5.56, 7.02, color=BLUE)
    arrow(ax, 8.52, 7.02, 9.16, 7.02, color=BLUE)
    ax.text(10.95, 6.35, "allowed", fontsize=8.4, color=GREEN)
    # session row
    ax.text(0.7, 5.35, "Django auth", fontsize=10, color=GREY, weight="bold")
    box(ax, 5.4, 4.75, 4.2, 0.9, "session created", "request.user available", fc=SKY, ec=BLUE, fs=10, bfs=8.5)
    arrow(ax, 10.7, 6.55, 9.65, 5.7, color=GREEN)
    # middleware row
    ax.text(0.7, 3.4, "Middleware", fontsize=10, color=GREY, weight="bold")
    box(ax, 2.0, 2.85, 4.6, 0.9, "every request", "middleware checks user.is_active", fc="#E5F2EF", ec=GREEN, fs=10, bfs=8.4)
    box(ax, 7.6, 2.85, 4.7, 0.9, "still active?", "yes → continue   no → logout + redirect", fc="#FBF1DE", ec=GOLD, fs=10, bfs=8.4)
    arrow(ax, 6.62, 3.3, 7.56, 3.3, color=BLUE)
    # staff row
    ax.text(0.7, 1.45, "Staff", fontsize=10, color=GREY, weight="bold")
    box(ax, 2.0, 0.9, 4.6, 0.9, "staff action", "admin action / block_user", fc="#FBE7E1", ec=CORAL, fs=10, bfs=8.4)
    box(ax, 7.6, 0.9, 4.7, 0.9, "is_active = False", "next request is refused", fc="#FBE7E1", ec=CORAL, fs=10, bfs=8.4)
    arrow(ax, 6.62, 1.35, 7.56, 1.35, color=CORAL)
    arrow(ax, 9.95, 2.42, 9.95, 1.82, color=CORAL, ls="--")
    footnote(ax, 15, "Authentication and blocking")
    fig.savefig(OUT/"fig07_auth_flow.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- chart mockup
def fig_chart():
    fig = plt.figure(figsize=(15, 8.4), dpi=160)
    axbg = fig.add_axes([0,0,1,1]); axbg.set_xlim(0,15); axbg.set_ylim(0,8.4); axbg.axis("off")
    axbg.add_patch(Rectangle((0,0),15,8.4,color="#EEF3F7"))
    # browser card
    axbg.add_patch(FancyBboxPatch((0.55,0.55),13.9,7.3,boxstyle="round,pad=0.02,rounding_size=0.18",fc=WHITE,ec="#D5E0E9",lw=1.2))
    axbg.add_patch(FancyBboxPatch((0.55,7.25),13.9,0.6,boxstyle="round,pad=0.02,rounding_size=0.18",fc=NAVY,ec=NAVY))
    for i,c in enumerate(["#FF6B6B","#FFD166","#06D6A0"]):
        axbg.add_patch(Circle((0.95+i*0.28,7.55),0.065,color=c))
    axbg.text(2.0,7.55,"DjangoFinSim / stocks / AAPL",color="#D9E7F2",fontsize=9.5,va="center")
    axbg.text(0.95,6.75,"Apple Inc.",fontsize=19,weight="bold",color=NAVY)
    axbg.text(0.95,6.38,"AAPL · NASDAQ · USD",fontsize=10,color=GREY)
    axbg.text(9.2,6.9,"$232.18",fontsize=25,weight="bold",color=GREEN,ha="left")
    axbg.text(9.2,6.5,"+1.42 (0.62%) today",fontsize=10,color=GREEN,ha="left")
    # period pills
    labels=["1D","1W","1M","1Y"]
    for i,l in enumerate(labels):
        x=0.95+i*0.9
        active = l=="1M"
        axbg.add_patch(FancyBboxPatch((x,5.85),0.75,0.33,boxstyle="round,pad=0.01,rounding_size=0.14",fc=NAVY if active else "#E8EEF3",ec="none"))
        axbg.text(x+0.375,6.015,l,fontsize=8.2,color=WHITE if active else GREY,ha="center",va="center",weight="bold")
    # chart axes
    ax = fig.add_axes([0.095,0.21,0.55,0.5])
    dates = [datetime(2026,11,3)+timedelta(days=i) for i in range(31)]
    rng=np.random.default_rng(4)
    base=np.linspace(218,232,31)+np.cumsum(rng.normal(0,1.5,31))
    ax.plot(dates,base,color=BLUE,lw=2.2)
    ax.fill_between(dates,base.min()-3,base,color=SKY,alpha=0.75)
    ax.set_facecolor(WHITE)
    for s in ["top","right"]: ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#CED8E2"); ax.spines["bottom"].set_color("#CED8E2")
    ax.tick_params(labelsize=8.2,colors=GREY)
    ax.grid(axis="y",color="#E8EDF2",lw=0.8)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.set_ylim(base.min()-2,base.max()+2)
    ax.set_ylabel("USD",fontsize=8.5,color=GREY)
    # sidebar table
    axbg.text(10.75,5.55,"Recent closes",fontsize=10,weight="bold",color=NAVY)
    for i,(d,p) in enumerate([("28 Nov",231.4),("27 Nov",229.9),("26 Nov",230.6),("25 Nov",228.7),("24 Nov",227.9)]):
        y=5.15-i*0.47
        axbg.text(10.75,y,d,fontsize=8.8,color=GREY)
        axbg.text(13.55,y,f"{p:.2f}",fontsize=8.8,color=NAVY,ha="right")
        axbg.plot([10.75,13.55],[y-0.14,y-0.14],color="#EEF3F7",lw=0.8)
    axbg.text(0.95,0.9,"Generated on the server with Matplotlib → PNG. Range controls re-query the same price table.",fontsize=8.8,color=GREY)
    axbg.text(0.6,0.28,"Figure 12 — The chart page you will build",fontsize=8,color="#7B8794")
    fig.savefig(OUT/"fig08_chart.png",bbox_inches="tight",pad_inches=0.1)
    plt.close(fig)

# ---------------------------------------------------------------- email
def fig_email():
    fig, ax = canvas(15, 8, "Section 7: a price crosses a line — the inbox hears about it", "Alerts are rules. A scheduled command evaluates the rules, applies a cooldown, then hands a message to email.")
    box(ax, 0.7, 4.6, 2.9, 2.0, "PriceAlert", "user\nthreshold\ndirection\ncooldown", fc="#FBF1DE", ec=GOLD, fs=11.5, bfs=9.2)
    box(ax, 4.4, 4.6, 2.7, 2.0, "check_alerts", "cron / scheduler\nmanagement command", fc="#E5F2EF", ec=GREEN, fs=11.5, bfs=8.9)
    box(ax, 7.8, 4.6, 2.7, 2.0, "quote service", "fetch current price\nor labelled fallback", fc="#FBE7E1", ec=CORAL, fs=11.5, bfs=8.9)
    box(ax, 11.2, 4.6, 3.0, 2.0, "SMTP / console", "send_mail()\nplain text + metadata", fc="#E9E4F4", ec="#6D5AA8", fs=11.5, bfs=8.9)
    for x in [3.62, 7.12, 10.52]:
        arrow(ax, x, 5.6, x+0.74, 5.6, color=BLUE)
    box(ax, 1.4, 2.35, 5.4, 1.15, "Rule", "above 250 → trigger   /   below 180 → trigger", fc=ICE, ec=BLUE, fs=10.2, bfs=8.9)
    box(ax, 8.1, 2.35, 5.6, 1.15, "Cooldown", "one email per alert per 24 hours", fc=ICE, ec=BLUE, fs=10.2, bfs=8.9)
    ax.text(7.55, 1.75, "No alert fatigue. No duplicate storm when the scheduler runs every five minutes.", fontsize=9.5, color=GREY, ha="center")
    box(ax, 1.4, 0.55, 5.4, 0.8, "", "Button flow: logged-in user → POST → latest prices email", fc="#E5F2EF", ec=GREEN, fs=9.2)
    box(ax, 8.1, 0.55, 5.6, 0.8, "", "Development: EMAIL_BACKEND=console — read it in the terminal", fc="#FBF1DE", ec=GOLD, fs=9.2)
    footnote(ax, 15, "Alert and email pipeline")
    fig.savefig(OUT/"fig09_email.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- map
def fig_map():
    fig = plt.figure(figsize=(15, 8.4), dpi=160)
    ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,15); ax.set_ylim(0,8.4); ax.axis("off")
    ax.add_patch(Rectangle((0,0),15,8.4,facecolor="#EEF3F7"))
    ax.add_patch(FancyBboxPatch((0.5,0.5),14.0,7.4,boxstyle="round,pad=0.02,rounding_size=0.16",fc=WHITE,ec="#D5E0E9"))
    # map background
    ax.add_patch(Rectangle((0.5,0.5),8.9,7.4,facecolor="#E8F0E6",edgecolor="none"))
    # roads
    for pts in [[(0.7,2.2),(3.2,3.6),(5.8,4.5),(9.2,6.1)],[(0.7,6.6),(2.8,5.7),(5.2,5.0),(7.1,4.6),(9.2,4.2)],[(2.2,0.7),(3.0,2.5),(4.0,4.4),(4.7,7.6)],[(6.0,0.7),(6.6,2.5),(7.4,4.5),(8.2,7.5)]]:
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        ax.plot(xs,ys,color="white",lw=8,solid_capstyle="round",zorder=2)
        ax.plot(xs,ys,color="#D8D2BE",lw=1.0,zorder=3)
    # blocks
    rng=np.random.default_rng(2)
    for _ in range(22):
        x=rng.uniform(1,8.8); y=rng.uniform(1,7.2); w=rng.uniform(0.3,0.7); h=rng.uniform(0.25,0.55)
        ax.add_patch(Rectangle((x,y),w,h,facecolor="#DDE7D8",edgecolor="#C9D6C3",lw=0.5,zorder=1))
    ax.text(1.0,7.55,"Cupertino, California",fontsize=13,weight="bold",color="#40523D")
    # pin
    ax.plot([6.25],[5.15],marker="o",markersize=24,color=CORAL,zorder=7,markeredgecolor="white",markeredgewidth=3)
    ax.plot([6.25],[5.15],marker="o",markersize=7,color="white",zorder=8)
    ax.plot([6.25,6.25],[5.15,4.65],color=CORAL,lw=2,zorder=6)
    # info card
    ax.add_patch(FancyBboxPatch((9.65,2.35),4.25,3.55,boxstyle="round,pad=0.03,rounding_size=0.18",fc=WHITE,ec="#D5E0E9",lw=1.1,zorder=9))
    ax.text(9.95,5.5,"Apple Inc. — AAPL",fontsize=13,weight="bold",color=NAVY,zorder=10)
    ax.text(9.95,5.05,"One Apple Park Way",fontsize=10,color=GREY,zorder=10)
    ax.text(9.95,4.68,"Cupertino, CA 95014",fontsize=10,color=GREY,zorder=10)
    ax.text(9.95,4.28,"37.3349, -122.0090",fontsize=9,color=BLUE,zorder=10)
    ax.add_patch(FancyBboxPatch((9.95,2.75),3.2,0.8,boxstyle="round,pad=0.02,rounding_size=0.12",fc="#E5F2EF",ec="none",zorder=10))
    ax.text(11.55,3.15,"Head office pin",fontsize=9,color=GREEN,weight="bold",ha="center",zorder=11)
    ax.text(0.85,1.0,"Google Maps JavaScript API (key-restricted) with an OpenStreetMap fallback when no key is configured.",fontsize=8.5,color="#4A5A4A")
    ax.text(0.55,0.2,"Figure 14 — Head-office map on the stock page",fontsize=8,color="#7B8794")
    fig.savefig(OUT/"fig10_map.png",bbox_inches="tight",pad_inches=0.1)
    plt.close(fig)

# ---------------------------------------------------------------- deployment
def fig_deploy():
    fig, ax = canvas(15, 8.6, "Section 9: the public route to your Django app", "Only Nginx faces the internet. Gunicorn runs Django. Postgres is private. TLS wraps the visitor's connection.")
    # internet
    box(ax, 0.6, 5.5, 2.4, 1.4, "Visitor", "HTTPS :443", fc=SKY, ec=BLUE, fs=12, bfs=9.3)
    box(ax, 3.6, 5.5, 2.5, 1.4, "DNS + TLS", "A/AAAA record\ncertificate", fc="#E9E4F4", ec="#6D5AA8", fs=12, bfs=9.0)
    box(ax, 6.8, 5.2, 3.0, 2.0, "Nginx", "TLS termination\nstatic files\nreverse proxy", fc="#E5F2EF", ec=GREEN, fs=13, bfs=9.1)
    box(ax, 10.5, 5.2, 3.9, 2.0, "Gunicorn", "3–4 Django workers\n127.0.0.1:8000\nor unix socket", fc="#FBF1DE", ec=GOLD, fs=13, bfs=9.1)
    arrow(ax, 3.02, 6.2, 3.56, 6.2, color=BLUE)
    arrow(ax, 6.12, 6.2, 6.76, 6.2, color=BLUE)
    arrow(ax, 9.82, 6.2, 10.46, 6.2, color=BLUE)
    box(ax, 6.8, 2.4, 3.0, 1.65, "PostgreSQL", "private network\nbackups + WAL", fc="#FBE7E1", ec=CORAL, fs=12, bfs=9.0)
    box(ax, 10.5, 2.4, 3.9, 1.65, "Django app", "settings from env\nDEBUG=False\nALLOWED_HOSTS", fc=ICE, ec=BLUE, fs=12, bfs=8.9)
    arrow(ax, 12.4, 5.16, 12.4, 4.1, color=BLUE)
    arrow(ax, 10.44, 3.2, 9.84, 3.2, color=BLUE)
    box(ax, 0.6, 2.4, 4.9, 1.65, "Operational guardrails", "HTTPS redirect · HSTS · secure cookies\nhealth check · logs · database backups", fc="#F6F8FA", ec="#B9C6D3", fs=10, bfs=8.7)
    ax.add_patch(FancyBboxPatch((3.9,1.1),10.9,0.75,boxstyle="round,pad=0.02,rounding_size=0.15",fc="#EEF3F7",ec="none"))
    ax.text(9.35,1.47,"Internet-facing layer",fontsize=9.5,color=GREY,ha="center",weight="bold")
    ax.plot([9.35,9.35],[1.2,0.95],color=GREY,lw=1)
    ax.text(9.35,0.75,"Certificate renewal and monitoring are part of the service, not an afterthought.",fontsize=9,color=GREY,ha="center")
    footnote(ax, 15, "Deployment topology")
    fig.savefig(OUT/"fig11_deploy.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- TLS chain
def fig_tls():
    fig, ax = canvas(15, 8.3, "Section 10: why the padlock is trusted", "A browser trusts a root. The server sends a leaf plus intermediates. An ACME client does the paperwork.")
    box(ax, 0.8, 5.2, 3.2, 1.55, "Root CA", "trust store\n(OS / browser)", fc="#E9E4F4", ec="#6D5AA8", fs=12.5, bfs=9.2)
    box(ax, 5.0, 5.2, 3.7, 1.55, "Intermediate CA", "signed by the root", fc="#E5F2EF", ec=GREEN, fs=12.5, bfs=9.2)
    box(ax, 9.6, 5.2, 4.0, 1.55, "Leaf certificate", "your domain\nfullchain.pem", fc="#FBF1DE", ec=GOLD, fs=12.5, bfs=9.2)
    arrow(ax, 4.02, 5.98, 4.96, 5.98, color=BLUE)
    arrow(ax, 8.72, 5.98, 9.56, 5.98, color=BLUE)
    box(ax, 4.6, 2.9, 5.3, 1.5, "ACME client", "certbot · win-acme\nmkcert for local only", fc="#FBE7E1", ec=CORAL, fs=12, bfs=9.0)
    arrow(ax, 9.3, 4.35, 11.0, 5.15, color=CORAL, ls="--")
    ax.text(10.15, 4.62, "issues / renews", fontsize=8.6, color=CORAL)
    box(ax, 11.2, 2.9, 3.1, 1.5, "Browser", "padlock + identity\nno warning", fc=SKY, ec=BLUE, fs=12, bfs=8.8)
    arrow(ax, 9.94, 3.65, 11.16, 3.65, color=BLUE)
    ax.text(7.25, 2.3, "The private key never leaves your server. The certificate is public.", fontsize=9.4, color=GREY, ha="center")
    ax.text(7.25, 1.55, "Let's Encrypt = publicly trusted and free. mkcert = local development only.", fontsize=9.2, color=NAVY, ha="center", weight="bold")
    footnote(ax, 15, "Certificate chain")
    fig.savefig(OUT/"fig12_tls_chain.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- age timeline
def fig_age():
    fig, ax = canvas(14, 6.8, "Exact age is calendar arithmetic, not division", "Count completed years first, then completed months. Month lengths and leap days matter.")
    ax.plot([1.1, 12.9], [3.6, 3.6], color="#C9D8E5", lw=9, solid_capstyle="round", zorder=1)
    points = [(1.7, "20 May 1990", "Date of birth", CORAL), (6.4, "20 May 2026", "36 years completed", GREEN), (9.0, "20 Nov 2026", "36 years 6 months", GOLD), (11.6, "3 Dec 2026", "today", BLUE)]
    for x, d, label, c in points:
        ax.plot([x],[3.6],marker="o",markersize=18,color=c,zorder=3,markeredgecolor="white",markeredgewidth=2.5)
        ax.text(x, 4.15, d, ha="center", fontsize=10, weight="bold", color=NAVY)
        ax.text(x, 3.0, label, ha="center", fontsize=8.8, color=GREY)
    box(ax, 1.2, 0.6, 5.0, 1.3, "Years", "36 completed years\n(birthday already passed in 2026)", fc="#E5F2EF", ec=GREEN, fs=11, bfs=8.8)
    box(ax, 7.0, 0.6, 5.6, 1.3, "Months", "20 May → 3 Dec = 6 completed months\n(day 3 is before day 20 of December)", fc="#FBF1DE", ec=GOLD, fs=11, bfs=8.6)
    ax.text(7.0, 2.15, "Result: 36 yrs and 6 months", fontsize=12, weight="bold", color=NAVY, ha="center")
    footnote(ax, 14, "Age calculation")
    fig.savefig(OUT/"fig13_age_timeline.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- final UI / anatomy
def fig_ui():
    fig = plt.figure(figsize=(15, 8.6), dpi=160)
    ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,15); ax.set_ylim(0,8.6); ax.axis("off")
    ax.add_patch(Rectangle((0,0),15,8.6,facecolor="#EEF3F7"))
    ax.add_patch(FancyBboxPatch((0.55,0.55),13.9,7.5,boxstyle="round,pad=0.02,rounding_size=0.18",fc=WHITE,ec="#D5E0E9"))
    ax.add_patch(Rectangle((0.55,7.45),13.9,0.6,facecolor=NAVY,edgecolor="none"))
    ax.text(1.0,7.75,"DjangoFinSim",color="white",fontsize=13,weight="bold")
    ax.text(3.0,7.75,"Dashboard",color="#D9E7F2",fontsize=9.5)
    ax.text(4.7,7.75,"Stocks",color="#D9E7F2",fontsize=9.5)
    ax.text(6.2,7.75,"Alerts",color="#D9E7F2",fontsize=9.5)
    ax.text(13.4,7.75,"Nova Reyes  ·  Logout",color="#D9E7F2",fontsize=8.5,ha="right")
    ax.text(1.0,6.85,"Good evening, Nova.",fontsize=22,weight="bold",color=NAVY)
    ax.text(1.0,6.45,"The market closed 2 hours ago. Here is the latest snapshot.",fontsize=10.5,color=GREY)
    cards=[("AAPL","232.18","+0.62%",GREEN),("MSFT","428.50","-0.18%",CORAL),("GOOGL","191.24","+0.44%",GREEN),("TSLA","421.06","-1.32%",CORAL)]
    for i,(sym,price,chg,col) in enumerate(cards):
        x=1.0+i*3.2
        ax.add_patch(FancyBboxPatch((x,4.5),2.85,1.5,boxstyle="round,pad=0.02,rounding_size=0.15",fc="#F8FAFC",ec="#DDE6EE"))
        ax.text(x+0.25,5.65,sym,fontsize=11,weight="bold",color=NAVY)
        ax.text(x+0.25,5.15,price,fontsize=16,weight="bold",color=NAVY)
        ax.text(x+2.6,5.15,chg,fontsize=9.5,color=col,ha="right")
        ax.text(x+0.25,4.78,"latest close",fontsize=7.8,color=GREY)
    ax.add_patch(FancyBboxPatch((1.0,1.25),8.3,2.85,boxstyle="round,pad=0.02,rounding_size=0.15",fc="#F8FAFC",ec="#DDE6EE"))
    ax.text(1.3,3.75,"AAPL · last month",fontsize=11,weight="bold",color=NAVY)
    ax.plot(np.linspace(1.4,8.9,30),np.linspace(2.0,3.2,30)+np.sin(np.linspace(0,9,30))*0.12,color=BLUE,lw=2.3)
    ax.fill_between(np.linspace(1.4,8.9,30),1.6,np.linspace(2.0,3.2,30)+np.sin(np.linspace(0,9,30))*0.12,color=SKY,alpha=0.7)
    ax.add_patch(FancyBboxPatch((9.7,1.25),4.55,2.85,boxstyle="round,pad=0.02,rounding_size=0.15",fc="#F8FAFC",ec="#DDE6EE"))
    ax.text(9.95,3.75,"Head office",fontsize=11,weight="bold",color=NAVY)
    ax.text(9.95,3.3,"One Apple Park Way\nCupertino, CA 95014",fontsize=9,color=GREY)
    ax.plot([11.95],[2.25],marker="o",markersize=18,color=CORAL)
    ax.text(12.3,2.25,"map preview",fontsize=8.5,color=GREY,va="center")
    ax.text(0.6,0.22,"DjangoFinSim — the finished dashboard",fontsize=8,color="#7B8794")
    fig.savefig(OUT/"fig14_dashboard.png",bbox_inches="tight",pad_inches=0.1)
    plt.close(fig)

# ---------------------------------------------------------------- locale pipeline
def fig_locale_pipeline():
    fig, ax = canvas(15, 9.0, "Section 5: the locale request pipeline",
                     "The URL chooses a language, the user profile chooses a region and time zone, and one formatting layer speaks both.")
    box(ax, 0.7, 5.6, 2.9, 1.5, "Request", "/it/stocks/AAPL/\nAccept-Language: it", fc=SKY, ec=BLUE, fs=11.5, bfs=8.8)
    box(ax, 4.15, 5.6, 3.3, 1.5, "LocaleMiddleware", "URL prefix → active language\ncookie / header fallback", fc="#E5F2EF", ec=GREEN, fs=11.5, bfs=8.6)
    box(ax, 8.0, 5.6, 3.1, 1.5, "Translation catalogue", "gettext / ngettext\nItalian .po → .mo", fc="#FBF1DE", ec=GOLD, fs=11.5, bfs=8.6)
    box(ax, 11.65, 5.6, 2.7, 1.5, "Translated UI", "navigation, labels,\nvalidation messages", fc="#E9E4F4", ec="#6D5AA8", fs=11.5, bfs=8.6)
    for x in [3.62, 7.48, 11.13]:
        arrow(ax, x, 6.35, x+0.48, 6.35, color=BLUE)
    box(ax, 0.7, 2.75, 3.6, 1.45, "User locale profile", "region: EU\ntime zone: Europe/Malta", fc="#FBE7E1", ec=CORAL, fs=11.5, bfs=8.8)
    box(ax, 4.8, 2.75, 3.5, 1.45, "Region → currency", "US → USD / EU → EUR\nUK → GBP", fc="#FBF1DE", ec=GOLD, fs=11.5, bfs=8.8)
    box(ax, 8.75, 2.75, 3.1, 1.45, "Formatting layer", "number_format()\ndate_format() + ZoneInfo", fc="#E5F2EF", ec=GREEN, fs=11.5, bfs=8.6)
    box(ax, 12.2, 2.75, 2.15, 1.45, "Response", "HTML or JSON\n1.234,56 €", fc=SKY, ec=BLUE, fs=11.5, bfs=8.8)
    arrow(ax, 4.32, 3.47, 4.76, 3.47, color=CORAL)
    arrow(ax, 8.32, 3.47, 8.72, 3.47, color=CORAL)
    arrow(ax, 11.87, 3.47, 12.17, 3.47, color=CORAL)
    arrow(ax, 11.1, 5.55, 10.2, 4.24, color=GREY, ls="--")
    ax.text(7.4, 1.75, "One stored USD price  →  one locale-aware representation  →  no duplicated business logic.",
            ha="center", fontsize=9.5, color=GREY)
    footnote(ax, 15, "Locale pipeline")
    fig.savefig(OUT/"fig15_locale_pipeline.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

# ---------------------------------------------------------------- region matrix
def fig_region_matrix():
    fig, ax = canvas(14.5, 8.4, "One price, three regional presentations",
                     "The stored price is USD. Region selects currency; language selects separators, symbol placement and translated labels.")
    box(ax, 0.7, 3.25, 2.8, 1.8, "Stored fact", "100.00 USD\n7 Dec 2026 16:00 UTC", fc="#F3F7FA", ec=BLUE, fs=11.5, bfs=8.8)
    cards = [
        (5.35, "United States", "USD $", "$100.00", "12/07/2026 11:00 AM", SKY, BLUE),
        (3.35, "European Union", "EUR €", "92,00 €", "07/12/2026 17:00", "#E5F2EF", GREEN),
        (1.35, "United Kingdom", "GBP £", "£79.00", "07/12/2026 16:00", "#FBF1DE", GOLD),
    ]
    for y, title, cur, amount, date, fc, ec in cards:
        box(ax, 4.6, y, 4.2, 1.45, "", "", fc=fc, ec=ec)
        ax.text(4.85, y+0.72, title, fontsize=11.5, weight="bold", color=NAVY, va="center")
        ax.text(7.3, y+0.78, cur, fontsize=8.5, color=GREY, ha="right")
        ax.text(8.5, y+0.78, amount, fontsize=14, weight="bold", color=NAVY, ha="right")
        ax.text(4.85, y+0.32, date, fontsize=8.5, color=GREY, va="center")
        arrow(ax, 3.53, 4.15, 4.56, y+0.72, color=ec, lw=1.3, rad=-0.06)
    ax.text(7.55, 0.85, "Currency comes from the region. Number and date formats come from the active language.",
            ha="center", fontsize=9.0, color=GREY)
    ax.text(11.35, 6.05, "The rates are illustrative,\nlabelled in code, and easy\nto replace with a real provider.",
            fontsize=8.8, color=NAVY, va="top")
    footnote(ax, 14.5, "Region matrix")
    fig.savefig(OUT/"fig16_region_matrix.png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

if __name__ == "__main__":
    for fn in [fig_roadmap, fig_http_cycle, fig_no_cache, fig_session, fig_api_layers, fig_erd,
               fig_pipeline, fig_auth, fig_locale_pipeline, fig_region_matrix,
               fig_chart, fig_email, fig_map, fig_deploy, fig_tls, fig_age, fig_ui]:
        print("drawing", fn.__name__)
        fn()
    print("done:", len(list(OUT.glob("*.png"))), "images")
