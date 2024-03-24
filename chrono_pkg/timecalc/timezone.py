"""Timezone offset handling utilities for timecalc."""

import re
from datetime import datetime, timedelta, timezone, tzinfo
from typing import Optional

from timecalc.errors import InvalidTimezoneError


# Matches offset strings like +05:30, -07:00, +00:00, Z
_OFFSET_RE = re.compile(
    r"^(?P<sign>[+-])(?P<hours>\d{1,2})(?::(?P<minutes>\d{2}))?$"
)


def parse_offset(s: str) -> timedelta:
    """Parse a UTC offset string (e.g. '+05:30', '-07:00') into a timedelta.

    'Z' and '' are treated as UTC (+00:00).
    """
    s = s.strip()
    if s in ("Z", "", "UTC", "utc"):
        return timedelta(0)

    m = _OFFSET_RE.match(s)
    if not m:
        raise InvalidTimezoneError(s)

    sign = 1 if m.group("sign") == "+" else -1
    hours = int(m.group("hours"))
    minutes = int(m.group("minutes") or 0)

    if hours > 23 or minutes > 59:
        raise InvalidTimezoneError(s)

    return timedelta(hours=sign * hours, minutes=sign * minutes)


def format_offset(td: timedelta) -> str:
    """Format a timedelta offset as '+HH:MM' or '-HH:MM'.

    Returns '+00:00' for zero.
    """
    total_seconds = int(td.total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    total_seconds = abs(total_seconds)
    hours, remainder = divmod(total_seconds, 3600)
    minutes = remainder // 60
    return f"{sign}{hours:02d}:{minutes:02d}"


def local_offset() -> timedelta:
    """Return the local system UTC offset as a timedelta."""
    now = datetime.now(timezone.utc).astimezone()
    tz_info = now.tzinfo
    if tz_info is None:
        return timedelta(0)
    offset = tz_info.utcoffset(now)
    return offset if offset is not None else timedelta(0)


class FixedOffset(tzinfo):
    """A tzinfo subclass representing a fixed UTC offset."""

    def __init__(self, offset: timedelta, name: Optional[str] = None) -> None:
        self._offset = offset
        self._name = name or format_offset(offset)

    def utcoffset(self, dt: Optional[datetime]) -> timedelta:
        return self._offset

    def tzname(self, dt: Optional[datetime]) -> str:
        return self._name

    def dst(self, dt: Optional[datetime]) -> timedelta:
        return timedelta(0)

    def __repr__(self) -> str:
        return f"FixedOffset({self._name!r})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, FixedOffset):
            return self._offset == other._offset
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._offset)


def make_fixed_tz(offset_str: str) -> FixedOffset:
    """Create a FixedOffset tzinfo from an offset string like '+05:30'."""
    td = parse_offset(offset_str)
    return FixedOffset(td, offset_str)


def normalize_to_utc(dt: datetime, offset: timedelta) -> datetime:
    """Shift dt (treated as having the given offset) to UTC.

    Returns a UTC-aware datetime.
    """
    tz = FixedOffset(offset)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    utc_dt = dt.astimezone(timezone.utc)
    return utc_dt


def convert_timezone(dt: datetime, target_offset: timedelta) -> datetime:
    """Convert an aware datetime to a different fixed UTC offset."""
    if dt.tzinfo is None:
        raise InvalidTimezoneError("datetime is timezone-naive; cannot convert")
    target_tz = FixedOffset(target_offset)
    return dt.astimezone(target_tz)


def aware_from_naive(dt: datetime, offset_str: str) -> datetime:
    """Attach a fixed offset timezone to a naive datetime."""
    if dt.tzinfo is not None:
        raise InvalidTimezoneError("datetime is already timezone-aware")
    tz = make_fixed_tz(offset_str)
    return dt.replace(tzinfo=tz)
