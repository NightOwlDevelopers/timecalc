"""Output format registry and formatters for timecalc datetime results."""

import abc
from datetime import datetime
from typing import Dict, Type

from timecalc.errors import FormatError


class TimeFormatter(abc.ABC):
    """Abstract base class for datetime formatters."""

    @abc.abstractmethod
    def format(self, dt: datetime) -> str:
        """Format dt and return a string representation."""
        ...

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Return the short name used to select this formatter."""
        ...


class IsoFormatter(TimeFormatter):
    """Formats a datetime as an ISO 8601 string with microsecond precision.

    Omits the fractional-seconds component when microseconds is 0, matching
    the behaviour of Python's datetime.isoformat().
    """

    @property
    def name(self) -> str:
        return "iso"

    def format(self, dt: datetime) -> str:
        return dt.isoformat()


class UnixFormatter(TimeFormatter):
    """Formats a datetime as a Unix epoch timestamp (float seconds since 1970-01-01T00:00:00Z).

    Always emits at least one decimal place so the output is unambiguous.
    """

    @property
    def name(self) -> str:
        return "epoch"

    def format(self, dt: datetime) -> str:
        ts = dt.timestamp()
        s = str(ts)
        if "." not in s:
            s += ".0"
        return s


class HumanFormatter(TimeFormatter):
    """Formats a datetime as a human-readable string like '2024-01-15 14:30:00 UTC'."""

    @property
    def name(self) -> str:
        return "human"

    def format(self, dt: datetime) -> str:
        if dt.tzinfo is not None:
            tz_label = dt.strftime("%Z") or dt.strftime("%z")
        else:
            tz_label = "local"
        return dt.strftime("%Y-%m-%d %H:%M:%S") + f" {tz_label}"


class RfcFormatter(TimeFormatter):
    """Formats a datetime as an RFC 2822 / RFC 5322 email-date string."""

    @property
    def name(self) -> str:
        return "rfc2822"

    def format(self, dt: datetime) -> str:
        return dt.strftime("%a, %d %b %Y %H:%M:%S %z").strip()


class DateOnlyFormatter(TimeFormatter):
    """Formats a datetime as a plain date string (YYYY-MM-DD)."""

    @property
    def name(self) -> str:
        return "date"

    def format(self, dt: datetime) -> str:
        return dt.strftime("%Y-%m-%d")


class TimeOnlyFormatter(TimeFormatter):
    """Formats a datetime as a plain time string (HH:MM:SS[.ffffff])."""

    @property
    def name(self) -> str:
        return "time"

    def format(self, dt: datetime) -> str:
        if dt.microsecond:
            return dt.strftime("%H:%M:%S.%f")
        return dt.strftime("%H:%M:%S")


# Registry of all built-in formatters
FORMAT_STYLES: Dict[str, TimeFormatter] = {
    f.name: f
    for f in [
        IsoFormatter(),
        UnixFormatter(),
        HumanFormatter(),
        RfcFormatter(),
        DateOnlyFormatter(),
        TimeOnlyFormatter(),
    ]
}


def format_datetime(dt: datetime, style: str) -> str:
    """Format dt using the named style.

    Raises FormatError for unknown style names.
    """
    formatter = FORMAT_STYLES.get(style)
    if formatter is None:
        raise FormatError(style)
    return formatter.format(dt)


def register_formatter(formatter: TimeFormatter) -> None:
    """Register a custom TimeFormatter under its .name key."""
    FORMAT_STYLES[formatter.name] = formatter


def list_formats() -> list:
    """Return sorted list of registered format style names."""
    return sorted(FORMAT_STYLES.keys())
