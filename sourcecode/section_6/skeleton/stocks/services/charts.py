"""Section 5 scaffold: implement server-side price charts here.

TODO (challenge):
1. Select Matplotlib's non-interactive ``Agg`` backend *before* importing
   pyplot/backends.
2. Build a Figure and plot the supplied snapshots with a date-aware x-axis.
3. Add a title, axis labels, a grid, and handle an empty snapshot list.
4. Render the figure into a ``BytesIO`` buffer and return it.
5. Never write a chart file to disk; the view sends the buffer's bytes.

The period helpers below are provided so the page can already switch ranges.
"""

from datetime import datetime, timedelta
from io import BytesIO

from django.utils import timezone


DEFAULT_PERIOD = "1m"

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


def render_price_chart(
    symbol: str, snapshots, period: str = DEFAULT_PERIOD
) -> BytesIO:
    """TODO: render a PNG chart and return a seeked ``BytesIO`` buffer.

    ``snapshots`` is an iterable of PriceSnapshot-like objects with
    ``observed_at`` and ``price`` attributes.  Raise ``NotImplementedError``
    until you have implemented the challenge.
    """

    raise NotImplementedError(
        "Chart generation is the Section 5 challenge. "
        "Implement render_price_chart in stocks/services/charts.py."
    )
