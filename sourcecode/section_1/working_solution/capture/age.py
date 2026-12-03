"""Date-of-birth age helpers.

The tutorial deliberately avoids dateutil.  Instead we count whole calendar
months and clamp to the last valid day of a month.  For example, one month
after 31 January is 28/29 February, and one year after 29 February is 28
February in a non-leap year.
"""
from calendar import monthrange
from dataclasses import dataclass
from datetime import date

from django.utils import timezone


@dataclass(frozen=True)
class Age:
    """A completed age expressed as whole years and remainder months."""

    years: int
    months: int


def _add_months(value: date, months: int) -> date:
    """Return ``value`` shifted by whole calendar months, clamping the day."""
    month_index = value.year * 12 + (value.month - 1) + months
    year, zero_based_month = divmod(month_index, 12)
    month = zero_based_month + 1
    day = min(value.day, monthrange(year, month)[1])
    return date(year, month, day)


def completed_age(birth_date: date, on_date: date | None = None) -> Age:
    """Return exact completed years and months between two dates.

    A birthday is completed on its anniversary, and month ends are clamped:
    a person born on 31 January has completed one month on 28 February in a
    non-leap year.  Future birth dates are rejected because they cannot form a
    meaningful age.
    """
    on_date = on_date or timezone.localdate()
    if birth_date > on_date:
        raise ValueError("A birth date cannot be in the future.")

    # First count nominal month boundaries, then step back one month if the
    # anniversary date has not quite been reached (for example 15 May -> 14 Jun).
    total_months = (
        (on_date.year - birth_date.year) * 12
        + (on_date.month - birth_date.month)
    )
    if _add_months(birth_date, total_months) > on_date:
        total_months -= 1

    years, months = divmod(max(total_months, 0), 12)
    return Age(years=years, months=months)


def age_sentence(
    first_name: str,
    surname: str,
    country: str,
    birth_date: date,
    on_date: date | None = None,
) -> str:
    """Build the exact sentence displayed by both Section 1 challenges."""
    age = completed_age(birth_date, on_date)
    return (
        f"{first_name} {surname} from {country} is "
        f"{age.years} yrs and {age.months} months old."
    )
