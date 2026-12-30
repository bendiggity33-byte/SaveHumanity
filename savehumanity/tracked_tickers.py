"""Validation of the TRACKED_TICKERS repository variable for the live tracker.

Fail-closed: an empty/missing value yields zero tickers (the caller must then
skip the poll and report it), and any token that is not a plausible Kalshi
market ticker is rejected rather than forwarded to the API.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

# Kalshi market tickers are upper-case alphanumerics joined by '-' (e.g.
# KXNBAGAME-25DEC30LALBOS-LAL). Lower-case is tolerated and normalised.
_TICKER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,127}$")
MAX_TICKERS = 50


class TrackedTickersError(ValueError):
    pass


def parse_tracked_tickers(raw: str | None) -> list[str]:
    """Return de-duplicated, upper-cased tickers. Empty input -> []."""
    if raw is None or not raw.strip():
        return []
    tokens = re.split(r"[\s,]+", raw.strip())
    out: list[str] = []
    seen: set[str] = set()
    for tok in tokens:
        if not tok:
            continue
        if not _TICKER_RE.match(tok):
            raise TrackedTickersError(f"invalid ticker token: {tok!r}")
        t = tok.upper()
        if t not in seen:
            seen.add(t)
            out.append(t)
    if len(out) > MAX_TICKERS:
        raise TrackedTickersError(f"too many tickers: {len(out)} > {MAX_TICKERS}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate TRACKED_TICKERS (reads env TRACKED_TICKERS_RAW)")
    ap.add_argument("--github-output", default=None,
                    help="path to $GITHUB_OUTPUT; writes count and tickers")
    args = ap.parse_args(argv)
    try:
        tickers = parse_tracked_tickers(os.environ.get("TRACKED_TICKERS_RAW", ""))
    except TrackedTickersError as e:
        print(f"::error::TRACKED_TICKERS rejected: {e}", file=sys.stderr)
        return 2
    if not tickers:
        print("::warning::TRACKED_TICKERS is empty; live tracker poll skipped (no API requests made).")
    line_count = f"count={len(tickers)}\n"
    line_tickers = f"tickers={' '.join(tickers)}\n"
    if args.github_output:
        with open(args.github_output, "a", encoding="utf-8") as fh:
            fh.write(line_count + line_tickers)
    else:
        print(line_count + line_tickers, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
