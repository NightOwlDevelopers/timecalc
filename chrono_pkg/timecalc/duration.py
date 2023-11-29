"""ISO 8601 duration parsing and arithmetic for timecalc."""

import re
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Optional

from timecalc.errors import DurationError


# Regex for ISO 8601 duration: P[nY][nM][nW][nD][T[nH][nM][nS]]
_ISO_DURATION_RE = re.compile(
    r"^P"
    r"(?:(\d+)Y)?"
    r"(?:(\d+)M)?"
    r"(?:(\d+)W)?"
    r"(?:(\d+)D)?"
    r"(?:T"
    r"(?:(\d+)H)?"
    r"(?:(\d+)M)?"
    r"(?:(\d+(?:\.\d+)?)S)?"
    r")?$",
    re.IGNORECASE,
)

# Loose regex for human-readable durations like "2 hours 30 minutes"
_HUMAN_UNIT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(years?|months?|weeks?|days?|hours?|minutes?|mins?|seconds?|secs?|microseconds?|usecs?)",
    re.IGNORECASE,
)


@dataclass
class Duration:
    """Structured representation of a span of time.

    Stores each calendar and clock component separately so that
    month/year arithmetic can be handled distinctly from seconds-based math.
    """

    years: int = 0
    months: int = 0
    weeks: int = 0
    days: int = 0
    hours: int = 0
    minutes: int = 0
    seconds: float = 0.0
    microseconds: int = 0

    def total_seconds(self) -> float:
        """Return an approximate total in seconds.

        Year and month components are approximated (365.25 days/year, 30.44 days/month).
        """
        return (
            self.years * 365.25 * 86400
            + self.months * 30.4375 * 86400
            + self.weeks * 7 * 86400
            + self.days * 86400
            + self.hours * 3600
            + self.minutes * 60
            + self.seconds
            + self.microseconds / 1_000_000
        )

    def to_timedelta(self) -> timedelta:
        """Convert to a timedelta (year/month components approximated)."""
        total_secs = self.total_seconds()
        return timedelta(seconds=total_secs)

    def __add__(self, other: "Duration") -> "Duration":
        return Duration(
            years=self.years + other.years,
            months=self.months + other.months,
            weeks=self.weeks + other.weeks,
            days=self.days + other.days,
            hours=self.hours + other.hours,
            minutes=self.minutes + other.minutes,
            seconds=self.seconds + other.seconds,
            microseconds=self.microseconds + other.microseconds,
        )

    def __sub__(self, other: "Duration") -> "Duration":
        return Duration(
            years=self.years - other.years,
            months=self.months - other.months,
            weeks=self.weeks - other.weeks,
            days=self.days - other.days,
            hours=self.hours - other.hours,
            minutes=self.minutes - other.minutes,
            seconds=self.seconds - other.seconds,
            microseconds=self.microseconds - other.microseconds,
        )

    def __neg__(self) -> "Duration":
        return Duration(
            years=-self.years,
            months=-self.months,
            weeks=-self.weeks,
            days=-self.days,
            hours=-self.hours,
            minutes=-self.minutes,
            seconds=-self.seconds,
            microseconds=-self.microseconds,
        )

    def to_iso(self) -> str:
        """Serialize back to an ISO 8601 duration string."""
        parts = ["P"]
        if self.years:
            parts.append(f"{self.years}Y")
        if self.months:
            parts.append(f"{self.months}M")
        if self.weeks:
            parts.append(f"{self.weeks}W")
        if self.days:
            parts.append(f"{self.days}D")
        time_parts: list = []
        if self.hours:
            time_parts.append(f"{self.hours}H")
        if self.minutes:
            time_parts.append(f"{self.minutes}M")
        if self.seconds or self.microseconds:
            sec_val = self.seconds + self.microseconds / 1_000_000
            time_parts.append(f"{sec_val:g}S")
        if time_parts:
            parts.append("T")
            parts.extend(time_parts)
        if len(parts) == 1:
            parts.append("0D")
        return "".join(parts)


def parse_duration(s: str) -> Duration:
    """Parse an ISO 8601 duration string like 'P1Y2M3DT4H5M6S'."""
    s = s.strip()
    m = _ISO_DURATION_RE.match(s)
    if not m:
        raise DurationError("Invalid ISO 8601 duration", raw=s)
    years, months, weeks, days, hours, minutes, seconds_str = m.groups()

    def _int(v: Optional[str]) -> int:
        return int(v) if v else 0

    sec_float = float(seconds_str) if seconds_str else 0.0
    whole_sec = int(sec_float)
    microseconds = round((sec_float - whole_sec) * 1_000_000)

    return Duration(
        years=_int(years),
        months=_int(months),
        weeks=_int(weeks),
        days=_int(days),
        hours=_int(hours),
        minutes=_int(minutes),
        seconds=whole_sec,
        microseconds=microseconds,
    )


def parse_human(s: str) -> Duration:
    """Parse a human-readable duration like '2 hours 30 minutes 15 seconds'."""
    s = s.strip()
    if not s:
        raise DurationError("Empty duration string", raw=s)

    d = Duration()
    for m in _HUMAN_UNIT_RE.finditer(s):
        value_str, unit = m.group(1), m.group(2).lower().rstrip("s")
        value = float(value_str)
        if unit in ("year",):
            d.years += int(value)
        elif unit in ("month",):
            d.months += int(value)
        elif unit in ("week",):
            d.weeks += int(value)
        elif unit in ("day",):
            d.days += int(value)
        elif unit in ("hour",):
            d.hours += int(value)
        elif unit in ("minute", "min"):
            d.minutes += int(value)
        elif unit in ("second", "sec"):
            whole = int(value)
            d.seconds += whole
            d.microseconds += round((value - whole) * 1_000_000)
        elif unit in ("microsecond", "usec"):
            d.microseconds += int(value)
    return d
