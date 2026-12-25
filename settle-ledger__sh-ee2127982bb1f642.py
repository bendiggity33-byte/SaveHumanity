# SH-UID:unique_id('settle-ledger.py')
"""Root runner: python settle-ledger__sh-ee2127982bb1f642.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sh8c4f2a9e1b7d6c.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["settle", *sys.argv[1:]]))
