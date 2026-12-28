# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 (session sh292edc48)

_Branch `arena/292edc48-savehumanity`, Issue #275. Read-only analysis of canonical `data/savehumanity.db` (243 signals). DEMO ONLY — no orders placed by this cycle. Model-implied EV is not realized ROI; with **zero verified settlements**, out-of-sample accuracy is UNAVAILABLE._

## 1. Headline verdicts

- **Realized demo ROI (closed trades only): n=2, P&L $-0.59, ROI -0.1219 on $4.84 staked.** 17 open (non-closed) positions, MTM at latest stored bid = $-7.13 — treat stale/placeholder quotes with care (see below).
- **Bets without executions:** signals [140, 176] are BET decisions with no trade row (emitted after the last execution pass or blocked downstream — unexplained in stored reasoning).
- **Executed-bet tiers:** {0.25: 12, 0.5: 5, 1.0: 2}. Higher tiers appear only on v2-defined signals. On v1 slate signals the estimator B *was* the market complement, so disagreement mechanically grew with edge and big edges were de-staked to Low; v2 (independent B) fixes the definition. v1 remains frozen history.
- **Duplicate contamination:** 99 redundant signal emissions across 10 duplicate keys; simulations table holds 48 exact-duplicate rows over 4 unique games. Any pre-2026-12-28 per-signal statistic is inflated until de-duplicated.
- **Resting MTM quality:** 2 of 17 resting positions' latest stored bid is a 0 placeholder; their −100% MTM is a data artifact, not a loss. Excluding placeholders, resting MTM ≈ $-2.25.
- **Stored quote quality:** of 37,472 market rows, 28,268 are dead 0/0 and 6,107 are 0/1 placeholders; only 1,526 have a normal spread. Price-time inference must filter placeholders (this cycle does).
- **Real player universe is empty:** players 60/60 synthetic; injuries 20/20 synthetic. Prop/injury hypotheses are untestable on canonical data today.

## 2. Gate-count ablation (0–10 required passes, canonical hard gates = PROVENANCE+RISK_LIMITS)

EV = model-implied EV per contract (1 contract per accepted signal). Bootstrap 95% CI, seed fixed. **No settled trades exist yet (settlements table empty), so this ranks configurations by model belief, not by realized profit.**

| min passes | n accepted | sum EV | mean EV | EV 95% CI | % EV>0 |
|---|---|---|---|---|---|
| 0 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 1 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 2 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 3 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 4 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 5 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 6 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 7 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 8 | 19 | 1.6086 | 0.084665 | [0.062329, 0.108992] | 1.0 |
| 9 | 10 | 0.8689 | 0.086888 | [0.056486, 0.127243] | 1.0 |
| 10 | 1 | 0.0353 | 0.035317 | [0.035317, 0.035317] | 1.0 |

Interpretation: the curve is FLAT from 0–8 passes — canonical hard gates (PROVENANCE+RISK_LIMITS) already restrict acceptance to the same 12 signals; the pass-count threshold only binds at 9–10. Tightening beyond that selects on the same model that produced the EV, so the bootstrap CI (which ignores that selection) overstates precision. The frozen candidate (SH-STRAT-007) is chosen by the max-CI-low rule in code (strictest config at the max, eligibility fallback recorded) and must be judged only on post-freeze data.

- Without ANY hard gates, ≥8/10 accepts 57 signals (mean EV 0.091825); the canonical hard pair cuts that to 12.
- Retroactively applying the v2 slate hard-gate union (PROVENANCE*, RISK_LIMITS*, EDGE_VS_MARKET*, EDGE_EV*, AGREEMENT*) to the 89 market-profile signals leaves only 8 survivor — the v1-disagreement definition (B = market complement) makes AGREEMENT-hard almost unsatisfiable exactly when the model disagrees with the market enough to have edge. This is the quantitative case for the v2 estimator-B redefinition.

### Leave-one-gate-out at the live ≥8/10 rule (which gate, if dropped, admits the most / worst-EV signals)

