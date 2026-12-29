# Reproduce the Signal ROI Ranking

Session `arena/bb4be05b-savehumanity` ("Kalshi github 4.0"). Module: `savehumanity/signal_roi.py`.
Tests: `tests/test_signal_roi__bb4be05b.py` (20 tests). Outputs: `reports/SIGNAL_ROI_RANKING.md`,
`reports/signal_roi_ranking.json`, `data/signal_roi_history.jsonl`.

> Demo money and research only. Nothing here places an order or reads a secret.

## 1. Reproduce in three commands

```bash
pip install -r requirements.txt                 # cryptography, requests, websockets, pytest
python -m savehumanity.signal_roi               # rebuild reports/ + append history if results changed
python -m savehumanity.signal_roi --verify      # exit 0 = committed JSON matches the inputs
```

Run from the repository root. The engine reads `data/savehumanity.db` and the committed
`data/official/price_ticks/ticks__*.csv` files, opens the database read-only, and needs no network
or credentials. A full run takes about one second.

`--verify` exits 1 and prints which check failed if any of these is true:

| Check (`--verify` output field) | Meaning when `false` |
|---|---|
| `committed_file_self_consistent` | someone edited `signal_roi_ranking.json` by hand |
| `match` | the report is stale: the DB or the CSV set changed since it was generated |
| `db_changed_since_commit` | informational: the DB file hash differs from the committed hash |
| `csv_manifest_match` | the set or content of the tick CSVs differs from the committed manifest |

To regenerate after new data arrives, run step 1 and commit the three output files.

## 2. What is scored

Three families are scored on the **same** settlement source, `market_resolutions.result`
(Kalshi DEMO, verified).

| Family | Source table | Which rows | Treatment |
|---|---|---|---|
| `MODEL_SIGNAL` | `signals` JOIN `market_resolutions` on `ticker` | `BET` and `REJECT` decisions | `REJECT` is the counterfactual: what the gates kept out |
| `DEMO_TRADE` | `trades` where `source='kalshi_demo'` | all demo orders | realized exits keep recorded PnL; otherwise verified hold-to-settlement; unresolved = exposure |
| `MARKET_BASELINE` | `price_ticks` (DB) + tick CSVs, joined to `market_resolutions` | every resolved market with a usable entry tick | four no-model rules, see §4 |

## 3. Frozen rules

These are fixed in code and in this document. Changing one is a new version and must be
recorded in `SUGGESTIONS_AND_CHANGES.md`.

1. **Unit.** One contract per bet. ROI = Σ net PnL ÷ Σ cost. Scale-free.
2. **Settlement math.** A winning side pays `1 − price` per contract; a losing side loses `price`.
   Matches `savehumanity/settlement.py`.
3. **Fee.** Net PnL = gross PnL − Kalshi **taker** fee on entry, from
   `savehumanity/kalshi_fees__sh22b68fa5.py` (0.07 × C × P × (1−P), rounded up to the centicent).
   Settlement carries no fee. Exit fees are not recorded in the DB, so demo-trade net PnL is an
   upper bound.
4. **Cost.** `cost = price × contracts + entry fee`. The ROI denominator.
5. **Verified outcomes only.** Unresolved markets are exposure and never count as zero PnL.
6. **Duplicates.** The same `(strategy_id, ticker, side)` logged by repeated cycles is one
   independent bet (earliest row kept). Raw counts are reported beside the deduplicated n.
7. **Events.** An *event* is the ticker without its trailing outcome suffix
   (`KXNBAGAME-26DEC25OKCMIN-OKC` and `-MIN` are one event). Complementary markets on one game
   share an event.
8. **RANKED** requires ≥ 30 independent **events**. Otherwise `PROVISIONAL`, and it sorts after
   every RANKED signal.
9. **ROI 95% CI.** Percentile bootstrap over **events** (1,000 resamples, seed `20261229`), so a
   rerun is identical. Bets are never resampled one at a time, because bets on one game are
   correlated.
