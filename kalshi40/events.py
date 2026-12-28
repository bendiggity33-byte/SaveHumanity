"""The shared event universe.

The single biggest methodological flaw in sessions 1.0–3.0 was that each
strategy was scored on its own hand-picked event list.  Two strategies could
"beat" each other while never having traded the same market at the same
moment.  This module fixes that by materialising **one** event table that
every strategy selects from:

* every event carries the *same* pre-computed features (price level, jump
  size and z-score, spread, volatility, trade-flow imbalance, staleness,
  market age, time to close, category, liquidity proxy),
* every event carries the *same* forward outcomes at fixed horizons
  (5 / 20 / 60 quote observations) plus, when the market resolved after the
  decision, the verified settlement outcome,
* an event with no measurable exit is dropped at build time, so no strategy
  can quietly benefit from survivorship in its own exit rule.

Strategies therefore differ only in **which subset** they take and **which
side** they take — exactly what a tournament should compare.
"""
from __future__ import annotations

import bisect
import math
import sqlite3
from dataclasses import asdict, dataclass, field
from pathlib import Path
from statistics import median

from .archive import DB_PATH, Archive, iso_to_epoch
from .execution import Quote
from .labels import Label

#: Quote-observation horizons.  An observation count alone is *not* a holding
#: period: demo books update irregularly, so "5 quotes later" can be three
#: hours.  Every horizon therefore also carries a maximum wall-clock hold, and
#: an exit that arrives later than its cap is treated as unavailable (the
#: event simply has no outcome at that horizon).  This was defect D-40-02 in
#: the first Kalshi 4.0 dry run, where a nominal 5-quote hold had a median of
#: 6,755 seconds.
OBS_HORIZONS: tuple[int, ...] = (5, 20, 60)

HORIZON_MAX_HOLD_S: dict[int, float] = {
    5: 900.0,      # 15 minutes
    20: 3600.0,    # 1 hour
    60: 10800.0,   # 3 hours
}

#: Ignore quotes older than this relative to the market's own next update.
MAX_STALENESS_S = 1800.0

#: A market needs at least this many quotes before it can contribute events.
MIN_QUOTES = 6

#: How long a passive (maker) order is allowed to wait for a fill, and how
#: many prints are retained per event as fill evidence.
MAKER_WAIT_S = 900.0
MAKER_MAX_PRINTS = 40
#: Retain the prints that arrive just after each horizon so a passive *exit*
#: can be validated the same way a passive entry is.  Costs a few tuples per
#: event and removes the last assumption in the cost model.
MAKER_EXIT_EVIDENCE = True
MAKER_EXIT_MAX_PRINTS = 12


@dataclass(slots=True)
class Event:
    """One decision point with every feature a strategy may legally use."""

    event_id: str
    ticker: str
    category: str
    ts: float
    index: int
    # --- executable book ------------------------------------------------
    yes_bid: float
    yes_ask: float
    mid: float
    spread: float
    source: str
    # --- price path features -------------------------------------------
    price_prev: float          # mid `lookback` quotes earlier
    delta_usd: float           # mid - price_prev  (signed jump)
    lookback: int
    vol_prior: float           # stdev of prior quote-to-quote mid deltas
    delta_z: float             # delta / vol_prior (0 when vol is 0)
    range_usd: float           # max-min mid over the prior window
    n_prior: int               # quotes seen before this decision
    age_s: float               # seconds since the market's first quote
    staleness_s: float         # seconds since the previous quote
    # --- flow features ---------------------------------------------------
    flow_imbalance: float      # signed print volume / total print volume
    print_count: int
    print_volume: float
    # --- context ---------------------------------------------------------
    time_to_close_s: float | None
    # --- maker-fill evidence ---------------------------------------------
    #: Prints in (ts, ts + MAKER_WAIT_S]; a passive order can only be credited
    #: with a fill if a print actually traded through the posted price.
    prints_after: tuple = ()
    # --- forward outcomes ------------------------------------------------
    exits: dict = field(default_factory=dict)       # horizon -> (ts, bid, ask, mid)
    #: horizon -> prints in (exit_ts, exit_ts + MAKER_WAIT_S]; the tape evidence
    #: a passive *exit* needs before it can be credited with a fill.
    exit_prints: dict = field(default_factory=dict)
    settle_outcome: str | None = None
    settle_ts: float | None = None

    # ---- convenience ----------------------------------------------------
    @property
    def is_up(self) -> bool:
        return self.delta_usd > 0

    @property
    def jump_abs(self) -> float:
        return abs(self.delta_usd)

    def quote(self) -> Quote:
        return Quote(ts=self.ts, yes_bid=self.yes_bid, yes_ask=self.yes_ask, source=self.source)

    def exit_quote(self, horizon: int) -> Quote | None:
        row = self.exits.get(horizon)
        if not row:
            return None
        ts, bid, ask, _mid = row
        return Quote(ts=ts, yes_bid=bid, yes_ask=ask, source=self.source)

    def hold_seconds(self, horizon: int) -> float | None:
        row = self.exits.get(horizon)
        return None if not row else round(row[0] - self.ts, 3)

    def settle_known(self) -> bool:
        return self.settle_outcome in ("yes", "no")

    def as_dict(self) -> dict:
        d = asdict(self)
        d["exits"] = {str(k): round(v[3], 4) for k, v in self.exits.items()}
        return d


