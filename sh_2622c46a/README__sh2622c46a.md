# Session pack sh2622c46a — maximum-execution research audit

Claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/213
Branch: `arena/2622c46a-savehumanity` · Scope: **isolated to this directory**
(+ one new test file and one new workflow). Canonical `savehumanity/`, the DB,
dashboard, and shared master-links are read-only inputs here; the integration
agent merges from this pack.

## Hypothesis under test
> Full-game simulation results (two independent estimators) can justify a position
> in sports markets when ≥75% of 10 validation gates pass (hard gates PROVENANCE +
> RISK_LIMITS always required), sized by a standardized 1-unit confidence ladder.

Scientific method: preregistrations already frozen canonically
(`preregistrations` table, 11 strategies) → recompute every stored decision from
its 10 gate rows (compliance audit) → descriptive ablation (pass rates, blocking,
threshold counterfactuals) → sizing Monte Carlo under three explicit truth modes
(`market` = zero-skill null, `blend50`, `model`) → verdict deferred until verified
out-of-sample outcomes exist. Current verified OOS outcomes: **n=0**
(`settlements`=0, `market_resolutions`=0), so no skill/ROI claim is made.

## Contents
| File | Purpose |
|---|---|
| `analysis__sh2622c46a.py` | Pure-stdlib stats: correlations, clean tick/jump derivation, gate recomputation + ablation, tiered staking MC, weather event study, copula parlay pricing. Cross-checked against canonical staking/validation in tests. |
| `run_research__sh2622c46a.py` | Read-only DB audit → all reports below. Run: `python3 sh_2622c46a/run_research__sh2622c46a.py` |
| `probe_live__sh2622c46a.py` | Read-only live probe (ESPN scoreboards, Kalshi DEMO public markets, NWS) for GitHub Actions. |
| `reports__sh2622c46a/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh2622c46a.md` | Every demo trade with entry/exit reasoning, rankings, correlations, ranked questions. |
| `reports__sh2622c46a/DAILY_SLATE_PRICE_TIME__sh2622c46a.md` | 2026-12-28 full-game + props coverage: price USD + seconds-to-close. |
| `reports__sh2622c46a/TIME_PRICE_RESEARCH__sh2622c46a.md` | Time×price: per-ticker correlations, volatility buckets, phantom-jump audit, clean ≥$0.10 list. |
| `reports__sh2622c46a/WEATHER_MARKET_STUDY__sh2622c46a.md` | Forecast-revision event study (seed verdict + frozen live protocol). |
| `reports__sh2622c46a/GATE_ABLATION_AND_STAKING__sh2622c46a.md` | 10-gate catalogues, ablation, threshold counterfactuals, 1-unit MC. |
| `reports__sh2622c46a/SUGGESTIONS_AND_CHANGES__sh2622c46a.md` | Tested experiments E1–E5 with verdicts. |
| `reports__sh2622c46a/LIMITATIONS_AND_FLAGGED_REVIEW__sh2622c46a.md` | Connector limits + flagged items for manual review. |
| `reports__sh2622c46a/dashboard__sh2622c46a.html` | Two-surface dashboard (projection vs gated bet surface, never mixed). |
| `reports__sh2622c46a/SUPREME_MASTER_LINKS_ADDENDUM__sh2622c46a.md` | Links for the integration agent. |
| `tests/test_sh2622c46a_analysis.py` (repo root tests/) | Offline tests for the analysis module. |

Naming: every new file carries `__sh2622c46a` — Windows-safe (no `<>:"/\|?*`,
no trailing dots/spaces), collision-proof across parallel sessions.
