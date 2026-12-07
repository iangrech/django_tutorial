"""Server-side PNG chart generation using Matplotlib's headless Agg backend."""

from datetime import datetime, timedelta
from io import BytesIO
import os
import tempfile

# Matplotlib needs a writable cache directory.  Set it before importing
# Matplotlib so a read-only home directory does not break chart rendering.
os.environ.setdefault(
    "MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "stock_tracker_matplotlib")
)

import matplotlib

matplotlib.use("Agg")  # Must be selected before importing any pyplot/backends.

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.dates import AutoDateLocator, DateFormatter
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter
from django.utils import timezone


DEFAULT_PERIOD = "1m"

# The keys are used in the URL query string (?period=...) and in the page
# controls.  Keeping labels here means views and templates stay in sync.
PERIODS = {
    "1d": {"label": "Last day", "days": 1, "date_format": "%H:%M"},
    "1w": {"label": "Last week", "days": 7, "date_format": "%a %d %b"},
    "1m": {"label": "Last month", "days": 30, "date_format": "%d %b"},
    "1y": {"label": "Last year", "days": 365, "date_format": "%b %Y"},
}

PERIOD_ORDER = ["1d", "1w", "1m", "1y"]


def normalise_period(value: str | None) -> str:
    """Return a supported period key, defaulting to one month."""

    return value if value in PERIODS else DEFAULT_PERIOD


def period_start(period: str, now: datetime | None = None) -> datetime:
    """Return the inclusive start of the selected chart range."""

    reference = now or timezone.now()
    return reference - timedelta(days=PERIODS[normalise_period(period)]["days"])


def period_choices(selected: str) -> list[dict]:
    """Template-friendly list of period button data."""

    selected = normalise_period(selected)
    return [
        {
            "key": key,
            "label": PERIODS[key]["label"],
            "selected": key == selected,
        }
        for key in PERIOD_ORDER
    ]


def _apply_axes_style(ax, symbol: str, period: str, point_count: int) -> None:
    period_label = PERIODS[period]["label"]
    ax.set_title(
        f"{symbol.upper()} price - {period_label}",
        loc="left",
        fontsize=15,
        fontweight="bold",
        color="#102a43",
        pad=14,
    )
    ax.set_xlabel("Date", fontsize=9, color="#52606d")
    ax.set_ylabel("Price (USD)", fontsize=9, color="#52606d")
    ax.grid(True, axis="y", color="#d9e2ec", linewidth=0.8, alpha=0.85)
    ax.grid(True, axis="x", color="#eef2f7", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", colors="#627d98", labelsize=8)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color("#cbd2d9")
    ax.spines["bottom"].set_color("#cbd2d9")
    ax.text(
        1.0,
        1.02,
        f"{point_count} data point{'s' if point_count != 1 else ''}",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=8,
        color="#829ab1",
    )


def _empty_chart(symbol: str, period: str) -> BytesIO:
    """Return a friendly placeholder PNG rather than a broken image tag."""

    figure = Figure(figsize=(9, 4.2), dpi=110, facecolor="#ffffff")
    canvas = FigureCanvasAgg(figure)
    ax = figure.add_subplot(111)
    ax.axis("off")
    ax.text(
        0.5,
        0.58,
        f"No price data for {symbol.upper()} yet",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#334e68",
        transform=ax.transAxes,
    )
    ax.text(
        0.5,
        0.44,
        "Run: python manage.py seed_demo_data",
        ha="center",
        va="center",
        fontsize=10,
        color="#829ab1",
        family="monospace",
        transform=ax.transAxes,
    )
    figure.tight_layout()
    buffer = BytesIO()
    canvas.print_png(buffer)
    buffer.seek(0)
    return buffer


def render_price_chart(
    symbol: str, snapshots, period: str = DEFAULT_PERIOD
) -> BytesIO:
    """Draw price history into an in-memory PNG.

    ``snapshots`` can be any iterable of objects with ``observed_at`` and
    ``price`` attributes (normally :class:`stocks.models.PriceSnapshot`).
    No files are written to disk.
    """

    period = normalise_period(period)
    rows = sorted(
        (
            (snapshot.observed_at, float(snapshot.price))
            for snapshot in snapshots
        ),
        key=lambda row: row[0],
    )
    if not rows:
        return _empty_chart(symbol, period)

    # Matplotlib works happily with naive datetimes, and using local time makes
    # the axis labels intuitive for the viewer.
    times = [
        timezone.localtime(observed_at).replace(tzinfo=None)
        if timezone.is_aware(observed_at)
        else observed_at
        for observed_at, _ in rows
    ]
    prices = [price for _, price in rows]

    figure = Figure(figsize=(9, 4.2), dpi=110, facecolor="#ffffff")
    canvas = FigureCanvasAgg(figure)
    ax = figure.add_subplot(111)

    ax.plot(
        times,
        prices,
        color="#2563eb",
        linewidth=2,
        marker="o" if len(rows) <= 24 else None,
        markersize=3.5,
    )
    ax.fill_between(times, prices, min(prices), color="#2563eb", alpha=0.08)

    locator = AutoDateLocator(minticks=3, maxticks=7)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(
        DateFormatter(PERIODS[period]["date_format"])
    )
    ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.2f}"))

    _apply_axes_style(ax, symbol, period, len(rows))
    figure.autofmt_xdate(rotation=0, ha="center")
    figure.tight_layout()

    buffer = BytesIO()
    canvas.print_png(buffer)
    buffer.seek(0)
    return buffer
