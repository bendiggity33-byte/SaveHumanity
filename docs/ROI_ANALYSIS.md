# ROI Analysis — methodology & reproduction runbook

**Audience:** anyone (human or agent) who needs to answer *"which signals make
money on ROI, and how do I prove it?"* without reading 5,000 lines of research
notes first.

**The one-command answer:**

```bash
pip install -r requirements.txt
python -m savehumanity.roi_report          # rebuild reports/ROI_REPORT.md, reports/roi_signals.csv, reports/roi_report.json
python -m savehumanity.roi_report --check  # exit 0 iff committed artifacts == fresh recompute (byte-identical)
```

Mid-December 2026 the ROI story lived in a dozen incompatible places
(`reports/RANKINGS.md` by EV, `reports/STRATEGY_LEADERBOARD.md` by strategy over
settled trades, hand-computed counterfactuals inside session notes). This
runbook unifies them behind one generator with three explicitly separated tiers.

## The three tiers (never blended)

| Tier | Population | What "ROI" means | Trust level |
|---|---|---|---|
| **R — Realized** | Trades with `status ∈ {closed, settled}` and recorded `pnl_usd` (Kalshi DEMO only) | actual demo PnL ÷ actual stake | Real accounting, but n=2 — meaningless for ranking |
| **CF — Counterfactual** | Signals whose ticker has a stored Kalshi resolution in `market_resolutions` (n=51 today) | buy 1 contract at signal ask, hold to resolution; ROI = payoff/cost | Hypothetical; ranks *signal quality*, not tradable edge |
| **E — Ex-ante** | Signals on unresolved games | model EV per contract at decision time | An opinion, not a result |

Anything not in one of these tiers (resting/executed orders without PnL) is
reported as **open exposure**, never as zero-PnL performance.

## Metric definitions (exact)

- `staked_usd` = Σ `contracts × price_usd` over settled trades only.
- `realized_roi` = Σ `pnl_usd` ÷ Σ staked (Tier R), per signal and per cohort.
- `cf_pnl` / `cf_roi` = per-contract hold-to-settlement PnL ÷ price (Tier CF);
  gross of fees. Aggregate rows also show the Kalshi taker estimate
  `ceil(0.07 · P · (1−P) · 100) / 100` per contract (`net_roi_after_est_fees`).
- `gates_passed/gates_total` = rows in `validation_gates` for the signal.
  A signal with no gate rows shows `0/10` — a data-quality flag, not "zero gates passed".
- `rank_*` columns are competition rankings (1 = best ROI/EV); tied values share
  a rank; unmeasurable measurements get an empty rank.
- Cohort means in Tier CF weight **one contract per signal** (equal weight). They
  answer "how good was the model's selection?", not "how much would a sized
  portfolio have made?" — the staked, sized answer requires Tier R to exist.

## Reproduction contract (why `--check` works)

1. The generator reads only `data/savehumanity.db` (opened `mode=ro`) plus nothing
   else — no network, no clock, no environment.
2. `reports/ROI_REPORT.md` contains **no timestamps**. Its header carries
   `input_sha256`, a SHA-256 over every input field consumed (sorted by signal id).
   Same DB ⇒ identical bytes, always.
3. `--check` recomputes all three artifacts in memory and byte-compares them to
   `reports/`. It exits 1 and names the drifted file otherwise.
   `tests/test_roi_report__6e9cf3b0.py::test_committed_artifacts_match_recompute`
   enforces the same guarantee under pytest, and CI runs `--check` on every push.
4. When the data pipeline refreshes the DB (GitHub Actions), the hash changes and
   `--check` fails — that is the signal to regenerate and commit the reports.

## How to read the ranking

- Sort `reports/roi_signals.csv` by `rank_counterfactual` for "which historical
  signals were cheapest alpha, at resolution". Filter `decision=BET` to see what
  the system actually wanted to trade (today: 10 of 51 resolved BET signals,
  gross +$1.00, +33.3% ROI, −100% on losers — selection works, size does not yet).
- Sort by `rank_realized` for the only accounting truth — but quote it with
  n=2 attached, always.
- Sort by `rank_ev` for what the model *thinks* is best right now (unresolved
  games included). Treat as a hypothesis list, not a leaderboard.

## Known limitations (mirrors `LIMITATIONS_AND_FLAGGED_REVIEW.md`)

- **Counterfactual ≠ fillable.** No spread, no slippage, no partial fills, no
  opportunity cost of resting capital, resolutions are Kalshi demo API outcomes.
- **Both sides of a game appear** in `market_resolutions` (two moneyline
  tickers). The Tier CF sample therefore contains near-duplicate events; treat
  game-level n ≈ 51/2 ≈ 25, not 51, for significance estimates.
- **Category is inferred** from ticker prefix (`KXNBAGAME`→NBA, `KXHIGH`/`KXRAIN`→Weather, …).
- **No strategy is promotable** at current n; see `savehumanity/leaderboard.py`
  (`MIN_RANKED_N=30`) and `reports/SETTLEMENT_REPLAY__sh5b82e809.md`.
- **Brier lines** (model vs market on resolved signals) exist in the report for
  calibration context; they are descriptive, not a hypothesis test.

## Files

| Path | Role |
|---|---|
| `savehumanity/roi_report.py` | Generator (stdlib-only, read-only) |
| `reports/ROI_REPORT.md` / `reports/roi_signals.csv` / `reports/roi_report.json` | Committed artifacts |
| `tests/test_roi_report__6e9cf3b0.py` | Unit (synthetic DB) + real-DB smoke tests |
| `.github/workflows/roi-report.yml` | CI reproducibility gate |

Related (unchanged, still authoritative for their scopes):
`reports/STRATEGY_LEADERBOARD.md` (per-strategy realized board),
`reports/RANKINGS.md` (EV-at-decision ranking),
`reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` (per-run narrative).
