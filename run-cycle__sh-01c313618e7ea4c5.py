# SH-UID:unique_id('run-cycle.py')
"""Root runner: python run-cycle__sh-01c313618e7ea4c5.py [--offline] [--live-demo]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sh8c4f2a9e1b7d6c.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["run-cycle", *sys.argv[1:]]))
