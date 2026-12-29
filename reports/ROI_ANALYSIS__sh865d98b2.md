# ROI ANALYSIS — simple, reproducible, and ranked

_Generated 2026-12-29T06:19:37Z by `python -m savehumanity.roi_ranking` from `data/savehumanity.db` (243 stored signals, sha256 `50cfeb7240e2…`, git `f3b6991`)._

## How to read this (3 rules)

1. **Every ROI table below ranks hypotheses, not realized profit.** With settled demo trades = **0**, no trade has closed at a verified outcome. Model-implied ROI = expected PnL at frozen model probabilities over the real stake the taker would have paid. Treat it as a ranking signal, not a cash expectation.
2. **STABLE is the anti-overfit guard.** A config earns STABLE only when it shows n≥2 per time half with positive mean model-EV in both halves. Unstable configs are never surfaced as top. An ELIGIBLE config additionally needs ≥10 counterfactual bets — triple-digit ROI on a handful of signals is sampling noise, not an edge.
3. **Realized numbers appear only in the ledger section** — actual demo trades with verified outcomes. If a strategy has settled trades, its ROI there is ground truth.

## At a glance

| Line | Number |
|---|---:|
| Stored signals | 243 |
| Signals with a staked outcome | 95 |
| Signals that would emit under today's config | **8** |
| Stake of emitting signals | $46.62 |
| Model-implied ROI of emitting signals | **28.0%** ($13.06) |
| Settled demo trades | **0** (only ground truth) |

### Top signals by model-implied ROI

_Replayed through the exact 1-unit staking ladder + config the live pipeline uses. Ties broken by larger model PnL._

| Rank | Signal (ticker) | Strategy | Stake | Model ROI | Model PnL | Gates | Verdict |
|---:|---|---|---:|---:|---:|---:|:---:|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.50 | **1196.9%** | $29.92 | 9/10 | — |
| 2 | `KXNBAGAME-26DEC29LACIND-LAC` | `SH-STRAT-005-market-slate-neutral-fullga` | $10.00 | **68.9%** | $6.89 | 8/10 | 🟢 EMITS TODAY |
| 3 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.50 | **59.3%** | $1.48 | 8/10 | — |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.50 | **55.3%** | $1.38 | 9/10 | — |
| 5 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.6%** | $0.99 | 7/10 | — |
| 6 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.31 | **48.5%** | $1.12 | 9/10 | — |
| 7 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 8 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 9 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 10 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 11 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 12 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 13 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 14 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 15 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 7/10 | — |
| 16 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 8/10 | — |
| 17 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 7/10 | — |
| 18 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 7/10 | — |
| 19 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | $2.04 | **48.5%** | $0.99 | 7/10 | — |
| 20 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.32 | **41.3%** | $0.96 | 8/10 | — |
| 21 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `SH-STRAT-005-market-slate-neutral-fullga` | $4.80 | **38.3%** | $1.84 | 8/10 | — |
| 22 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.40 | **36.5%** | $0.88 | 7/10 | — |
| 23 | `KXNBAGAME-26DEC29LACIND-LAC` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.24 | **35.1%** | $0.79 | 8/10 | — |
| 24 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `SH-STRAT-005-market-slate-neutral-fullga` | $2.50 | **32.2%** | $0.80 | 8/10 | — |
| 25 | `KXNBAGAME-26DEC31LACCLE-LAC` | `SH-STRAT-005-market-slate-neutral-fullga` | $10.00 | **31.9%** | $3.19 | 8/10 | 🟢 EMITS TODAY |

_Rank #1 is tiny-stake noise (a sub-$0.10-price signal with huge model-implied ROI) — read signal ranks together with stake and the EMITS flag; the config-level table below is the better business view._

### Top strategy configurations by model-implied ROI (STABLE, ≥10 bets)

| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | Stability |
|---|---:|---:|---:|---:|---:|---:|:---:|
| `k9|prov+risk|ev0.0|disNone|px0.0` | 10 | $28.70 | **123.5%** | $35.45 | $0.087 | 19.0% (10) | STABLE |
| `k9|prov+risk|ev0.02|disNone|px0.0` | 10 | $28.70 | **123.5%** | $35.45 | $0.087 | 19.0% (10) | STABLE |
| `k9|prov+risk|ev0.03|disNone|px0.0` | 10 | $28.70 | **123.5%** | $35.45 | $0.087 | 19.0% (10) | STABLE |
| `k9|none-research|ev0.0|disNone|px0.0` | 10 | $28.70 | **123.5%** | $35.45 | $0.087 | 19.0% (10) | STABLE |
| `k9|none-research|ev0.02|disNone|px0.0` | 10 | $28.70 | **123.5%** | $35.45 | $0.087 | 19.0% (10) | STABLE |
| `k9|none-research|ev0.03|disNone|px0.0` | 10 | $28.70 | **123.5%** | $35.45 | $0.087 | 19.0% (10) | STABLE |
| `k5|prov+risk|ev0.05|disNone|px0.0` | 12 | $43.36 | **107.6%** | $46.66 | $0.111 | 12.0% (12) | STABLE |
| `k6|prov+risk|ev0.05|disNone|px0.0` | 12 | $43.36 | **107.6%** | $46.66 | $0.111 | 12.0% (12) | STABLE |
| `k7|prov+risk|ev0.05|disNone|px0.0` | 12 | $43.36 | **107.6%** | $46.66 | $0.111 | 12.0% (12) | STABLE |
| `k8|prov+risk|ev0.05|disNone|px0.0` | 12 | $43.36 | **107.6%** | $46.66 | $0.111 | 12.0% (12) | STABLE |
| `k5|prov+risk|ev0.0|disNone|px0.0` | 19 | $72.41 | **69.1%** | $50.06 | $0.085 | 3.0% (19) | STABLE |
| `k5|prov+risk|ev0.02|disNone|px0.0` | 19 | $72.41 | **69.1%** | $50.06 | $0.085 | 3.0% (19) | STABLE |

_Full sweep (432 configs) + ablation results: `data/strategy_leaderboard__sh4b843912.json` / `reports/STRATEGY_LEADERBOARD__sh4b843912.md`. Hard gates (provenance, risk_limits) are never dropped. Eligible = STABLE **and** ≥10 bets._

### Realized demo ledger (ground truth — settled = 0)

| Strategy | Settled | Closed | Resting/Exec | Paid $ | PnL $ | ROI |
|---|---:|---:|---:|---:|---:|---:|
| `SH-9531E0EA-integrated-cycle-v1` | 0 | 0 | 2 | 0.00 | 0.00 | n/a (settled_n=0) |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 0 | 0 | 7 | 0.00 | 0.00 | n/a (settled_n=0) |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 0 | 2 | 8 | 4.84 | -0.59 | -12.2% |

### Gate pass funnel (stored signals)

| Gate | n | passed | pass % |
|---|---:|---:|---:|
| agreement | 243 | 178 | 73.3% |
| concentration | 243 | 243 | 100.0% |
| edge_ev | 243 | 70 | 28.8% |
| edge_vs_market | 131 | 98 | 74.8% |
| event_integrity | 131 | 131 | 100.0% |
| freshness | 243 | 212 | 87.2% |
| injury_risk | 112 | 112 | 100.0% |
| liquidity | 243 | 107 | 44.0% |
| luck_band | 112 | 112 | 100.0% |
| provenance | 243 | 131 | 53.9% |
| risk_limits | 243 | 52 | 21.4% |
| sample_mc | 243 | 193 | 79.4% |

### How to reproduce

From a clean checkout, offline, no keys:

```bash
pip install -r requirements.txt
python -m savehumanity.roi_ranking --db data/savehumanity.db \
    --out-md reports/ROI_ANALYSIS__sh865d98b2.md \
    --out-json data/roi_analysis__sh865d98b2.json
```

This regenerates this file and its JSON twin from the *current* `data/savehumanity.db`. `generated_at` is wall-clock UTC; `git_commit` is `HEAD` at generation time; `db_sha256` fingerprints the input. To show a trend (not a snapshot), keep the generated artifacts in the repo and diff the `data/roi_analysis__sh865d98b2.json` between cycles.

**Method (frozen, do not change without bumping artifact names):**

- staking: `confidence_tier_units` (High 1.0u / Medium 0.5u / Low 0.25u, 1u = `bankroll_usd * unit_fraction`)
- order sizing: `order_plan` (whole-cent `limit_price`, never spends more than the unit cap, max 500 contracts)
- ROI: `contracts × (model_prob − price − fee_rate·price·(1−price)) / stake` (fee_rate default 0.07 (assumption on price*(1-price); VERIFY vs current Kalshi fee schedule))
- signal-gate status: current emitting config (≥8/10, provenance+risk hard, EV≥0.03, disagreement≤0.15, px≥0.10)
- mark-to-market: latest usable YES price from `usable_yes_price` (live book mid if present, else dead-book last price)

**Limitations:** settled_n=0 (no verified outcomes); ROI columns are model-implied. Market-implied prices and stored model probabilities are unverified against exchanges; some signals are pre-guard v1 replays. Data-quality flags live in `LIMITATIONS_AND_FLAGGED_REVIEW.md`.
