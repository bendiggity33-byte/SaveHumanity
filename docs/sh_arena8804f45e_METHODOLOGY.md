# METHODOLOGY — testing the full-game-simulation hypothesis

**Hypothesis (H1).** A strategy that enters a Kalshi market only when a
full-game simulation of the underlying sport disagrees with the market price
produces positive expected value *after* gates, sizing and settlement costs.

**Null (H0).** Realised ROI of that strategy is ≤ 0, i.e. the simulation adds
nothing beyond the market price.

This document is the pre-specified test. It was written before any real demo
data existed; the fixtures in `data/sample/` are synthetic and cannot confirm
or reject H1 (see §8).

---

## 1. Design

| Element | Specification |
|---|---|
| Unit of analysis | one market (game/moneyline, prop parlay, weather contract) |
| Treatment | trade only when ≥ 75% of the event's 10 gates pass |
| Control | the market price itself (the market's own probability) |
| Design | walk-forward (no look-ahead); every slate scored with data dated *before* that slate |
| Primary metric | realised ROI per unit staked, on the live surface only |
| Secondary metrics | Brier score, log-loss, hit rate, calibration slope, max drawdown |
| Evidence classes | `demo_verified` > `paper_unverified` > `backtest_synthetic` (never pooled for a conclusion) |
| Stopping rule | none — continuous; the pre-registration is frozen per strategy |

## 2. Two independent estimators

**Estimator A — pace-and-efficiency.** Expected margin from offensive/defensive
ratings scaled by pace, plus home-court advantage pinned to the measured
home-win rate:

```
margin_A = ((off_H − def_A) − (off_A − def_H)) × pace/100 + HCA
HCA = Φ⁻¹(home_win_rate) × σ_margin          (NBA: Φ⁻¹(0.548) × 12.5 ≈ 1.51 pts)
```

Home-court advantage is **pinned**, never free-fitted: the input is the
measured league home-win rate, and the conversion to points uses the league
margin standard deviation.

**Estimator B — score-distribution Monte Carlo.** Independent path: resample
each team's raw game scores (last N games), apply a league scoring-drift
correction, add half the HCA to each side, and simulate 12 000 games.
It uses **no efficiency ratings**, so A and B share no fitted parameters.

**Headline signal = disagreement.** `|margin_A − margin_B|` in points is the
primary confidence statistic and the first thing any report shows. The blend,
weighted by measured out-of-sample log-loss, sits underneath it. Presenting a
single blended rating as the headline is explicitly rejected by design.

## 3. Ten validation gates per event

| ID | Gate | Threshold |
|---|---|---|
| G01 | Provenance — official source URL for every input | all present |
| G02 | Freshness — stats ≤ 48 h, schedule ≤ 12 h, injuries ≤ 1 h | all fresh |
| G03 | Sample size | ≥ 8 games per team |
| G04 | **Estimator agreement (headline)** | disagreement ≤ 6 pts |
| G05 | Edge on the purchased side | ≥ 4% |
| G06 | Price sanity + book spread | 5–95 c, spread ≤ 10 c |
| G07 | Liquidity | volume ≥ 50 |
| G08 | Injuries modelled (report diffed, impact applied) | no unresolved status |
| G09 | Risk limits | ≤ 3 u/trade, ≤ 10 u book |
| G10 | Novelty / pre-registration | new hashed pick, pre-registered strategy |
| G11-ADV | Luck advisory (weight 0, does not affect the ratio) | no lean on \|z\| > 2 |

**Decision rule:** `passed / 10 ≥ 0.75` ⇒ TRADE, else NO_TRADE. A gate never
raises: a missing input fails its gate and the reason is recorded verbatim in
the report — that reasoning trail is the point of the ten-gate design.

Gate detail, with reasons and evidence, is in `data/` artefacts and in the
pipeline's `state` JSON; the dashboard's *Gates log* panel renders it.

## 4. 1-unit confidence value betting (standardised by simulation)

```
kelly_raw  = edge × 0.25                       (quarter-Kelly)
quality    = max(0, 1 − disagreement / σ_margin)
raw_units  = kelly_raw × (0.4 + 0.6 × quality)
units      = raw_units / (0.06 × 0.25 × 0.8)   (reference passing edge → 1.00 u)
units      = min(units, 3.0)
```

The reference constant is fixed *a priori* so that a typical passing
(6 % edge, small disagreement) trade is exactly **1 unit**. 1 unit = $100 of
demo bankroll. This makes the stake a deterministic function of the simulation,
not a discretionary number, and it makes cross-strategy ROI directly comparable.

## 5. Parlay pricing — measured ρ vs naive product

Every parlay prints both numbers:

```
P(all k legs) ≈ Π p_i + ρ · C(k,2) · Π p_i · (1 − p̄)
```

`ρ` comes from `RHO_TABLE` (currently documented placeholders, flagged). The
naive product is **never withheld**; withholding it hides exactly the
correlation risk that matters.

## 6. Market-anchored prior

```
w_model ∝ exp(−logloss_model),  w_market ∝ exp(−logloss_market)
p_final  = w_model · p_model + w_market · p_market
```

Weights come from out-of-sample log-loss measured on settled slates, so the
closing line earns weight in proportion to how much better it has actually
been. Until enough settlements exist, the weights are the documented 0.5/0.5
default and are labelled as such.

## 7. Luck, rest, travel, injuries

- **Luck z** = (actual wins − Pythagorean-expected wins) / √(n·p·(1−p)).
  Strategies that lean on a team with |z| > 2 are refused (advisory gate).
- **Rest / B2B / 3-in-4** are computed from the official schedule window.
- **Travel distance** uses sourced arena coordinates (haversine, km).
- **Injuries**: each report is archived with its retrieval timestamp and
  sha256; consecutive reports are diffed for status changes; the diff and the
  revision/retrieval times are shown in the dashboard Injuries banner. Modelled
  impact is currently aggregate points per team; per-player minutes
  redistribution is a listed improvement (S-05), not a claim.

## 8. Evidence rules (why the fixtures cannot prove anything)

1. `backtest_synthetic` rows exist only to prove the *mechanism* runs end to
   end. They are excluded from the H1 conclusion and reported separately.
2. `paper_unverified` rows have no exchange confirmation; they are flagged.
3. Only `demo_verified` rows (order accepted by the demo exchange) count as
   execution evidence, and even they are demo money.
4. Any number whose source could not be fetched is labelled SYNTHETIC and
   appears in *Flagged for Review*.

## 9. Live tracking specification

- One observation = `(utc_epoch_seconds, ticker, yes_price_cents, volume)`.
- Price is modelled as a function of time: OLS slope (c/h), slope z-stat,
  residual σ, range. Used by `TIME-PRICE-DRIFT`.
- Any single-hour move ≥ $0.10 is a **jump**; each jump carries a news *search*
  URL (never an asserted cause) and is marked `unverified_search_url` until a
  human or a later agent attaches a verified article.
- Resolution tracking is yes/no only, and settlement requires a verified
  official final; unverified finals are stamped `FIXTURE-*` and flagged.

## 10. WebSocket plan (runner with egress)

`wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` with the same Ed25519
headers, subscribe to `ticker_v2` for the tracked tickers, append each
`(ts, price, volume)` to `data/tracking/events.json`, and re-run jump detection
incrementally. The sandbox used for this build has no egress to `kalshi.co`,
so `KalshiDemoClient.ws_connect_check()` records reachability only; a stdlib
WebSocket frame reader is specified here rather than faked.

## 11. Analysis outputs (every run)

- TRADE ANALYSIS & STRATEGY RESEARCH (primary surface): headline split by
  evidence class, ROI-ranked strategies, every trade with entry/exit reasoning,
  rejections with concerns, ranking tables (trades / trade type / event type),
  correlation & calibration, weather deep-dive, questions, suggestions,
  limitations, flagged items.
- PRICE × TIME report: price USD and time in seconds for full-game markets and
  props, slope/volatility per series, jumps ≥ $0.10 with news search links.
- Dashboard: projection and bet surfaces strictly separated, ten gates per
  event, ledger verification state, injuries banner with revision + retrieval
  time.

## 12. Self-improvement loop

`score_strategies` → ROI with a crude 95 % interval → status `keep`/`retire`
only when n ≥ 30 → `improvement_suggestions` emits proposals with a test each
→ accepted changes appended to the change log and to
[sh_arena8804f45e_CHANGES.md](sh_arena8804f45e_CHANGES.md). Low performers are retired, not hidden.