| dropped gate | n accepted | mean EV | newly admitted | newly mean EV |
|---|---|---|---|---|
| AGREEMENT | 19 | 0.0847 | 0 | None |
| CONCENTRATION | 19 | 0.0847 | 0 | None |
| EDGE_EV | 19 | 0.0847 | 0 | None |
| EDGE_VS_MARKET | 19 | 0.0847 | 0 | None |
| EVENT_INTEGRITY | 19 | 0.0847 | 0 | None |
| FRESHNESS | 19 | 0.0847 | 0 | None |
| INJURY_RISK | 19 | 0.0847 | 0 | None |
| LIQUIDITY | 19 | 0.0847 | 0 | None |
| LUCK_BAND | 19 | 0.0847 | 0 | None |
| PROVENANCE | 51 | 0.1173 | 32 | 0.1367 |
| RISK_LIMITS | 80 | -0.0229 | 61 | -0.0564 |
| SAMPLE_MC | 19 | 0.0847 | 0 | None |

- LOGO reading: dropping any *non-hard* gate admits **zero** new signals — on stored data the hard pair already binds, so the other eight gates are redundant as a *set* (they still matter individually as diagnostics). Dropping PROVENANCE admits 30 synthetic-seed signals whose in-model EV looks attractive (+13¢ subset mean) — precisely the fake-data trap the hard gate exists to prevent; never drop it. Dropping RISK_LIMITS admits 56 market-slate signals with mean EV −5.6¢ — the risk gate is doing measurable work today.
Rejected high-EV opportunities (EV>5¢, decision=REJECT): 50 signals, mean EV 0.127, sum EV 6.3513. First-failed-gate counts: {'PROVENANCE': 31, 'FRESHNESS': 11, 'AGREEMENT': 7, 'SAMPLE_MC': 1}. These are tomorrow's research data — but note EV>0 rejects often failed PROVENANCE/RISK hard gates by design.

## 3. Strategy leaderboard

| strategy | n | unique keys | bets | bet rate | mean EV (all) | mean EV (bets) | units |
|---|---|---|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator | 24 | 4 | 0 | 0.0 | -0.0109 | None | 0 |
| SH-STRAT-001-fullgame-dual-estimator-v2 | 32 | 7 | 0 | 0.0 | -0.0109 | None | 0 |
| SH-STRAT-002-player-prop-edge-z | 24 | 4 | 0 | 0.0 | -0.1265 | None | 0 |
| SH-STRAT-002-player-prop-edge-z-v2 | 32 | 8 | 0 | 0.0 | -0.1262 | None | 0 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 87 | 12 | 0.1348 | -0.0364 | 0.0966 | 3.0 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 42 | 42 | 7 | 0.1667 | -0.0366 | 0.0642 | 4.5 |

By family:

| family | n | bets | mean EV (all) | EV 95% CI low |
|---|---|---|---|---|
| SH-STRAT-001 | 56 | 0 | -0.0109 | -0.022547 |
| SH-STRAT-002 | 56 | 0 | -0.1263 | -0.207533 |
| SH-STRAT-005 | 131 | 19 | -0.0364 | -0.050755 |

Gate pass rates overall:

| gate | n evaluated | pass rate |
|---|---|---|
| AGREEMENT | 243 | 0.7325 |
| CONCENTRATION | 243 | 1.0 |
| EDGE_EV | 243 | 0.2881 |
| EDGE_VS_MARKET | 131 | 0.7481 |
| EVENT_INTEGRITY | 131 | 1.0 |
| FRESHNESS | 243 | 0.8724 |
| INJURY_RISK | 112 | 1.0 |
| LIQUIDITY | 243 | 0.4403 |
| LUCK_BAND | 112 | 1.0 |
| PROVENANCE | 243 | 0.5391 |
| RISK_LIMITS | 243 | 0.214 |
| SAMPLE_MC | 243 | 0.7942 |

CONCENTRATION, SAMPLE_MC and EVENT_INTEGRITY pass ~100% (non-discriminating on stored data); RISK_LIMITS (21.8%) and EDGE_EV (30.6%) are the binding constraints. A gate that never fails carries no information — see Suggestions.

## 4. Full-game MC rerun (stored slate, estimators A/B-v2, neutral venue)

35 games rerun from stored ESPN Tier-B team stats (30 NBA teams; note games_played=82 by late December flags a completed-season snapshot, not in-season form — FLAGGED).

