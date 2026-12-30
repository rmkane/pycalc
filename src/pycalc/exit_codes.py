"""Exit statuses for the command line."""

from enum import IntEnum


class ExitCode(IntEnum):
    """Process statuses shared by the CLI and interactive sessions."""

    SUCCESS = 0
    ERROR = 1
    USAGE = 2  # argparse raises SystemExit with this status for invalid arguments.
    INTERRUPTED = 130
