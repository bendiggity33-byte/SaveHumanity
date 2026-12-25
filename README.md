# SaveHumanity — Self-Improving Research & Demo-Trading System

> **Kalshi DEMO only. No real-money trades, ever (enforced in code).**
> Master index: [SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md)

An autonomous, end-to-end research system that collects verified data (ESPN league
feeds, Kalshi demo markets, NWS weather), runs **two independent simulators**,
applies **ten validation gates per event (≥75% pass ⇒ bet; hard vetoes always
block)**, stakes in a standardized **1-unit confidence system**, seals every pick
in a **tamper-evident hash-chained ledger** publish-before-tip, settles only from
**official finals**, and improves itself weekly from out-of-sample evidence.

Corrected headline signal: **estimator disagreement** (not a blended rating).
Home-court is **pinned** to the measured home-win rate. Luck is a per-team
**z-score**; strategies leaning on teams outside the noise band are refused.

## Quick start
```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v                      # 19 tests
python3 src/auth_check__shd62a83eb3c927277.py                  # READ-ONLY demo auth check (needs secrets)
python3 src/pipeline__sh49e7a8bb2f34a123.py --mode offline     # verified 2026-12-25 seed snapshot
python3 src/pipeline__sh49e7a8bb2f34a123.py --mode live         # live collection (Actions / open network)
python3 src/pipeline__sh49e7a8bb2f34a123.py --mode backtest     # SYNTHETIC harness test (labelled)
```

Owner one-time setup (demo secrets + Pages): see
[docs/github_actions_secrets_setup__sh24d85e217d192b29.md](docs/github_actions_secrets_setup__sh24d85e217d192b29.md)
and Issue #210. **No demo order has been placed yet** — no credentials exist in the
agent sandbox, and the system refuses to fake one. All records are labelled
`EXECUTED_DEMO` only when the exchange returns an order; otherwise `PAPER`.

## Verified live snapshot (2026-12-25)
- Final: **San Antonio 93 @ New York 91** (quarters 21/33/14/25 vs 18/24/19/30) — ESPN feed.
- Kalshi demo NBA listings for Dec 29 (MIL@OKC, HOU@LAL) opened 21:06:23Z with
  **$0.00 prices / zero volume** → correctly **hard-vetoed (G02)**, 0 bets, full
  reasoning in [reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__shb0e521fd64552440.md](reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__shb0e521fd64552440.md).

## Layout
- `src/` engine (UID-suffixed, Windows-safe names — see `FILE_MANIFEST.json`)
- `dashboard/` GitHub Pages site — **Projection** vs **Bet** surfaces never mixed
- `data/` finals feed, sealed ledger, preregistrations, price-time archive, audit log
- `docs/` hypothesis, gates, staking, weather protocol, limitations/flagged review
- `.github/workflows/` auth-check-first automation (collect / refresh / settle / self-improve / deploy)
- `reports/` trade analysis (main focus), daily props (USD + seconds), parlays, jump watchlist

## Flagged items (manual review)
Open items never block publication but block staking confidence:
[docs/limitations_and_flagged_review__sh511671696d86147b.md](docs/limitations_and_flagged_review__sh511671696d86147b.md)