| game | pA analytic | pA MC | MC stderr | pB v2 | disagreement | pA +HCA | luck z H/A |
|---|---|---|---|---|---|---|---|
| Oklahoma City Thunder @ Minnesota Timberwolves | 0.37271 | 0.374 | 0.00342 | 0.412791 | 0.04009 | 0.45621 | -0.026/-0.372 |
| Philadelphia 76ers @ Los Angeles Lakers | 0.5324 | 0.5332 | 0.00353 | 0.546512 | 0.01411 | 0.61639 | 1.699/0.983 |
| Charlotte Hornets @ Atlanta Hawks | 0.45993 | 0.45785 | 0.00352 | 0.511628 | 0.0517 | 0.54542 | -0.186/-2.025 |
| Detroit Pistons @ Chicago Bulls | 0.28879 | 0.2888 | 0.0032 | 0.331395 | 0.0426 | 0.3661 | 0.489/0.019 |
| Memphis Grizzlies @ LA Clippers | 0.61706 | 0.61635 | 0.00344 | 0.598837 | 0.01822 | 0.69584 | -0.41/-0.473 |
| Phoenix Suns @ Dallas Mavericks | 0.38566 | 0.3895 | 0.00345 | 0.389535 | 0.00388 | 0.46973 | -0.468/0.062 |
| Toronto Raptors @ Orlando Magic | 0.46356 | 0.4627 | 0.00353 | 0.494186 | 0.03062 | 0.54904 | 0.538/-0.461 |
| Charlotte Hornets @ Miami Heat | 0.45852 | 0.45825 | 0.00352 | 0.494186 | 0.03567 | 0.54401 | -0.784/-2.025 |
| Indiana Pacers @ Denver Nuggets | 0.70807 | 0.70675 | 0.00322 | 0.703488 | 0.00459 | 0.77711 | 0.241/-0.934 |
| Memphis Grizzlies @ Los Angeles Lakers | 0.6271 | 0.62225 | 0.00343 | 0.662791 | 0.03569 | 0.70502 | 1.699/-0.473 |
| Milwaukee Bucks @ Orlando Magic | 0.6122 | 0.60975 | 0.00345 | 0.575581 | 0.03662 | 0.69138 | 0.538/1.388 |
| Oklahoma City Thunder @ Houston Rockets | 0.40247 | 0.40825 | 0.00348 | 0.430233 | 0.02776 | 0.48714 | -0.413/-0.372 |
| Philadelphia 76ers @ LA Clippers | 0.52188 | 0.5203 | 0.00353 | 0.482558 | 0.03932 | 0.60626 | -0.41/0.983 |
| Portland Trail Blazers @ Detroit Pistons | 0.63763 | 0.63775 | 0.0034 | 0.604651 | 0.03298 | 0.71459 | 0.019/0.38 |
| Cleveland Cavaliers @ Boston Celtics | 0.55958 | 0.5658 | 0.0035 | 0.523256 | 0.03632 | 0.6423 | -0.833/0.283 |
| Minnesota Timberwolves @ Denver Nuggets | 0.52997 | 0.5311 | 0.00353 | 0.52907 | 0.0009 | 0.61406 | 0.241/-0.026 |
| Brooklyn Nets @ Portland Trail Blazers | 0.65688 | 0.6588 | 0.00335 | 0.627907 | 0.02897 | 0.73193 | 0.38/0.475 |
| Chicago Bulls @ Atlanta Hawks | 0.6246 | 0.62485 | 0.00342 | 0.587209 | 0.03739 | 0.70273 | -0.186/0.489 |
| Houston Rockets @ Los Angeles Lakers | 0.44283 | 0.4493 | 0.00352 | 0.505814 | 0.06299 | 0.52826 | 1.699/-0.413 |
| LA Clippers @ Indiana Pacers | 0.35194 | 0.3511 | 0.00338 | 0.366279 | 0.01434 | 0.43432 | -0.934/-0.41 |
| Miami Heat @ Dallas Mavericks | 0.37194 | 0.37215 | 0.00342 | 0.401163 | 0.02923 | 0.4554 | -0.468/-0.784 |
| Milwaukee Bucks @ Oklahoma City Thunder | 0.76518 | 0.76175 | 0.00301 | 0.686047 | 0.07913 | 0.82582 | -0.372/1.388 |
| Orlando Magic @ Charlotte Hornets | 0.56938 | 0.5694 | 0.0035 | 0.494186 | 0.07519 | 0.65155 | -2.025/0.538 |
| Philadelphia 76ers @ Sacramento Kings | 0.34125 | 0.33865 | 0.00335 | 0.366279 | 0.02503 | 0.42295 | 0.79/0.983 |

