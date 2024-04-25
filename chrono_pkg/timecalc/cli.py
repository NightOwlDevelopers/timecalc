"""Entry point for the timecalc command-line tool."""

import sys
from datetime import timedelta

from timecalc.errors import TimeCalcError, ParseError, InvalidTimezoneError, FormatError
from timecalc.cli_parser import parse_args
from timecalc.calculator import parse_and_shift
from timecalc.formatter import format_datetime, list_formats, FORMAT_STYLES
from timecalc.utils import format_output


def _read_stdin() -> str:
    """Read a stripped timestamp string from stdin."""
    try:
        return sys.stdin.read().strip()
    except Exception as exc:
        raise TimeCalcError(f"Failed to read from stdin: {exc}") from exc


def _apply_duration(dt, duration_str: str, subtract: bool = False):
    """Parse duration_str and add (or subtract) it from dt."""
    from timecalc.duration import parse_duration
    from timecalc.calendar_utils import add_months, add_years
    dur = parse_duration(duration_str)

    # Apply calendar-sensitive components first
    if dur.years:
        dt = add_years(dt, -dur.years if subtract else dur.years)
    if dur.months:
        dt = add_months(dt, -dur.months if subtract else dur.months)

    # Then apply timedelta-compatible components
    delta = dur.to_timedelta()
    # Subtract years/months approximation that was already applied
    from timecalc.duration import Duration
    fixed = Duration(
        weeks=dur.weeks,
        days=dur.days,
        hours=dur.hours,
        minutes=dur.minutes,
        seconds=dur.seconds,
        microseconds=dur.microseconds,
    )
    delta = fixed.to_timedelta()
    dt = dt - delta if subtract else dt + delta
    return dt


def _compute_diff(ts1: str, ts2: str, offset_hours: float) -> str:
    """Return the signed difference between two timestamps as an ISO duration."""
    from timecalc.parser import parse_iso
    from timecalc.duration import Duration

    dt1 = parse_iso(ts1)
    dt2 = parse_iso(ts2)
    td = dt2 - dt1
    total_secs = td.total_seconds()
    sign = "-" if total_secs < 0 else ""
    total_secs = abs(total_secs)
    days = int(total_secs // 86400)
    rem = total_secs - days * 86400
    hours = int(rem // 3600)
    rem -= hours * 3600
    minutes = int(rem // 60)
    seconds = rem - minutes * 60
    whole_sec = int(seconds)
    microseconds = round((seconds - whole_sec) * 1_000_000)
    dur = Duration(days=days, hours=hours, minutes=minutes, seconds=whole_sec, microseconds=microseconds)
    return sign + dur.to_iso()


def _convert_timezone(dt, target_offset_str: str):
    """Convert dt to the timezone described by target_offset_str."""
    from timecalc.timezone import parse_offset, convert_timezone
    try:
        td = parse_offset(target_offset_str)
    except InvalidTimezoneError as exc:
        raise TimeCalcError(str(exc)) from exc
    return convert_timezone(dt, td)


def main() -> None:
    """Main entry point for timecalc."""
    # Fast-path: list-formats subcommand (before argparse)
    argv = sys.argv[1:]
    if argv and argv[0] == "list-formats":
        for name in list_formats():
            sys.stdout.write(name + "\n")
        sys.exit(0)

    try:
        args = parse_args()
    except SystemExit:
        raise

    # Resolve input timestamp
    if args.timestamp is not None:
        input_ts = args.timestamp
    else:
        input_ts = _read_stdin()

    try:
        # diff subcommand: compute interval between two timestamps
        if args.diff_timestamp is not None:
            result = _compute_diff(input_ts, args.diff_timestamp, args.offset)
            sys.stdout.write(format_output(result))
            sys.exit(0)

        # Standard shift
        shifted_dt = parse_and_shift(input_ts, args.offset)

        # Optional duration add/subtract
        if args.add_duration:
            shifted_dt = _apply_duration(shifted_dt, args.add_duration, subtract=False)
        if args.sub_duration:
            shifted_dt = _apply_duration(shifted_dt, args.sub_duration, subtract=True)

        # Optional timezone conversion
        if args.convert_tz:
            shifted_dt = _convert_timezone(shifted_dt, args.convert_tz)

        # Format output
        formatted = format_datetime(shifted_dt, args.format)
        sys.stdout.write(format_output(formatted))
        sys.exit(0)

    except TimeCalcError as exc:
        sys.stderr.write(f"timecalc: error: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        sys.stderr.write(f"timecalc: error: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
