# SaveHumanity SH2 — Self-Improving Research & Demo-Trading System

Autonomous, **Kalshi DEMO account only** research/trading system. It collects
official sports data (NBA, NFL, NCAAF, NCAA men's & women's basketball) and
Kalshi demo markets across every universe (sports, weather, culture, crypto,
elections, politics, tech/science, mentions, economics, commodities, finance,
companies, perps, invest), runs Monte-Carlo full-game simulations from two
independent estimators, evaluates **10 validation gates per event** (a trade
requires ≥75% of applicable gates passed, essential gates G2/G7 positively
passing, and hard gate G10 always passing), sizes positions with a
**standardized 1-unit confidence system**, places idempotent demo orders,
settles from official finals, and writes a detailed trade-analysis report for
every trade and every rejection.

**Start here:** [`SUPREME_MASTER_RESEARCH_LINKS.md`](SUPREME_MASTER_RESEARCH_LINKS.md)
links every file. Key docs:
`scientific_method_and_hypothesis_sh26ad35d317d9ce5e5.md` ·
`limitations_and_review_log_sh2965a22b840fcc37c.md` ·
`project_board_and_agent_coordination_sh2f1aef7046f3b9c5b.md` ·
`suggestions_and_changes_log_sh26f1100d18c2c5ee7.md`

## Run it

```bash
python3 -m unittest discover -s tests                 # 24 tests, stdlib only
python3 src/run_pipeline_sh2e0bb46dd28ff7bf0.py --dry-run
python3 src/run_pipeline_sh2e0bb46dd28ff7bf0.py --auth-check-only   # needs secrets below
```

GitHub Actions (after merge to `main`): `cycle.yml` runs every 15 min
(24/7 price-vs-time tracking + demo trading), `daily-settle-and-pages.yml`
settles/verifies daily and deploys Pages, `kalshi-auth-check.yml` is the
read-only Ed25519 auth check. Required repo secrets (demo account only):
`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`. Trading additionally requires
`KALSHI_TRADING_ENABLED=1` (already set in the cycle workflow; the code
refuses any non-demo base URL regardless).

## Design invariants

- Demo-only enforced in code (`assert_demo_only`), never real money.
- Two independent estimators; **their disagreement is the headline**, the
  blend is printed underneath. Home advantage is pinned to the measured
  home-win rate, not freely fitted. Luck z-scores refuse trades leaning on
  a team outside the ±2 noise band.
- Tamper-evident hash-chained ledger; picks sealed (hashed) before tip and
  verified after settlement; strategies pre-registered before their first bet.
- Dashboard strictly splits **PROJECTION** (safe to publish) from **BET**
  (gated) surfaces.
- Parlays priced with measured rho (Gaussian copula) with the naive product
  always printed next to it.
- Every file (except platform-mandated names) uses a Windows-safe SH2 unique
  name: `<slug>_sh2<sha256-16>` — see `src/core_naming_sh29aa02aff62bd028a.py`.
- If a feed/credential is unavailable the cycle logs it and continues;
  synthetic offline fixture data is labelled and can never pass freshness.