def load_close_times(db_path: Path = DB_PATH) -> dict[str, float]:
    """Market close times from the store (used for the time-to-close feature)."""
    if not db_path.exists():
        return {}
    out: dict[str, float] = {}
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error:  # pragma: no cover
        return {}
    try:
        for ticker, close_time in conn.execute(
            "SELECT ticker, close_time FROM markets WHERE close_time IS NOT NULL"
        ):
            ts = iso_to_epoch(close_time)
            if ts:
                out[ticker] = ts
    except sqlite3.Error:  # pragma: no cover
        return {}
    finally:
        conn.close()
    return out


def _percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round(q * (len(ordered) - 1)))))
    return ordered[idx]


def build_events(
    archive: Archive,
    labels: dict[str, Label] | None = None,
    *,
    lookback: int = 5,
    horizons: tuple[int, ...] = OBS_HORIZONS,
    max_events_per_ticker: int = 40,
    min_gap_s: float = 120.0,
    close_times: dict[str, float] | None = None,
    categories: set[str] | None = None,
    require_quoted: bool = True,
) -> list[Event]:
    """Materialise the event universe.

    Parameters that materially change the universe are explicit and are
    frozen into each strategy's pre-registration, so an event-set change can
    never masquerade as a strategy improvement.
    """
    labels = labels or {}
    close_times = close_times if close_times is not None else load_close_times()
    events: list[Event] = []
    horizon_max = max(horizons)

    for ticker, series in archive.series.items():
        if categories is not None and series.category not in categories:
            continue
        quotes = series.quotes
        # The minimum viable series must support the *shortest* horizon; longer
        # horizons are then simply absent for that event (strategies that need
        # them filter on `event.exits`), which keeps the universe large without
        # ever inventing an exit price.
        shortest = min(horizons)
        if len(quotes) < max(MIN_QUOTES, lookback + shortest + 2):
            continue
        if require_quoted and not any(q[3] in ("ws_ticker", "official_csv", "db_ticks", "rotated")
                                     for q in quotes):
            continue

        mids = [(q[1] + q[2]) / 2.0 for q in quotes]
        stamps = [q[0] for q in quotes]
        prints = series.prints
        print_ts = [p[0] for p in prints]
        label = labels.get(ticker)
        close_ts = close_times.get(ticker)

        last_emitted: float | None = None
        emitted = 0
        # Walk forward; candidate decision points are quote updates that have
        # enough history behind them and a complete outcome ahead of them.
        for i in range(max(lookback, 3), len(quotes) - shortest):
            ts, bid, ask, source = quotes[i]
            # A dead book (bid 0 / ask 1.00) is the shape Kalshi writes when a
            # market stops trading; treating it as tradable made the first
            # calibration run report 885 "decisions" at an ask of 1.00 that
            # nearly all resolved NO (defect D-40-04).
            if not Quote(ts=ts, yes_bid=bid, yes_ask=ask).is_sane():
                continue
            if bid <= 0.0 and ask <= 0.0:
                continue
            if last_emitted is not None and ts - last_emitted < min_gap_s:
                continue

            prev_mid = mids[i - lookback]
            mid = mids[i]
            window = mids[i - lookback:i + 1]
            diffs = [window[k] - window[k - 1] for k in range(1, len(window))]
            vol = _stdev(diffs)
            delta = mid - prev_mid

            # flow imbalance from prints strictly before the decision
            window_start = ts - 900.0
            lo = bisect.bisect_left(print_ts, window_start)
            hi = bisect.bisect_left(print_ts, ts)
            signed = 0.0
            total = 0.0
            count = 0
            for k in range(lo, hi):
                p_ts, p_price, p_size = prints[k]
                if p_size <= 0:
                    continue
                # classify the print as buyer- or seller-initiated by its
                # position relative to the prevailing mid (Lee-Ready style)
                ref_idx = max(0, bisect.bisect_right(stamps, p_ts) - 1)
                ref_mid = mids[ref_idx]
                signed += p_size if p_price >= ref_mid else -p_size
                total += p_size
                count += 1

            exits: dict = {}
            exit_prints: dict = {}
            for h in horizons:
                j = i + h
                if j >= len(quotes):
                    continue
                e_ts, e_bid, e_ask, _e_src = quotes[j]
                if not Quote(ts=e_ts, yes_bid=e_bid, yes_ask=e_ask).is_sane():
                    continue
                if e_bid <= 0 and e_ask <= 0:
                    continue
                cap = HORIZON_MAX_HOLD_S.get(h)
                if cap is not None and (e_ts - ts) > cap:
                    continue  # too far away to count as this horizon
                exits[h] = (e_ts, e_bid, e_ask, mids[j])
                if MAKER_EXIT_EVIDENCE:
                    lo_e = bisect.bisect_right(print_ts, e_ts)
                    hi_e = bisect.bisect_right(print_ts, e_ts + MAKER_WAIT_S)
                    exit_prints[h] = tuple(
                        prints[lo_e:min(hi_e, lo_e + MAKER_EXIT_MAX_PRINTS)]
                    )
            if not exits:
                continue

            lo_p = bisect.bisect_right(print_ts, ts)
            hi_p = bisect.bisect_right(print_ts, ts + MAKER_WAIT_S)
            prints_after = tuple(prints[lo_p:min(hi_p, lo_p + MAKER_MAX_PRINTS)])

            settle_outcome = settle_ts = None
            if label and (not label.resolved_at or label.resolved_at >= ts):
                settle_outcome, settle_ts = label.outcome, label.resolved_at

            events.append(
                Event(
                    event_id=f"{ticker}#{i}",
                    ticker=ticker,
                    category=series.category,
                    ts=ts,
                    index=i,
                    yes_bid=bid,
                    yes_ask=ask,
                    mid=mid,
                    spread=round(ask - bid, 4),
                    source=source,
                    price_prev=round(prev_mid, 4),
                    delta_usd=round(delta, 4),
                    lookback=lookback,
                    vol_prior=round(vol, 6),
                    delta_z=round(delta / vol, 3) if vol > 1e-9 else 0.0,
                    range_usd=round(max(window) - min(window), 4),
                    n_prior=i,
                    age_s=round(ts - stamps[0], 1),
                    staleness_s=round(ts - stamps[i - 1], 1),
                    flow_imbalance=round(signed / total, 4) if total > 0 else 0.0,
                    print_count=count,
                    print_volume=round(total, 2),
                    prints_after=prints_after,
                    time_to_close_s=round(close_ts - ts, 1) if close_ts else None,
                    exits=exits,
                    exit_prints=exit_prints if exits else {},
                    settle_outcome=settle_outcome,
                    settle_ts=settle_ts,
                )
            )
            last_emitted = ts
            emitted += 1
            if emitted >= max_events_per_ticker:
                break

    events.sort(key=lambda e: (e.ts, e.ticker, e.index))
    return events


