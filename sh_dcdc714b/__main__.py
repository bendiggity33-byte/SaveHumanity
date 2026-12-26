"""python -m sh_dcdc714b — CLI entry."""
import sys

from . import cli

if __name__ == "__main__":
    sys.exit(cli.main(sys.argv[1:]))