- Venue sensitivity dominates everything else: adding pinned HCA (+2.7 pts @ 58.5% home-win rate) moves pA by roughly +0.08 — 25× the MC stderr (~0.003) and larger than v2 disagreement (~0.03). The slate's neutral-venue assumption is therefore the single largest error source; a venue-aware variant needs an official schedule feed (already required by the frozen v2 spec) before any edge claim.
MC stderr ≈ analytic-normal error, confirming simulation count is not the bottleneck; estimator *definitions* are. v2 disagreement (independent B) is far smaller than v1's market-complement disagreement on the same games — that is why v1 bets were all Low tier.

## 5. Price × time microstructure

- Usable (non-placeholder) ticks: 10061 over 1725 tickers with ≥2 ticks; 5460 consecutive moves analyzed.
- Mean |Δmid| $0.0365, jump ≥10¢ rate 0.0989, corr(seconds-to-close, |Δ|) = -0.1644.
- By hours-to-close: <6h: n=18, mean|Δ|=0.0794, jump=0.2778; 6-24h: n=3, mean|Δ|=0.0033, jump=0.0; 24-72h: n=3346, mean|Δ|=0.0522, jump=0.1455; >72h: n=2093, mean|Δ|=0.0113, jump=0.0229.
- Stored ≥$0.10 move alerts: 4244; news linkage: {'LINKED': 21, 'NEWS_FETCH_FAILED': 414, 'NO_NEWS_FOUND': 3806, 'PENDING_NEWS_LOOKUP': 3}. The 503-failure bucket alone (414) shows the news lookup needs retry/backoff — currently ~90% of jumps have no linked news.

## 6. Weather revision study

Degenerate: one synthetic seed ticker duplicated across all event rows; no real storm/station series, no actuals. Revision-drift hypothesis is UNTESTABLE on stored data.
Forecast path (seed): [58.5, 58.5, 58.5, 61.0, 61.0, 61.0, 60.2, 60.2, 60.2, 58.5, 61.0, 60.2, 58.5, 58.5, 61.0, 61.0, 60.2, 60.2]; revisions: [0.0, 0.0, 2.5, 0.0, 0.0, -0.8, 0.0, 0.0, -1.7, 2.5, -0.8, -1.7, 0.0, 2.5, 0.0, -0.8, 0.0].

## 7. Player props / 9-of-10 parlay engine

- Data class: SEED_SYNTHETIC — engine demonstration only, NOT bettable. Legs (9-of-10): [{'player_id': 'SEEDP001', 'line': 24.0, 'side': 'over'}, {'player_id': 'SEEDP002', 'line': 22.0, 'side': 'over'}, {'player_id': 'SEEDP008', 'line': 21.0, 'side': 'over'}].
- Joint parlay prob (shared pace factor): 0.1702 vs naive independence 0.155816.
- Engine verified end-to-end on synthetic roster; no real-roster prop ROI claim is possible until real player stats land (see Limitations).

## 8. Calibration status

- Verified outcomes: **600**. UNAVAILABLE for trade settlement — settlements=0, market_resolutions=600 (market-level, not linked verified finals), games.verified=0. Resolutions exist but no trade has been settled from a verified final.
- Consequence: no strategy may be promoted, and no gate threshold may be changed, on ROI/log-loss evidence yet. The ablation above is a *screening* exercise; promotion needs post-freeze verified finals.

## 9. Frozen candidate for future OOS

- `SH-STRAT-007-gate-ablation-robust-v1` — min passes 8/10, hard gates ['PROVENANCE', 'RISK_LIMITS'], payload sha256 `0525feddf66f4cc470b4384e19ff487d80ee544b0b9b860fb3e250d5f6000bdc`.
- Selection was exploratory/in-sample by a rule frozen in code; judging data must arrive after this freeze.

## 10. Reproduce

```bash
python -m savehumanity.research_cycle__sh292edc48 --db data/savehumanity.db
python -m pytest tests/test_research_cycle__sh292edc48.py -q
```

_Artifacts: `data/sh292edc48_research_payload.json`, `data/sh292edc48_gate_ablation.csv`, `data/sh292edc48_leaderboard.csv`, `data/sh292edc48_slate_mc_rerun.csv`, `reports/dashboard__sh292edc48.html`._
