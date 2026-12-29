# TRADE ANALYSIS & STRATEGY RESEARCH — v4 max-exec (session a4989387)

_Generated 2026-12-29T02:45:47.424457+00:00 · read-only vs `data/savehumanity.db` · Kalshi DEMO only · every figure below is computed from stored rows; model-implied ROI is labelled as such._

## 0. Verdict in one paragraph

- Stored signals: 243 (BET stored: 19); signals with a stored resolution: **0** — realized signal ROI remains unmeasurable until the collector persists outcomes on signal tickers.
- Resolutions stored: 600, of which usable pre-settlement price on **3** — market calibration on resolved markets is n=3. This is the #1 data defect to fix (R1).
- Demo book: -0.59 USD realized on closed trades; 17 open, MTM +0.65 USD on 17 covered (exposure marking, fills unverified).
- Extended gate grid (648 configs): 513 admit ≥1 bet, 261 walk-forward stable, 50 eligible (stable & n≥10). None is promoted on model-implied ROI (settled_n=0).

## 1. Database audit (coverage & integrity)

| Table | Rows |
|---|---|
| games | 41 |
| ingestions | 56 |
| injuries | 20 |
| injury_diffs | 0 |
| ledger | 1922 |
| limitations_log | 109 |
| market_resolutions | 600 |
| markets | 37472 |
| meta | 1 |
| player_game_stats | 0 |
| players | 60 |
| portfolio_snapshots | 14 |
| preregistrations | 11 |
| price_moves | 4244 |
| price_ticks | 39966 |
| research_log | 0 |
| settlements | 0 |
| signals | 243 |
| simulations | 56 |
| sqlite_sequence | 15 |
| suggestions | 14 |
| team_abbreviations | 30 |
| team_stats | 42 |
| trades | 19 |
| validation_gates | 2430 |
| weather_actuals | 0 |
| weather_events | 6 |
| weather_revisions | 18 |

- Markets with a usable YES price: 3400/37472 (9.1%); dead-book rows 34375.
- Verified games: 0 (all finals unverified ⇒ no verified-label calibration anywhere in this cycle).
- Simulations with NULL estimator_c: 56/56 (see §2).
- Price moves with a news URL: 21/4244 (21/4244 in jump table).

## 2. Estimator C backfill (read-only recomputation)

- Recomputed C for 56/56 stored simulations (0 skipped, unmapped seed teams); stored estimator_c non-null: 0.
- Mean disagreement: A-B 0.1837, A-C 0.073, B-C 0.1776; mean 3-way max-pairwise 0.2171 vs legacy A-B — the third estimator widens the honest confidence interval wherever it disagrees with both (by construction of max-pairwise).
- C shares PF/PA inputs with A (weaker independence than B-vs-either); WINPCT_LOGIT_SLOPE=3.0 remains a flagged prior pending verified finals.

## 3. Simulation sweep (seed slate, injury scenarios)

- 168 runs: 28 unordered seed-NBA pairs × 3 scenarios (healthy / home-star OUT / away-star OUT) × 2 seeds × 6000 sims. Labelled SEED_SYNTHETIC method evidence. `injury_swing_home_win` is the ANALYTIC normal-approx swing inside `simulate_game` (with- vs without-injury expected points), not an MC frequency difference — it is seed-independent by construction.
| Scenario | n | Mean injury swing | Max | Share > 0.10 (gate) |
|---|---|---|---|---|
| home_star_out | 56 | 0.1195 | 0.1345 | 1 |
| away_star_out | 56 | 0.1102 | 0.1342 | 0.6071 |
- Corr(star ppg share, injury swing) = 0.7493 (bigger stars ⇒ bigger swings, as the minutes-redistribution model intends).

### MC convergence (empirical across-seed SD vs theory)

| Matchup | n_sims | Seeds | Mean p_b_sim | Empirical SD | Theory SD | Ratio |
|---|---|---|---|---|---|---|
| Aurora Aces vs Bay City Mariners | 500 | 8 | 0.4858 | 0.0215 | 0.02235 | 0.96 |
| Aurora Aces vs Bay City Mariners | 2000 | 8 | 0.4919 | 0.00902 | 0.01118 | 0.81 |
| Aurora Aces vs Bay City Mariners | 8000 | 6 | 0.4886 | 0.00567 | 0.00559 | 1 |
| Aurora Aces vs Bay City Mariners | 20000 | 4 | 0.4848 | 0.0029 | 0.00353 | 0.82 |
| River City Racers vs Aurora Aces | 500 | 8 | 0.3952 | 0.014 | 0.02186 | 0.64 |
| River City Racers vs Aurora Aces | 2000 | 8 | 0.402 | 0.01008 | 0.01096 | 0.92 |
| River City Racers vs Aurora Aces | 8000 | 6 | 0.3967 | 0.00566 | 0.00547 | 1 |
| River City Racers vs Aurora Aces | 20000 | 4 | 0.3917 | 0.00191 | 0.00345 | 0.55 |

