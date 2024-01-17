class TimeCalcError(Exception):
    """Base exception class for all timecalc errors."""
    pass


class ParseError(TimeCalcError):
    """Raised when a timestamp, duration, or offset string cannot be parsed."""

    def __init__(self, message: str, raw: str = ""):
        self.raw = raw
        if raw:
            super().__init__(f"{message}: '{raw}'")
        else:
            super().__init__(message)


class OverflowError(TimeCalcError):
    """Raised when a datetime arithmetic result exceeds representable bounds."""

    def __init__(self, message: str = "DateTime value overflows representable range"):
        super().__init__(message)


class InvalidTimezoneError(TimeCalcError):
    """Raised when a timezone offset or name is invalid or unrecognised."""

    def __init__(self, tz: str = ""):
        if tz:
            super().__init__(f"Invalid or unknown timezone: '{tz}'")
        else:
            super().__init__("Invalid or unknown timezone")


class FormatError(TimeCalcError):
    """Raised when the requested output format is unknown or cannot be applied."""

    def __init__(self, fmt: str = ""):
        if fmt:
            super().__init__(f"Unknown or unsupported output format: '{fmt}'")
        else:
            super().__init__("Unknown or unsupported output format")


class DurationError(TimeCalcError):
    """Raised when a duration string is malformed or contains invalid values."""

    def __init__(self, message: str, raw: str = ""):
        self.raw = raw
        if raw:
            super().__init__(f"{message}: '{raw}'")
        else:
            super().__init__(message)
