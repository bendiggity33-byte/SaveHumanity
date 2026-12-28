"""Deterministic fixtures for the Kalshi 4.0 test suite.

Shipped inside the package (not in `tests/`) so tests can import them without
relying on the test directory being a package.

The tests deliberately avoid the real 500k-row archive: they build tiny,
hand-computed markets so every assertion can be checked on paper.  One test
file exercises the real archive when present, guarded by `pytest.mark.skip`.
"""
from __future__ import annotations

import math

from .archive import Archive, Series
from .events import Event
from .labels import Label


def make_series(ticker: str, quotes, prints=(), category: str = "NBA") -> Series:
    """Build a `Series` from (ts, bid, ask) triples."""
    series = Series(ticker=ticker, category=category)
    series.quotes = [(float(ts), float(bid), float(ask), "ws_ticker") for ts, bid, ask in quotes]
    series.prints = [(float(ts), float(px), float(sz)) for ts, px, sz in prints]
    return series


def make_archive(series: dict[str, Series]) -> Archive:
    archive = Archive()
    for s in series.values():
        s.sort_and_dedupe()
        archive.series[s.ticker] = s
    archive.loaded_sources = ["fixture"]
    return archive


def make_event(**overrides) -> Event:
    """A fully-populated event with sane defaults; override any field."""
    base = dict(
        event_id="T#0",
        ticker="KTEST-1",
        category="NBA",
        ts=1_000.0,
        index=20,
        yes_bid=0.48,
        yes_ask=0.50,
        mid=0.49,
        spread=0.02,
        source="fixture",
        price_prev=0.40,
        delta_usd=0.09,
        lookback=5,
        vol_prior=0.02,
        delta_z=4.5,
        range_usd=0.10,
        n_prior=20,
        age_s=3600.0,
        staleness_s=30.0,
        flow_imbalance=0.5,
        print_count=4,
        print_volume=120.0,
        time_to_close_s=7200.0,
        prints_after=(),
        exits={5: (1_300.0, 0.49, 0.51, 0.50)},
        settle_outcome=None,
        settle_ts=None,
    )
    base.update(overrides)
    return Event(**base)


def build_flat_market():
    """20 quotes that never move; used for horizon/exit plumbing tests."""
    quotes = [(1000 + 10 * i, 0.49, 0.51) for i in range(20)]
    return make_archive({"KFLAT-1": make_series("KFLAT-1", quotes, category="NBA")})


def build_jump_market():
    """A market that jumps 10c upward at quote 10 and then drifts back."""
    quotes = []
    timer = 1000
    for i in range(10):
        quotes.append((timer, 0.39, 0.41))
        timer += 30
    for i in range(10):
        quotes.append((timer, 0.49, 0.51))
        timer += 30
    for i in range(10):
        quotes.append((timer, 0.43, 0.45))
        timer += 30
    prints = [(q[0] + 1, 0.50, 10.0) for q in quotes[10:]]
    return make_archive({"KJUMP-1": make_series("KJUMP-1", quotes, prints, category="NFL")})


def build_settlement_market():
    """A resolved market with a steady quote path and a YES outcome."""
    quotes = [(1000 + 3600 * i, 0.60, 0.62) for i in range(8)]
    archive = make_archive({"KSET-1": make_series("KSET-1", quotes, category="NBA")})
    labels = {"KSET-1": Label(ticker="KSET-1", outcome="yes", resolved_at=1000 + 3600 * 8,
                              status="finalized", title="Test", source="fixture")}
    return archive, labels


def approx(a, b, tol=1e-9):
    return math.isclose(a, b, abs_tol=tol)