- Parlay probe (Aurora Aces (home) vs Bay City Mariners, 12 legs @ season-ppg lines, n=8000): measured joint 0.000875 (7 joint hits — ratio vs naive is correspondingly noisy) vs naive independence product 0.000234353 — shared pace factor induces positive correlation, so independence underprices same-game overs parlays.

## 4. Real-NBA slate: estimators A/C vs market

- 35 MK-KXNBAGAME events with ESPN stats (0 without a usable market price); mean |gap| A-market 0.1926, C-market 0.1937; mean signed gap A -0.1083, C -0.1022 (HCA pinned at HWR=0.4483 from 29 feed games; small-n — see hwr_note in payload; standings W/(W+L)≡0.5 must never be used).
- ⚠ ESPN team_stats snapshot is a completed 82-game season (games_played=82 for all 30 teams) — ratings prior, NOT in-season form; see LIMITATIONS L25 lineage.

## 5. Gate-pass analysis (all stored signals)

| Gates passed | n | Stored BETs | Mean model p | Mean price | Mean EV/contract | Mean |model−price| |
|---|---|---|---|---|---|---|
| 4/10 | 1 | 0 | 0.552 | 0.61 | -0.0747 | 0.058 |
| 5/10 | 22 | 0 | 0.4274 | 0.5268 | -0.1158 | 0.1084 |
| 6/10 | 83 | 0 | 0.408 | 0.5504 | -0.1588 | 0.1559 |
| 7/10 | 80 | 0 | 0.5707 | 0.5784 | -0.0237 | 0.0735 |
| 8/10 | 47 | 9 | 0.5514 | 0.4421 | 0.0929 | 0.1233 |
| 9/10 | 9 | 9 | 0.4063 | 0.3 | 0.0926 | 0.1063 |
| 10/10 | 1 | 1 | 0.4622 | 0.41 | 0.0353 | 0.0523 |

Cohorts:

- **v1**: n=137, stored BETs=12, mean EV -0.0477, mean model 0.4906, mean price 0.5224.
- **v2**: n=106, stored BETs=7, mean EV -0.0559, mean model 0.4933, mean price 0.5327.
- **market-slate-005**: n=131, stored BETs=19, mean EV -0.0364, mean model 0.4904, mean price 0.5115.

Gate funnel (pass rate):

| Gate | n present | Passed | Pass % |
|---|---|---|---|
| agreement | 243 | 178 | 73 |
| concentration | 243 | 243 | 1e+02 |
| edge_ev | 243 | 70 | 29 |
| edge_vs_market | 131 | 98 | 75 |
| event_integrity | 131 | 131 | 1e+02 |
| freshness | 243 | 212 | 87 |
| injury_risk | 112 | 112 | 1e+02 |
| liquidity | 243 | 107 | 44 |
| luck_band | 112 | 112 | 1e+02 |
| provenance | 243 | 131 | 54 |
| risk_limits | 243 | 52 | 21 |
| sample_mc | 243 | 193 | 79 |

## 6. Extended gate grid (entry-price & model-gap axes)

Emitting configuration replayed on the current 243 signals: n_bets=8, stake $46.62, model-implied ROI 28% (hypothesis only — settled signal outcomes = 0).
Grid: 648 configs, 513 with ≥1 bet, 261 stable, 50 eligible. Top-10 table is in `STRATEGY_LEADERBOARD__a4989387.md`. Hard gates are structural in every config.

## 7. Open demo trades: MTM + exit replay

- Open exposure $67.47 across 17 trades; MTM +0.65 USD (17 priced). Replay actions: {'HOLD/HOLD': 13, 'EXIT/STOP_LOSS': 1, 'EXIT/THESIS_INVALIDATED': 2, 'EXIT/HARD_STOP': 1}.
- MTM uses `usable_yes_price` (never the stored mid — the L31 dead-book defect). Exit replay is hypothetical: no orders are sent by this research cycle.