#: Lead times (seconds before resolution) sampled for the settlement study.
#: Sampling the *first k quotes* of each market (the first implementation)
#: concentrated 144 of 197 calibration points on 12 markets — a clustering
#: artefact (defect D-40-05).  Log-spaced leads give every market the same
#: fixed set of decision moments, so buckets are comparable across markets
#: and across categories.
SETTLEMENT_LEAD_TIMES_S: tuple[float, ...] = (
    1800.0, 3600.0, 7200.0, 10800.0, 21600.0, 32400.0,
    43200.0, 64800.0, 86400.0, 129600.0, 172800.0, 259200.0,
)


def build_settlement_events(
    archive: Archive,
    labels: dict[str, Label],
    *,
    lookback: int = 3,
    leads: tuple[float, ...] = SETTLEMENT_LEAD_TIMES_S,
    close_times: dict[str, float] | None = None,
    exclude_tickers: set[str] | None = None,
) -> list[Event]:
    """Decision points on markets with a verified settlement outcome.

    For each resolved market the builder walks a fixed grid of *lead times*
    before the resolution anchor (close time when known, else detection time)
    and takes the last quote at or before each target.  Every market therefore
    contributes the same set of decision moments, whatever its quoting
    frequency — the difference between a sample and a pile of duplicates.

    Anti-lookahead rules: no decision point at or after the detection time,
    no decision point at or after the market's last quote, and the entry
    always comes from a sane, executable book.
    """
    close_times = close_times if close_times is not None else load_close_times()
    events: list[Event] = []
    exclude = exclude_tickers or set()
    for ticker, label in labels.items():
        if ticker in exclude:
            continue
        series = archive.series.get(ticker)
        if series is None:
            continue
        quotes = series.quotes
        if len(quotes) < max(2, lookback + 1):
            continue
        mids = [(q[1] + q[2]) / 2.0 for q in quotes]
        stamps = [q[0] for q in quotes]
        anchor = close_times.get(ticker) or label.resolved_at
        if not anchor:
            continue
        # A market that stops quoting hours before its nominal close would
        # otherwise yield a single usable lead (all later leads land past the
        # final quote).  Anchoring at the earlier of close and last quote keeps
        # the lead grid meaningful for quiet markets.
        anchor = min(anchor, stamps[-1])
        prints = series.prints
        print_ts = [p[0] for p in prints]
        used: set[int] = set()
        for lead in leads:
            target = anchor - lead
            # last quote at or before the target
            j = bisect.bisect_right(stamps, target) - 1
            if j < lookback or j in used:
                continue
            if label.resolved_at and stamps[j] >= label.resolved_at:
                continue
            used.add(j)
            ts, bid, ask, source = quotes[j]
            if not Quote(ts=ts, yes_bid=bid, yes_ask=ask).is_sane():
                continue
            if bid <= 0.0 and ask <= 0.0:
                continue
            window = mids[j - lookback:j + 1]
            diffs = [window[k] - window[k - 1] for k in range(1, len(window))]
            vol = _stdev(diffs)
            delta = mids[j] - mids[j - lookback]
            events.append(
                Event(
                    event_id=f"{ticker}#s{j}",
                    ticker=ticker,
                    category=series.category,
                    ts=ts,
                    index=j,
                    yes_bid=bid,
                    yes_ask=ask,
                    mid=round(mids[j], 4),
                    spread=round(ask - bid, 4),
                    source=source,
                    price_prev=round(mids[j - lookback], 4),
                    delta_usd=round(delta, 4),
                    lookback=lookback,
                    vol_prior=round(vol, 6),
                    delta_z=round(delta / vol, 3) if vol > 1e-9 else 0.0,
                    range_usd=round(max(window) - min(window), 4),
                    n_prior=j,
                    age_s=round(ts - stamps[0], 1),
                    staleness_s=round(ts - stamps[j - 1], 1),
                    prints_after=tuple(
                        prints[bisect.bisect_right(print_ts, ts):
                               bisect.bisect_right(print_ts, ts + MAKER_WAIT_S)][:MAKER_MAX_PRINTS]
                    ),
                    flow_imbalance=_flow_at(series, ts, mids, stamps),
                    print_count=_prints_between(series, ts),
                    print_volume=_volume_between(series, ts),
                    time_to_close_s=round(anchor - ts, 1),
                    exits={},
                    settle_outcome=label.outcome,
                    settle_ts=label.resolved_at,
                )
            )
    events.sort(key=lambda e: (e.ts, e.ticker, e.index))
    return events


