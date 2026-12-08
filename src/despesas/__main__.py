"""Run the expense-management command-line interface."""

import sys

from .cli import main


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
