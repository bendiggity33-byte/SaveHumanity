# Suggestions, tests & implemented changes

Review surface for improvement ideas. Rule: a suggestion is implemented only with a test,
and low performers are removed only via a NEW strategy pre-registration (never silent edits).

## Implemented (with evidence)
| # | Change | Why | Test/evidence |
|---|---|---|---|
| S1 | Two independent estimators; disagreement is the headline, blend underneath | Single blended ratings hide model conflict | Dashboard/report headline = disagreement; gate 4 |
| S2 | Home-court pinned to measured home-win rate (shrunk, 20-game prior) | Free-fitted HCA overfits | `schedule.measured_home_court_points`, unit test bounds |
| S3 | Luck z-score gate (\|z\|>1.5 refused) | Pythagorean records outside noise band are luck, not skill | Gate 5, unit test |
| S4 | Market-anchored prior, log-loss weighted once n≥30 settled | Model-only edges decay vs closing line | `ledger.calibration_weights` |
| S5 | Parlay priced with measured rho (Gaussian copula) + naive printed alongside | Independence assumption mis-prices correlated legs | Gate 9, copula unit test, report §5 |
| S6 | 1-unit confidence staking (0.5–2.0 units), Kelly reporting-only | Comparable sizing across leagues/categories | `staking.py`, unit test |
| S7 | Hash-chained tamper-evident ledger + frozen pre-registrations | Retrospective threshold edits must be impossible | `ledger.py`, tamper unit test |
| S8 | Injuries propagate via minutes → replacement production in Estimator B + prop sims | "Out/questionable" must move win probability, not just flag | MC takes status distribution; unit test |
| S9 | Edge-based two-sided selection (back YES or NO side with +edge) | Backing only favourites discards away value | Engine side logic; KC/Duke/SC paper trades |
| S10 | Sample data can only PAPER-trade; live mode hard-blocks non-official provenance | Prevents synthetic data ever reaching an order path | Gate 2 waiver + blocker, engine `exec_mode` |
| S11 | In-game injury swing module (quarter checkpoints, fair-price swing in cents) | Mid-game exits move price between tracker polls; swing quantifies the jump to expect/flag | `ingame.simulate_player_exit`; unit tests (star exit −24.8¢ fair at halftime, close game) |
| S12 | Gate-ablation tooling + persisted eval rejection log + CLV capture at settlement | Threshold decisions need counterfactual evidence, not vibes | `cli ablate` → `reports/gate-ablation__sh-f3b4ae53b822ebb1.md`; `state/evals__sh-d5ea40513a4d99b7.jsonl`; CLV in settlements (sample: +3.0¢ mean) |
| S13 | Native WebSocket streaming client + exit-review flags (informational, v1 hold-to-settle unchanged) | Cron polling misses sub-5-min jumps; exits need evidence before any rule change | `wsfeed.py` + `ws-tracker` workflow; `tracker.evaluate_exit_review`; smoke-tested soft-fail offline |
| S14 | OOS log-loss by source (market/A/B/blend/anchored) inside ablation | Shows whether blending/anchoring actually beats the market line | sample n=2: B 0.488 < blend 0.526 < anchored 0.560 < market 0.644 (provisional) |
| S15 | Time–price structure analytics + weather revision-lag backtest | Futures/forex/perps behaviour differs by structure (drift vs mean-reversion); revision trades live/die by lag | `tracker.time_price_relationship` (sample: NBA drift corr 0.92); `weather.revision_lag_backtest` (sample capture 0.32→0.24 over 0→360 min) |
| S16 | Full-game totals evaluation (model total vs market over-price) + frozen SH-EXIT-v1 paper-exit pre-registration | Moneyline-only leaves totals signals unresearched; exits need a pre-registered rule before they can be tested honestly | totals in report §3/evals (sample LAL-BOS, NYK-MIA); SH-EXIT-v1 frozen in ledger at cycle start |
| S17 | Spread-market evaluation + league field on trades + by-league log-loss + prop signal ranking | Completes ML/total/spread trio; per-league calibration shows where the model actually works | spread in report §3 (anchored-margin inversion); ablation by-league table (sample NBA 0.560, n=2); prop ranking §5 |

## Proposed — test first, then decide (owner: next agent session, see board)
1. **Ablate each gate** on the rejection log once n≥100 settled: remove/keep decision per gate by Δlog-loss. (Question 2 in report §11.)
2. **Per-league HCA pinning** (NBA/NFL/NCAA separately) if measured rates diverge >3 pts.
3. **Continuous travel adjustment replacing the 2,500 km boolean** if ablation shows the boolean discards +EV cross-country spots.
4. **Injury-revision latency decay**: measure edge vs hours-since-revision; tighten gate 7 age limit if decay is steep.
5. **Weather revision-trading rule**: enter when forecast revision ≥1 SD and price gap persists >15 min (needs Actions WS data).
6. **Closing-line value (CLV) tracking** as the primary model-quality metric once live demo prices flow.
7. ~~**PDF text extraction**~~ — DONE: stdlib `ingest.extract_pdf_text` (FlateDecode Tj/TJ), unit-tested; verify layout on first real PDF (L10).

## Removed / rejected ideas
- *Single blended headline rating* — removed by design (S1): hides disagreement.
- *Free-fitted home-court* — removed (S2): overfit risk.
- *Naive-product parlay pricing* — kept ONLY as the printed comparison, never as the price (S5).
- *Restrictions above 75% gate threshold* — config validates required_fraction ∈ [0.70, 0.75]; raising it needs a new pre-registration.