def _flow_at(series, ts: float, mids: list[float], stamps: list[float]) -> float:
    signed = total = 0.0
    for p_ts, p_price, p_size in series.prints:
        if p_ts > ts or p_ts < ts - 900.0 or p_size <= 0:
            continue
        ref_idx = max(0, bisect.bisect_right(stamps, p_ts) - 1)
        signed += p_size if p_price >= mids[ref_idx] else -p_size
        total += p_size
    return round(signed / total, 4) if total > 0 else 0.0


def _prints_between(series, ts: float) -> int:
    return sum(1 for p_ts, _p, _s in series.prints if ts - 900.0 <= p_ts <= ts)


def _volume_between(series, ts: float) -> float:
    return round(sum(p_s for p_ts, _p, p_s in series.prints if ts - 900.0 <= p_ts <= ts), 2)


def _stdev(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    mean = sum(values) / n
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))


def event_summary(events: list[Event]) -> dict:
    """Descriptive statistics used by the audit report."""
    if not events:
        return {"events": 0}
    by_category: dict[str, int] = {}
    for e in events:
        by_category[e.category] = by_category.get(e.category, 0) + 1
    jumps = [e.jump_abs for e in events]
    stamps = [e.ts for e in events]
    with_label = sum(1 for e in events if e.settle_known())
    return {
        "events": len(events),
        "tickers": len({e.ticker for e in events}),
        "categories": dict(sorted(by_category.items(), key=lambda kv: -kv[1])),
        "span_hours": round((max(stamps) - min(stamps)) / 3600.0, 2),
        "first_ts": min(stamps),
        "last_ts": max(stamps),
        "median_jump_usd": round(median(jumps), 4),
        "p90_jump_usd": round(_percentile(jumps, 0.90), 4),
        "p99_jump_usd": round(_percentile(jumps, 0.99), 4),
        "median_spread_usd": round(median([e.spread for e in events]), 4),
        "with_settlement_label": with_label,
        "median_time_to_close_s": _median_or_none(
            [e.time_to_close_s for e in events if e.time_to_close_s is not None]
        ),
    }


def _median_or_none(values: list[float]) -> float | None:
    return round(median(values), 1) if values else None