| Trade | Ticker | Status | Entry | Now (held) | MTM $ | Replay |
|---|---|---|---|---|---|---|
| #3 | KXNBAGAME-26DEC26PHXDAL-PHX | executed | 0.36 | 0.42 | 0.36 | HOLD/HOLD |
| #4 | KXNBAGAME-26DEC26MEMLAC-LAC | executed | 0.25 | 0.235 | -0.15 | HOLD/HOLD |
| #5 | KXNBAGAME-26DEC26CHAATL-CHA | executed | 0.37 | 0.335 | -0.21 | HOLD/HOLD |
| #6 | KXNBAGAME-26DEC27PHILAC-LAC | executed | 0.29 | 0.185 | -0.84 | EXIT/STOP_LOSS |
| #7 | KXNBAGAME-26DEC27CHAMIA-CHA | executed | 0.35 | 0.99 | 4.5 | EXIT/THESIS_INVALIDATED |
| #8 | KXNBAGAME-26DEC27MILORL-MIL | executed | 0.27 | 0.01 | -2.3 | EXIT/HARD_STOP |
| #9 | KXNBAGAME-26DEC27OKCHOU-OKC | executed | 0.29 | 0.305 | 0.12 | HOLD/HOLD |
| #10 | KXNBAGAME-26DEC28CLEBOS-CLE | executed | 0.21 | 0.235 | 0.27 | HOLD/HOLD |
| #11 | KXNBAGAME-26DEC28MINDEN-MIN | executed | 0.35 | 0.345 | -0.07 | HOLD/HOLD |
| #12 | KXNBAGAME-26DEC29MIADAL-MIA | executed | 0.47 | 0.465 | -0.05 | HOLD/HOLD |
| #13 | KXNBAGAME-26DEC29PHISAC-SAC | executed | 0.24 | 0.235 | -0.1 | HOLD/HOLD |
| #14 | KXNBAGAME-26DEC29LACIND-LAC | executed | 0.25 | 0.245 | -0.2 | HOLD/HOLD |
| #15 | KXNBAGAME-26DEC31MILATL-MIL | executed | 0.28 | 0.27 | -0.17 | HOLD/HOLD |
| #16 | KXNBAGAME-26DEC31ORLIND-ORL | executed | 0.5 | 0.48 | -0.2 | HOLD/HOLD |
| #17 | KXNBAGAME-26DEC31LACCLE-LAC | executed | 0.25 | 0.245 | -0.2 | HOLD/HOLD |
| #18 | KXNBAGAME-26DEC29MIADAL-DAL | resting | 0.45 | 0.445 | -0.03 | EXIT/THESIS_INVALIDATED |
| #19 | KXNBAGAME-26DEC29MIADAL-MIA | resting | 0.47 | 0.465 | -0.02 | HOLD/HOLD |

## 8. Price jumps ≥ $0.10

- 4244 moves; mean |move| 0.44; 77.6% originate from a sub-$0.10 price (one-tick noise dominates the jump table); news URL on 21 (0.5%).
- Resolved-ticker subset: 0 moves, direction matches outcome in None — tiny-n diagnostic, not a momentum claim.

## 9. Resolutions: base rates & calibration coverage

- 600 resolutions; with market row 76; with usable price 3; with ticks 2. Market-vs-outcome calibration n=3.
- YES-per-event distribution (events with market rows): {'0': 1, '1': 36} across 37 events — leg-level YES rates by category reflect event structure (one winner among many legs), not mispricing.

| Category | n | YES | YES rate |
|---|---|---|---|
| Other | 454 | 212 | 0.467 |
| Esports | 66 | 24 | 0.3636 |
| Crypto | 46 | 0 | 0 |
| NFL | 16 | 0 | 0 |
| NBA | 12 | 2 | 0.1667 |
| NHL | 3 | 0 | 0 |
| Perps/Futures | 3 | 1 | 0.3333 |

## 10. Lessons & rejected opportunities

- Every rejected signal is research data: the gate funnel (§5) shows which gates bind; the extended grid (§6) prices relaxing each axis *in model space only*. Relaxations that admit incident-era penny bets are rejected by the walk-forward stability + entry-price axes, not by taste.
- The two closed demo trades (-$1.25 / +$0.66) remain the only realized demo PnL; both exits were thesis/stop-driven, validating the exit discipline's existence while underscoring penny-tick noise (trade #1).
- No strategy is promoted, retired, or re-thresholded by this cycle: settled signal outcomes = 0 blocks every promotion gate by design.
- Stored-BET-without-trade block (extends L25): 2 signals — #140 (10/10, KXNBAGAME-26DEC26TORORL-TOR), #176 (8/10, KXNBAGAME-26DEC29LACIND-LAC); #140 passed all 10 gates yet never traded — the downstream reason is not recorded on the signal row (R6).
## 11. Recommendations (implemented or filed)

R1. Collector: persist last usable price + final tick at settlement sweep (unblocks market calibration; owner = collector workflow).
R2. Persist estimator_c at simulation time (pipeline already computes it; stored rows show 0/56 — backfill path now provided read-only here).
R3. Persist signal outcomes: join resolutions onto signal tickers in the settle step so realized gate ROI replaces model-implied ROI.
R4. Refresh ESPN team_stats in-season (games_played=82 snapshot misuse flagged in §4) before any A/C-vs-market claim is acted on.
R5. Keep emitting guards frozen (min entry $0.10, gap ≤0.20, hard provenance+risk) until R1–R3 produce settled evidence.
R6. Persist the downstream block reason on every stored BET that does not become a trade (see §10 listing) — decision→order audit gap.
