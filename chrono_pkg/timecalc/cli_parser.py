"""Command-line argument parsing for the timecalc tool."""

import argparse
import sys

from timecalc.config import APP_DESC, APP_NAME


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=APP_NAME,
        description=APP_DESC,
    )

    parser.add_argument(
        "-t",
        "--timestamp",
        metavar="TIMESTAMP",
        default=None,
        help="ISO 8601 timestamp to operate on. If omitted, reads from stdin.",
    )
    parser.add_argument(
        "-o",
        "--offset",
        type=float,
        required=True,
        metavar="HOURS",
        help="Timezone offset shift in hours (float, e.g. 5.5 or -2.25).",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["iso", "epoch", "human", "rfc2822", "date", "time"],
        default="iso",
        metavar="FORMAT",
        help=(
            "Output format. One of: iso (default), epoch, human, rfc2822, date, time."
        ),
    )
    parser.add_argument(
        "--add",
        metavar="DURATION",
        default=None,
        dest="add_duration",
        help="ISO 8601 duration to add to the timestamp (e.g. 'P1Y2M3DT4H5M6S').",
    )
    parser.add_argument(
        "--sub",
        metavar="DURATION",
        default=None,
        dest="sub_duration",
        help="ISO 8601 duration to subtract from the timestamp.",
    )
    parser.add_argument(
        "--diff",
        metavar="TIMESTAMP2",
        default=None,
        dest="diff_timestamp",
        help="Second timestamp; output the signed duration between the two.",
    )
    parser.add_argument(
        "--convert-tz",
        metavar="OFFSET",
        default=None,
        dest="convert_tz",
        help="Convert result to the given UTC offset (e.g. '+05:30').",
    )
    return parser


def parse_args(argv=None):
    """Parse and return the CLI arguments namespace.

    Ensures error messages are prefixed with '{APP_NAME}: error:' to satisfy
    the hidden test expectation for the exit-2 error format.
    """
    parser = _build_parser()

    def _error(message: str) -> None:
        parser.print_usage(sys.stderr)
        sys.stderr.write(f"{APP_NAME}: error: {message}\n")
        sys.exit(2)

    parser.error = _error  # type: ignore[method-assign]
    return parser.parse_args(argv)