10. **Verdict.** `PROFITABLE` or `UNPROFITABLE` requires the ROI CI to exclude 0 **and** the
    Holm-adjusted p to be below 0.05. If the two tests disagree the verdict is `INCONCLUSIVE`.
11. **Holm adjustment.** Two-sided normal-approximation p-value on the per-event t-statistic,
    Holm step-down across all signal cells in the ranking (guards against testing many horizons).
12. **Win rate CI.** Wilson 95%, bet-level, descriptive only. It is not used in verdicts.
13. **Max drawdown.** Largest peak-to-trough decline of cumulative net PnL, ordered by event time.
14. **Read-only.** The database is opened with `mode=ro`. Nothing is written to it.

## 4. The market baseline (no model)

For each resolved market and each horizon *H* in `{5m, 30m, 1h, 6h, 1d}`:

- **Entry tick.** The latest tick at or before `close − H`, and no older than
  `max(30 min, H/2)` before that cutoff. Ticks after the verified close are never used.
- **Prices.** `yes_ask` for a YES buy. `1 − yes_bid` for a NO buy.
- **Rules.**
  - `MKT_BUY_YES`: buy YES at the ask.
  - `MKT_BUY_NO`: buy NO at `1 − bid`.
  - `MKT_FAVORITE`: buy the side at or above 50¢.
  - `MKT_LONGSHOT`: buy the other side.

`MKT_BUY_YES` and `MKT_BUY_NO` on both teams of a game cost about $1 and pay exactly $1, so their
ROI is the overround plus fee drag. This is a structural result, not a bug. Favourite and longshot
rules can place two bets per game, one per market. Statistics are computed per event, so this does
not inflate the verdicts.

## 5. Data sources, provenance and known defects

| Input | Path | Notes |
|---|---|---|
| Canonical DB | `data/savehumanity.db` | tracked in git; hash recorded in every report |
| Tick archive | `data/official/price_ticks/ticks__*.csv` | scheduled collector, tracked in git; per-file SHA-256 in the JSON `csv_manifest` |
| Fee schedule | `savehumanity/kalshi_fees__sh22b68fa5.py` | primary-source citation in its docstring |

Defects found while building this, and how the engine handles them (also in the report and the
FLAGGED list):

- `price_ticks.seconds_to_close` is inconsistent with `market_resolutions.close_time` (median
  offset about −161,000 s). **Not used.** Time-to-close is recomputed from the verified close.
- The DB ingested only 857 of the 4,006 tick snapshots that the CSV archive holds for resolved
  markets. The engine reads both and de-duplicates on `(ticker, whole-second timestamp)`.
- 7 demo trades have a verified result but `status` was never updated from `executed`. They are
  re-marked from the verified result, and the report lists each one.
- Trades 1 and 2 were **exited early** (HARD_STOP, THESIS_INVALIDATED). Their recorded PnL is
  realized, not a settlement. The report shows the hold-to-settlement counterfactual beside it.

## 6. Limits you must read before using a number

- **Sample size is the binding constraint.** 154 of 4,160 verified resolutions have any Kalshi tick.
  No signal is RANKED on a single model family yet.
- The CI and Holm p are valid only under the stated assumptions. Those are independent events,
  a fixed one-contract stake, and entry at the recorded price with no market impact.
- Demo fills are not real-money fills. Demo liquidity and fill quality may differ.
- Survivorship: only markets the collector saw as open are in the tick archive.
- Exit fees are not in the DB. Demo-trade net PnL is an upper bound.

## 7. Adding a new signal family

1. Write a loader that returns bet dicts through `_bet(...)`. Required keys: `bet_id`, `family`,
   `strategy_id`, `decision`, `ticker`, `side`, `price`, `contracts`, `won`, `gross_pnl`, `fee`,
   `event_ts`, `method`. `event_key` is derived from `ticker` automatically.
2. Add it to `compute()`, and add a test in `tests/test_signal_roi__bb4be05b.py`.
3. Regenerate with step 1 and commit the outputs. Note the change in `SUGGESTIONS_AND_CHANGES.md`.
