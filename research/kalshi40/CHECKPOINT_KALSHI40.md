# CHECKPOINT — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`
**Branch:** `arena/e666cf7e-savehumanity`
**Last run:** 2026-12-28T21:11:48Z
**Pre-registration digest:** `33412ccabbc91120`

## Honest status

**No hypothesis has a proven edge.** Best ranked ROI is `K40-MAKER2-REV-H5` at +3.9%, but it is `stress_fragile` — profitable only under zero-cost maker fills (§4d). 0 strategies survive the deflated Sharpe over the full search (§4e), and none is profitable after stressed maker fills. That is the finding, not a failure to report around — see §8 of the trade analysis.

## Resume here (next session, in order)

1. `python3 -m kalshi40 run` — rebuilds the archive, re-verifies the
   pre-registration, re-scores the roster, appends a leaderboard run.
2. `python3 -m kalshi40 report` — regenerates every markdown artefact.
3. `python3 -m pytest -q tests/test_kalshi40_*.py` — package tests.
4. From GitHub Actions (this sandbox has no egress/secrets): dispatch
   `kalshi40-live-collect` once by hand to prove the commit-back, and
   `kalshi40-demo-fee-probe` to measure the real maker fee. Check
   `research/kalshi40/demo_fee_probe.json` and the appended archive rows
   landed; only then re-quote passive results without the §4d caveat.
5. Then continue with the highest-ranked open suggestion in
   `SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md` (currently **S-40-02 more
   resolved markets**; S-40-01 core and S-40-03 are done).

## State at this checkpoint

| Field | Value |
|---|---|
| Event universe | 14,368 horizon events, 721 settlement events |
| Markets | 49,476 tickers, 26 categories |
| Resolved markets | 390 |
| Strategies scored (current versions) | 45 |
| Leaderboard runs recorded | 12 |
| Current champion | `K40-MAKER2-REV-H5` — ROI +3.9% |

## Leaderboard snapshot

| # | Strategy | ROI | OOS ROI | Trades |
|---|---|---|---|---|
| 1 | `K40-MAKER2-REV-H5` | +3.9% | +4.0% | 720 |
| 2 | `K40-MAKER2-FLOW-H5` | +2.5% | +2.8% | 1829 |
| 3 | `K40-MAKER2-MOM-H5` | +1.8% | +1.3% | 773 |
| 4 | `K40-MAKER-FLOW-H5` | -1.8% | -2.2% | 2670 |
| 5 | `K40-MAKER-MOM-H5` | -3.3% | -4.1% | 1100 |
| None | `K40-EXTREME-TREND-H20` | -4.2% | -4.7% | 503 |
| 6 | `K40-EXTREME-TREND-H20` | -4.2% | -4.7% | 503 |
| 7 | `K40-MAKER-REV-H5` | -5.0% | -5.3% | 1042 |

## Do not redo

* Archive loader over all six committed sources (done, `kalshi40/archive.py`).
* Event universe with wall-clock horizon caps (done, `kalshi40/events.py`).
* Ten-gate framework with per-family ladders (done, `kalshi40/gates.py`).
* Tournament, null controls, walk-forward, gate ablations (done,
  `kalshi40/backtest.py`).
* Pre-registration + append-only leaderboard (done, `kalshi40/prereg.py`,
  `kalshi40/leaderboard.py`).

## Known-good invariants

* A strategy and its exact mirror can never both be profitable; the mirror
  pair is in the roster permanently as a check.
* Taker-strategy ROI is net of two fees and the full spread. Maker ROI is
  shown under the zero-cost base case **and** stressed fills (§4d); a
  `stress_fragile` status means it does not survive the stress.
* Every ranked strategy carries an event-level deflated Sharpe (§4e); no
  rank may be quoted as skill without it.
* Out-of-sample ROI is computed on a time-ordered split with no shuffling.
