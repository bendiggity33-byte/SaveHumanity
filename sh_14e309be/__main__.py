"""python -m sh_14e309be — CLI entry."""
import sys

from . import cli

if __name__ == "__main__":
    sys.exit(cli.main(sys.argv[1:]))
