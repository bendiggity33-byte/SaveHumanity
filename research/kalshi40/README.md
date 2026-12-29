# Kalshi 4.0 — research engine

**Demo only.** Nothing in this package can place a real-money order: it is
read-only research over committed data. The live demo order path remains in
`savehumanity/` behind `ALLOW_REAL_MONEY = False`.

## What problem this solves

Sessions 1.0–3.0 built several parallel implementations. Each produced useful
pieces, but their strategies could never be compared honestly, for three
reasons:

1. every strategy was scored on its own hand-picked event set;
2. fills were assumed at prices that could not be executed (mid, or stale);
3. losers were quietly dropped, so the same mistakes came back.

Kalshi 4.0 fixes all three with one package that owns the data layer, the
execution model, the event universe, the gate framework and the leaderboard.

## Layout

| Module | Responsibility |
|---|---|
| `archive.py` | Loads every committed price source into one normalised, de-duplicated, provenance-tagged series per market |
| `labels.py` | Settlement labels with documented precedence, plus an automated complementary-market consistency check |
| `events.py` | The shared event universe: one table of decision points with identical features and outcomes for every strategy |
| `execution.py` | The only place a price becomes a fill: spread crossing, maker fill rule, Kalshi fee schedule |
| `gates.py` | Ten named gates, four per-family ladders, and a fast bitmask path for >1M evaluations |
| `strategies.py` | The frozen competing roster (26 strategies incl. 3 null controls and 7 maker strategies) |
| `backtest.py` | Pricing, gate ladder ablation, leave-one-out, walk-forward, null controls, tournament |
| `metrics.py` | ROI on deployed capital, drawdown, bootstrap CIs, Bonferroni-adjusted p |
| `sweeps.py` | Threshold sweeps (spread, jump size, horizon) on identical events |
| `calibration.py` | Price-vs-outcome study with cluster-aware intervals and a design-effect report |
| `prereg.py` | Freezes the roster and the universe/execution definitions before scoring |
| `leaderboard.py` | Append-only strategy leaderboard that never deletes a loser |
| `report.py` | Generates the markdown deliverables |
| `deflated.py` | Deflated Sharpe / PSR multiple-testing correction (S-40-03, report section 4e) |
| `live_collect.py` | Actions-only unsigned GET collector appending quotes/resolutions/trades to the archive files above (S-40-02) |
| `demo_probe.py` | Read-only demo probe: auth check, orders/fills fee aggregates, orderbook depth snapshots. GETs only, publishes sanitized totals (S-40-01/S-40-04 remainders) |

## Commands

```bash
python3 -m kalshi40 audit     # data coverage
python3 -m kalshi40 run       # pre-register, score the roster, append a leaderboard run
python3 -m kalshi40 report    # regenerate every markdown artefact
python3 -m kalshi40 all       # run + report
python3 -m kalshi40 verify    # re-hash every pre-registration and leaderboard run
python3 -m pytest -q tests/test_kalshi40_*.py
```

A full `run` takes about two minutes on the committed archive
(~492k quotes, ~153k prints, 49,476 markets, 14,368 horizon events,
721 settlement decisions) with no network access required.

## Deliverables

* [TRADE_ANALYSIS_KALSHI40.md](TRADE_ANALYSIS_KALSHI40.md) — the primary report
* [DATA_AUDIT_KALSHI40.md](DATA_AUDIT_KALSHI40.md) — coverage and verification
* [SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md](SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md)
* [LIMITATIONS_KALSHI40.md](LIMITATIONS_KALSHI40.md) — flagged for review
* [CHECKPOINT_KALSHI40.md](CHECKPOINT_KALSHI40.md) — resume point
* `leaderboard.json` — current board, all versions
* `leaderboard_history.jsonl` — append-only run history
* `runs/run__<digest>.json` — full per-run artefacts
* `preregistrations/prereg__<digest>.json` — the frozen rosters

## Rules this package enforces

1. **One universe.** A strategy may only choose *which* events and *which*
   side; it cannot choose its own prices or its own outcomes.
2. **Executable prices only.** Entry crosses the spread; maker entries need a
   print through the posted price; dead books (bid 0 / ask 1.00) are refused.
3. **Two fees and the spread** are charged on every taker round trip.
4. **Mirror pairs are permanent.** Any rule and its exact opposite cannot both
   be profitable; the pair is in the roster to keep the claim honest.
5. **Losers are kept.** Retired strategies stay in the leaderboard forever.
6. **Pre-registration before scoring**, with the digest recorded against every
   result.
7. **Out-of-sample first.** The headline ranking number is the time-ordered
   out-of-sample ROI, never the in-sample one.
8. **Multiple comparisons are counted**, including the ablation grid and the
   threshold sweeps.
