# Archived Kalshi DEMO full-game replay

> **READ-ONLY / PAPER-ONLY / NO ORDERS.** No live collection or authentication check was performed.

## Evidence and timestamp policy

- Session scope: `arena/d0bdd66f-savehumanity`; output is read-only research, not a live session.
- Paper is an execution class, distinct from synthetic-fixture inputs; neither is a verified demo fill.
- Archived market rows are `kalshi_demo_archive`; they are not verified fills.
- Official finals are `official_verified`; their outcomes settle paper records only.
- Synthetic fixtures are mechanism tests and are not used as real archive inputs.
- Official `date` is start-like; `settled_stamp` is retrieval time. Neither is called a verified final time.
- Entry quotes must be strictly before the official start and, when present, demo-resolution detection time.
- Historical stats/calibration require official retrieval time <= evaluation time; resolution results never enter entry observations.
- Verified settlement requires scores and valid final/availability chronology; pre-tip or missing retrieval evidence is excluded.
- Unknown pre-game injury status fails the hard INJURY_RISK gate. Post-game database OI is not used.

## Coverage

- Full-game archive tickers: **186** (176 join-eligible)
- Unsupported college-basketball tickers retained in audit: **10**; no NCAAM/NCAAW official-final join is claimed
- Uniquely matched two-sided games: **36** (72 tickers)
- Quote evaluations emitted: **34**
- Quote/settlement exclusions retained: **2**
- Official final rows: **74**
- Demo resolution tickers: **372**

## Frozen strategy comparison (chronological)

# Frozen archived-DEMO replay leaderboard

> PAPER ONLY — NO ORDERS, NO VERIFIED DEMO FILLS. Archived demo quotes and official finals are separate evidence classes.

| Rank | Strategy | Evaluations | Paper trades | Settled | Paper PnL $ | Paper ROI % | Win rate | Max DD $ | Risk/reward | Final Brier | Avg gates | Verified demo | Small n |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `SH-REPLAY-DEMO-BASE-V1` | 34 | 0 | 0 | 0.0000 | — | — | — | — | 0.2352 | 68.53% | 0 | yes |
| 2 | `SH-REPLAY-DEMO-CONSERVATIVE-V1` | 34 | 0 | 0 | 0.0000 | — | — | — | — | 0.2618 | 64.41% | 0 | yes |
| 3 | `SH-REPLAY-DEMO-STRICT-V1` | 34 | 0 | 0 | 0.0000 | — | — | — | — | 0.2618 | 67.65% | 0 | yes |

Rankings use settled paper PnL only. Rejected counterfactuals and unverified demo labels are excluded. See `research_comparison.md` for separate calibration, drawdown, risk/reward, sport, timing, gate, and execution rankings.


The full multi-dimensional comparison is in `research_comparison.md` and `research_comparison.json`.

## Interpretation

A zero-trade or small-sample result is a fail-closed data/gate result, not evidence of profitability or unprofitability. No threshold was tuned from these results. Each strategy used the same prepared events and a frozen pre-registration hash.

## Resume

`resume_checkpoint.json` is keyed by input/source fingerprints, an engine fingerprint, and each strategy hash, seed, and simulation count. Completed results reload from JSON; incomplete runs resume the ledger, calibration history, and daily-unit state. An input or engine mismatch fails closed; use `--no-resume` for a fresh run rather than reusing stale results.
