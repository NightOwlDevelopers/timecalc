"""Calendar arithmetic helpers for timecalc."""

import calendar
from datetime import datetime, date, timedelta
from typing import Union

from timecalc.errors import TimeCalcError, OverflowError as TcOverflowError


_DAYS_IN_MONTH = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap_year(year: int) -> bool:
    """Return True if year is a leap year (Gregorian calendar)."""
    return calendar.isleap(year)


def days_in_month(year: int, month: int) -> int:
    """Return the number of days in the given month of year."""
    if month < 1 or month > 12:
        raise TimeCalcError(f"Invalid month: {month}")
    return calendar.monthrange(year, month)[1]


def day_of_year(d: Union[date, datetime]) -> int:
    """Return the 1-based day-of-year for date d (1–366)."""
    if isinstance(d, datetime):
        d = d.date()
    return d.timetuple().tm_yday


def week_number(d: Union[date, datetime], first_weekday: int = 0) -> int:
    """Return the ISO week number (1-53) for date d.

    first_weekday is ignored; ISO weeks always start on Monday.
    """
    if isinstance(d, datetime):
        d = d.date()
    return d.isocalendar()[1]


def add_months(dt: datetime, n: int) -> datetime:
    """Add n months to dt, clamping the day to the last day of the target month.

    Examples::

        add_months(datetime(2024, 1, 31), 1)  -> datetime(2024, 2, 29) (leap year)
        add_months(datetime(2024, 3, 31), -1) -> datetime(2024, 2, 29)
    """
    month = dt.month - 1 + n
    year = dt.year + month // 12
    month = month % 12 + 1

    max_day = days_in_month(year, month)
    day = min(dt.day, max_day)

    try:
        return dt.replace(year=year, month=month, day=day)
    except ValueError as exc:
        raise TcOverflowError(f"add_months overflow: {exc}") from exc


def add_years(dt: datetime, n: int) -> datetime:
    """Add n years to dt, clamping Feb 29 to Feb 28 in non-leap years."""
    target_year = dt.year + n
    max_day = days_in_month(target_year, dt.month)
    day = min(dt.day, max_day)
    try:
        return dt.replace(year=target_year, day=day)
    except ValueError as exc:
        raise TcOverflowError(f"add_years overflow: {exc}") from exc


def start_of_week(d: Union[date, datetime]) -> date:
    """Return the Monday that starts the ISO week containing d."""
    if isinstance(d, datetime):
        d = d.date()
    return d - timedelta(days=d.weekday())


def end_of_week(d: Union[date, datetime]) -> date:
    """Return the Sunday that ends the ISO week containing d."""
    return start_of_week(d) + timedelta(days=6)


def start_of_month(dt: datetime) -> datetime:
    """Return a datetime at the first day of the same month as dt."""
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def end_of_month(dt: datetime) -> datetime:
    """Return a datetime at the last moment of the same month as dt."""
    last_day = days_in_month(dt.year, dt.month)
    return dt.replace(day=last_day, hour=23, minute=59, second=59, microsecond=999999)


def diff_in_days(a: Union[date, datetime], b: Union[date, datetime]) -> int:
    """Return the signed number of days from a to b (b - a)."""
    if isinstance(a, datetime):
        a = a.date()
    if isinstance(b, datetime):
        b = b.date()
    return (b - a).days


def diff_in_months(a: datetime, b: datetime) -> int:
    """Return the approximate number of complete calendar months from a to b."""
    return (b.year - a.year) * 12 + (b.month - a.month)


def quarter_of_year(d: Union[date, datetime]) -> int:
    """Return the quarter (1–4) that d falls in."""
    if isinstance(d, datetime):
        d = d.date()
    return (d.month - 1) // 3 + 1
