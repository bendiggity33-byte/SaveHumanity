# SaveHumanity — self-improving gated research & trading system

A research-first system that turns full-game Monte Carlo simulations into
**gated, logged, demo-only** Kalshi trades — and learns from every accept
*and* every rejection. The main output is not predictions; it is the
**Trade Analysis & Strategy Research report** with reasoning for every
decision, ROI by event type, correlations, lessons, and open questions.

> **Kalshi DEMO only.** Real-money trading is hard-disabled in code
> (`ALLOW_REAL_MONEY = False`, non-demo hosts refused). Never put real keys here.

<!-- ROI-FRONT-PAGE:START -->
## START HERE — ROI at a glance

_Generated from committed artifacts (`data/roi_rankings__sh6cae3694.json`, `data/roi/signal_roi_latest.json`) by `python3 -m savehumanity.roi_front_page`. Data run: 2026-12-29T15:50:04Z (UTC). Kalshi **demo** only — no real money._

**Bottom line.** Across **63 settled signals** (16 games, 31 tickers), one contract each made **-$1.65** on $31.70 of entry cost: ROI **-5.2%**, p=0.656. The 1-unit ladder replay gives **+11.9%** on 24 staked bets; BET: +27.7% on 12 staked bets (n=12); REJECT: -4.0% on 12 staked bets (n=51). Gate configurations: **0 of 144 STABLE**, **0 Bonferroni-significant**. Groups with n≥30 and p<0.05: **0**. **No ROI here is evidence of an edge yet** — every row is a hypothesis to test out of sample.

**How to read the tables.** `n` = settled signals with a verified YES/NO outcome. `Staked` = bets the 1-unit confidence ladder would have funded. **ROI** = net P&L ÷ entry cost (contracts × entry price). The fee, an ASSUMED 7%×price×(1−price) per contract, is charged inside the P&L and not added to the denominator (`signal_roi` adds it to the denominator, which moves its one-contract ROI by a few tenths of a point; see §8). **DIRECTIONAL** = fewer than 30 settled signals: a hypothesis, never evidence. `p` = two-sided t-test that the average one-contract P&L is zero (shown for n≥30 only). Full method: `reports/ROI_ANALYSIS.md`.

### 1. Headline — what happened vs what would have happened

| Lens | What it measures | n | Wins | Cost | Net P&L | ROI | Read it as |
|---|---|---:|---:|---:|---:|---:|---|
| R1 | Recorded demo trades (closed, exit P&L stored) | 5 | — | $14.71 | +$5.95 | +40.5% | actual, tiny sample |
| R2 | Same demo trades held to settlement (counterfactual) | 12 | 5 | $30.92 | +$8.52 | +27.6% | what they would have made |
| R3 | Signals the system marked BET, replayed at settlement (1-unit ladder) | 12 | 5 | $30.91 | +$8.57 | +27.7% | the system's own picks |
| R4 | Every settled signal, replayed through the same ladder | 63 | 31 | $61.73 | +$7.34 | +11.9% | all decisions |
| R5 | Baseline: one contract per settled signal, no ladder | 63 | 31 | $31.70 | -$1.65 | -5.2% | p=0.656 (two-sided t) |

R1 is literal demo profit; R2 re-prices the same trades at settlement; R3/R4 are what the staking ladder would have done; R5 is the unit-free baseline. Never mix them.

### 2. Strategies ranked by ROI

| Rank | Strategy | n | Staked | Win % | Net P&L | ROI | p | Verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 22 | 49.2% | +$3.52 | +6.8% | 0.660 | RANKED (n≥30) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2 | 50.0% | +$3.82 | +39.4% | — | DIRECTIONAL (n<30) |

### 3. Best signals ranked by ROI — top 10 of 63 settled

| Rank | Signal | Date | Ticker | Decision | Gates | Entry | Exit (settle) | Contracts | Net P&L | ROI | Result |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | #106 | 2026-12-26 | `KXNBAGAME-26DEC27OKCHOU-OKC` | BET | 8/10 | $0.29 | $1.00 | 8 | +$5.56 | +239.9% | WIN |
| 2 | #153 | 2026-12-26 | `KXNBAGAME-26DEC27CHAMIA-CHA` | REJECT | 8/10 | $0.30 | $1.00 | 8 | +$5.48 | +228.4% | WIN |
| 3 | #156 | 2026-12-26 | `KXNBAGAME-26DEC27OKCHOU-OKC` | REJECT | 7/10 | $0.30 | $1.00 | 8 | +$5.48 | +228.4% | WIN |
| 4 | #202 | 2026-12-28 | `KXNBAGAME-26DEC28MINDEN-MIN` | BET | 9/10 | $0.35 | $1.00 | 14 | +$8.88 | +181.2% | WIN |
| 5 | #103 | 2026-12-26 | `KXNBAGAME-26DEC27CHAMIA-CHA` | BET | 9/10 | $0.35 | $1.00 | 7 | +$4.44 | +181.2% | WIN |
| 6 | #138 | 2026-12-26 | `KXNBAGAME-26DEC26CHAATL-CHA` | REJECT | 8/10 | $0.35 | $1.00 | 7 | +$4.44 | +181.2% | WIN |
| 7 | #88 | 2026-12-26 | `KXNBAGAME-26DEC26CHAATL-CHA` | BET | 9/10 | $0.37 | $1.00 | 6 | +$3.68 | +165.9% | WIN |
| 8 | #82 | 2026-12-26 | `KXNBAGAME-26DEC25OKCMIN-OKC` | BET | 9/10 | $0.39 | $1.00 | 6 | +$3.56 | +152.1% | WIN |
| 9 | #92 | 2026-12-26 | `KXNBAGAME-26DEC26DETCHI-DET` | REJECT | 6/10 | $0.58 | $1.00 | 4 | +$1.61 | +69.5% | WIN |
| 10 | #142 | 2026-12-26 | `KXNBAGAME-26DEC26DETCHI-DET` | REJECT | 7/10 | $0.60 | $1.00 | 4 | +$1.53 | +63.9% | WIN |

**Worst 5 staked signals** (so the losers are visible too):

| Rank | Signal | Date | Ticker | Decision | Gates | Entry | Exit (settle) | Contracts | Net P&L | ROI | Result |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 24 | #81 | 2026-12-26 | `KXNBAGAME-26DEC25PHILAL-LAL` | BET | 9/10 | $0.02 | $0.00 | 125 | -$2.67 | -106.9% | loss |
| 23 | #110 | 2026-12-26 | `KXNBAGAME-26DEC28CLEBOS-CLE` | BET | 9/10 | $0.21 | $0.00 | 11 | -$2.44 | -105.5% | loss |
| 22 | #204 | 2026-12-28 | `KXNBAGAME-26DEC28CLEBOS-CLE` | REJECT | 8/10 | $0.24 | $0.00 | 20 | -$5.06 | -105.3% | loss |
| 19 | #87 | 2026-12-26 | `KXNBAGAME-26DEC26MEMLAC-LAC` | BET | 9/10 | $0.25 | $0.00 | 10 | -$2.63 | -105.2% | loss |
| 20 | #137 | 2026-12-26 | `KXNBAGAME-26DEC26MEMLAC-LAC` | REJECT | 8/10 | $0.25 | $0.00 | 10 | -$2.63 | -105.2% | loss |

Single signals with cheap contracts can show very large ROI %: read `Contracts` and `Net P&L` before believing a row. Entry and exit are per-contract prices; exit is the verified settlement value ($1.00 YES wins, $0.00 otherwise). The same ticker can appear more than once because the system re-emits a signal across cycles and each emission is scored separately. Keeping only the best row per ticker gives **13 bets, +36.5% ROI** (see `reports/ROI_ANALYSIS.md` §2).

### 4. Performance by validation-gate count

Gates passed out of the 10 validation gates each signal was checked against (`gates_passed`). `ROI rank` orders groups by ROI; the gate count itself is shown in order.

| Gates passed | n | Staked | Win % | Net P&L | ROI | ROI rank | p | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 10/10 | 1 | 1 | 0.0% | -$2.56 | -104.1% | 5 | — | DIRECTIONAL (n<30) |
| 9/10 | 8 | 8 | 50.0% | +$10.38 | +48.2% | 2 | — | DIRECTIONAL (n<30) |
| 8/10 | 16 | 9 | 37.5% | -$2.08 | -8.7% | 4 | — | DIRECTIONAL (n<30) |
| 7/10 | 28 | 5 | 50.0% | -$0.01 | -0.1% | 3 | — | DIRECTIONAL (n<30) |
| 6/10 | 10 | 1 | 70.0% | +$1.61 | +69.4% | 1 | — | DIRECTIONAL (n<30) |

### 5. The system's own gate decision — BET vs REJECT

| Decision | n | Staked | Win % | Net P&L | ROI | p | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| REJECT | 51 | 12 | 51.0% | -$1.23 | -4.0% | 0.378 | RANKED (n≥30) |
| BET | 12 | 12 | 41.7% | +$8.57 | +27.7% | — | DIRECTIONAL (n<30) |

### 6. Category and sport coverage — where ROI exists and where it does not

`settled markets in DB` is the historical market universe available to score; `signals` is what the model emitted for it. A category with signals but zero resolved rows has no ROI yet.

| Category | Settled markets in DB | Signals | Resolved (scored) | Pending | Excluded | Status |
|---|---:|---:|---:|---:|---:|---|
| Economics | 868 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| NBA | 649 | 319 | 63 | 160 | 96 | ROI measured |
| NFL | 635 | 16 | 0 | 0 | 16 | signals exist, all excluded (no valid price/outcome) |
| NCAA Women's Basketball | 634 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| NCAA Men's Basketball | 622 | 16 | 0 | 0 | 16 | signals exist, all excluded (no valid price/outcome) |
| NCAA Football | 565 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| Other | 494 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| Crypto | 137 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| Esports | 89 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| Weather | 40 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| NHL | 35 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |
| Perps/Futures | 9 | 0 | 0 | 0 | 0 | NO SIGNALS — no ROI yet |

### 7. Gate configurations — top 5 of 144 frozen configs

Frozen before outcomes were joined. **0 STABLE, 0 Bonferroni-significant** (α=0.000347). The config key reads: gate set | edge rule | edge threshold | disagreement limit | price band. The top rows are the same few games seen through several configs, so they are not independent evidence.

| Rank | Config | Bets | Win % | Net P&L | ROI | Max drawdown | p | STABLE |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `k5\|prov+risk\|ev0.0\|disNone\|px0.1` | 11 | 45.5% | +$11.25 | +39.6% | $7.45 | 0.578 | no |
| 2 | `k5\|prov+risk\|ev0.03\|disNone\|px0.1` | 11 | 45.5% | +$11.25 | +39.6% | $7.45 | 0.578 | no |
| 3 | `k6\|prov+risk\|ev0.0\|disNone\|px0.1` | 11 | 45.5% | +$11.25 | +39.6% | $7.45 | 0.578 | no |
| 4 | `k6\|prov+risk\|ev0.03\|disNone\|px0.1` | 11 | 45.5% | +$11.25 | +39.6% | $7.45 | 0.578 | no |
| 5 | `k7\|prov+risk\|ev0.0\|disNone\|px0.1` | 11 | 45.5% | +$11.25 | +39.6% | $7.45 | 0.578 | no |

### 8. Cross-check and reproduce it yourself

Two independent code paths compute the same settled set. Both must agree:

| Check | Primary (ROI analysis) | Cross-check (signal_roi) | Status | Note |
|---|---:|---:|---|---|
| settled signals | 63 | 63 | AGREE | same verified outcomes |
| one-contract net P&L | -$1.65 | -$1.65 | AGREE | same rule: 1 contract, verified outcome, fee ASSUMED |
| one-contract ROI | -5.2% | -5.1% | EXPLAINED | denominator: entry cost here vs entry cost + fee in signal_roi |
| p-value (two-sided) | 0.656 | 0.654 | EXPLAINED | exact t (df=n−1) here vs normal approximation in signal_roi |

```bash
pip install -r requirements.txt
bash scripts/reproduce_roi.sh                       # recompute everything + run the tests
python3 -m savehumanity.roi_rank__sh6cae3694 --check   # ROI analysis: REPRODUCE OK / FAILED
python3 -m savehumanity.signal_roi --verify            # cross-check: REPRODUCTION MATCH / FAILED
python3 -m savehumanity.roi_front_page --check         # these tables match the artifacts
python3 -m savehumanity.signal_roi --explain <id>      # trace one signal end to end
```

Fingerprints (pass/fail = `payload_sha256`): input `3f22c0c7f8ad4624…` (rows consumed) · result `bd6020b59530c6d8…` (numbers) · payload `a9b4f844dda880d4…`. Raw database byte hashes are informational only: the DB gains price ticks every cycle, and those do not change any ROI number.

Full method, every table, the exclusions and the limits: `reports/ROI_ANALYSIS.md` · `reports/SIGNAL_ROI_RANKING.md` · `LIMITATIONS_AND_FLAGGED_REVIEW.md`.
<!-- ROI-FRONT-PAGE:END -->

_Everything below is dated session history. Older ROI numbers in those sections are superseded by the tables above, which are regenerated from the committed artifacts on every run._


## 2026-12-29 session arena/214a4f89 — **ROI you can read in 60 seconds, and reproduce**

The ask was to make the ROI analysis simple to understand, reproducible, and to rank the
best signals by ROI. Three new artefacts do exactly that (nothing existing was replaced):

- **`reports/ROI_BOTTOM_LINE.md`** — the same answer in ~20 lines (bottom line, top
  strategies, top signals, the one next step, the command to verify it).
- **`reports/SIGNAL_ROI_RANKING.md`** — one page that opens with a plain-English bottom line,
  then ranks strategies, gate counts, the BET/REJECT filter, categories, price bands and
  individual signals by **one identical rule**: one contract at the recorded price, held to
  verified settlement, net of the published taker fee. Every row shows `n`, a 95% win-rate
  interval, a p-value and a plain-English verdict; groups under 30 resolved signals are
  labelled `NO EVIDENCE`/`DIRECTIONAL` and sorted below every real ranking, so a lucky
  longshot can never top the board.
- **`python3 -m savehumanity.signal_roi --verify`** — recomputes from the DB and prints
  `REPRODUCTION MATCH` (exit 0) or the exact drifting field (exit 1). Both an *input*
  fingerprint (the rows consumed) and a *result* fingerprint (the numbers produced) are
  published in the payload and in `data/roi/signal_roi_latest.json`; the DB is opened
  `mode=ro` and a test hashes it before/after to prove the analysis never writes.
- **`--explain <signal id>`** traces any single row end to end (price, fee, formula, gates,
  resolver evidence, and the aggregate line it feeds), and `data/roi/signal_roi_latest.csv`
  is the same table as a spreadsheet — so a reader can redo the arithmetic without Python.
- **`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`** — the resolved sample is the
  only thing limiting the ranking, so this asks the **demo** API about the *exact tickers the
  model signalled* (`GET /markets/{ticker}`, read-only, no order path) instead of waiting for
  a crowded settled-market sweep. Scheduled in
  `.github/workflows/h2f9a7c3d15__roi_ranking.yml` (backfill → regenerate → verify, build
  fails on drift).

First measured result on the canonical DB (2026-12-29): **63 resolved / 114 pending /
120 synthetic-excluded** of 297 stored signals → **−$1.65 net on $32.65 staked, ROI −5.1%,
p=0.65**, i.e. indistinguishable from zero. The honest read is the interesting part: the
model *did* beat the price on calibration (Brier 0.2048 vs 0.2138, log-loss 0.6001 vs 0.6146
on the 51-signal sample; realized 49.2% vs market), and the fees plus paying above the model's edge still turned
the book negative. Gate diagnostics say `edge_ev` (+42.7 pts ROI edge) and `risk_limits`
(+36.8) carry the signal while `edge_vs_market` (−20.4) is currently counter-productive —
each labelled with how much sample stands behind it. Growing the sample from 51 to 63 (the
scheduled backfill) immediately deflated one of those hints: the `$0.50–0.70` band went from
+17.3% at n=16 to −1.0% at n=19, which is exactly why every band under 30 signals is labelled
`DIRECTIONAL` and sorted below the real ranking.

**Cross-check:** the independent module `savehumanity/roi_rank.py` (session sh2d33ae93,
flat-stake with `Config.fee_rate`, Bonferroni) reports **−5.2%** on the same 51 signals while
this one reports **−5.1%** net of the rounded published fee schedule. Two different code
paths, two different correction methods, the same answer — that agreement is the strongest
evidence yet that the headline number is real and the difference is only fee treatment.

Read next: `docs/ROI_IN_60_SECONDS.md` (method, worked fee arithmetic, limits) and
`tests/test_roi_rank__sh214a4f89.py` (16 tests: hand-computed PnL, universe rules,
determinism, and a test that verification *fails* when one row changes).

## ROI ranking — reproducible, ranked by ROI (sh2d33ae93, 2026-12-29)

**Start here for ROI:** [`reports/ROI_RANKING.md`](reports/ROI_RANKING.md) ranks every
signal group (strategy, league, gate count, price, edge, EV, confidence) by realized
counterfactual ROI, with sample size, Bonferroni-adjusted p, a walk-forward check and
plain-language caveats.

Reproduce it from the committed snapshot (no DB, no network, no keys):

```bash
pip install -r requirements.txt
python -m savehumanity.roi_rank rank --check   # re-derive ranking; fails on any drift
python -m pytest tests/test_roi_rank.py -q
```

Refresh the snapshot from a DB (read-only on the DB; writes only `data/roi_dataset/`):

```bash
python -m savehumanity.roi_rank export --db data/savehumanity.db
python -m savehumanity.roi_rank rank
```

Inputs are frozen by SHA-256 in `data/roi_dataset/snapshot_manifest.json`; outputs are
hashed in `data/roi_dataset/ranking_manifest.json`. Method: `savehumanity/roi_rank.py`
(reuses the frozen settlement rules of `settlement_replay__sh5b82e809.py`). CI check:
`.github/workflows/roi-ranking-check.yml`.

**Honest status:** only one strategy (`SH-STRAT-005-…-v1`) has settled non-seed outcomes
(51 signals, flat-stake ROI −5.2%). No group is Bonferroni-significant. Every top group is
a hypothesis to test out of sample.

## 2026-12-29 session arena/2f20767d — category expansion (weather/politics/mentions/culture/elections + models + gate tournament)

- **Audit finding:** non-sports categories existed in `config.py` but had no
  collector coverage (Elections 0 stored vs 19,959 live), no predictive models,
  and `ingest_research_markets` had no production caller. Weather live refresh
  had a closed-contract ordering defect (zero live events ever created).
- **Built:** `category_models.py` (weather Normal σ-by-lead, GBM thresholds,
  Poisson/NB counts, shrunk-poll elections, shrunk-trend culture),
  `category_gates.py` (per-category 10-gate rosters, k=1..10 × 4 hard sets,
  geo-block research-only), `category_sweep.py` (REAL coverage/calibration +
  seeded synthetic tournament, 400 cells), dynamic `/events` category
  discovery in `kalshi_markets.py` (no guessed tickers), research ingest wired
  into the hourly live leg, resolution sweeps extended beyond sports, weather
  ordering fix, daily Actions workflow. Frozen spec
  `SH-CATEGORY-EXPANSION-v1` sha256 `11ebbfd3…` verified before evaluation.
- **Results:** REAL non-sports model ROI = INSUFFICIENT_DATA (0 tick-joined
  resolutions; inputs never persisted — now collectable). Synthetic tier is a
  null result done right: best-of-40 maxima are winner's-curse noise
  (max |t|=2.51/400 cells), corr(k,ROI)=+0.01, Elections loses −5.4% despite
  90.7% win rate. **Nothing promoted.** Details:
  `reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh2f20767d.md`,
  `reports/CATEGORY_EXPANSION_AND_GATE_TOURNAMENT__sh2f20767d.md`,
  `SESSION_LOG__sh2f20767d.md`. Demo-only; no orders placed.

## 2026-12-29 session sh6cae3694 — Simple ROI analysis: one page, one command, ranked signals

- **`reports/ROI_ANALYSIS.md`** is now the front door to the ROI analysis, written
  for humans: what each ROI number means (R1 recorded → R6 model-implied, never
  blended), the headline table, and **every settled signal ranked by realized
  ladder ROI** (§3a system BET picks, §3b all settled). Machine-readable ranking:
  `data/signal_roi_rankings__sh6cae3694.csv`; full payload:
  `data/roi_rankings__sh6cae3694.json`.
- **Reproducible end-to-end, one command**: `python3 -m savehumanity.roi_rank__sh6cae3694`
  recomputes every number from the committed DBs (read-only, no network);
  `python3 -m savehumanity.roi_rank__sh6cae3694 --check` is the CI gate that fails on any
  drift (new workflow `.github/workflows/roi-reproduce__sh6cae3694.yml`;
  bash wrapper `scripts/reproduce_roi.sh`). The payload is content-addressed
  (`payload_sha256`, wall-clock excluded → identical fingerprint on rerun).
  Current fingerprint `4dca033f…` reproduces exactly: 63 settled / 16 games;
  stored-BET +$8.57 on $30.91 (+27.7%); 144-config grid 0 STABLE / 0
  Bonferroni-significant.
- **Honest verdict (unchanged, now easier to see)**: nothing is promotable at
  n=63 settled signals/16 games; R3 is a hypothesis, R4 a diagnostic, R6 an
  ordering of hypotheses. The report says so in plain English on page one.
- **Additive coexistence with main:** PR #333 (sh2d33ae93) landed a parallel ROI
  pack (`reports/ROI_RANKING.md`, flat-stake export/rank, `savehumanity/roi_rank.py`,
  `data/roi_dataset/`). Shared module names kept main's; this pack was renamed
  `…roi_rank__sh6cae3694` and remains additive (ladder-stake economics + recorded
  trades + slices + R1–R6 taxonomy). Both stay; compare by evidence.
- `file_registry.json` regenerated (was stale vs tree); full suite green
  (1675+ passed post-merge). Frozen artifacts untouched.
  Log: `SESSION_LOG__sh6cae3694.md`. Gaps: real book still mostly resting/executed.

## 2026-12-29 session sh5b82e809 — Kalshi host-split fix + realized settlement replay

- **P0: every Kalshi GET was HTTP 410 `read_endpoint_moved`** (Kalshi split demo
  REST 2026-12-24; demo GET cutoff 2026-12-28). `kalshi_client` now routes GETs to
  `external-api-read.demo.kalshi.co` and writes to the trading host (shared host
  serves both; production hosts still refused; signing unchanged — host is never
  signed). Live-verified via the v4 Actions cycle on this branch.
- **Resolution-ingest crowding fixed**: the generic settled sweep captured 600
  resolutions but zero traded KXNBAGAME moneylines (FX 15M/hourly crowding).
  `ingest_resolutions` now also pulls settled markets per sports full-game series.
- **First realized settlement replay on the canonical DB** (frozen specs
  `SH-5B82E809-SETTLEMENT-REPLAY-v1/v2`, hashed before joining outcomes):
  v1 (Kalshi resolutions only) settled **0/243** — the crowding bug above;
  v2 (+ ESPN finals) initially settled 17 signals / 5 games. The live cycle then
  ingested 3,560 resolutions (600 KXNBAGAME) with `kalshi_authenticated: true`,
  and the frozen v2 re-run settles **51 signals / 14 games** (all S1): stored-BET
  ladder +$2.13 net on $23.70 cost (p=0.83, **not significant** — the initial
  +71% was 5-game fluke); 144-config grid: **0 STABLE, 0 Bonferroni-significant**.
  No gate configuration is promotable at this n — the constraint is settlement
  count, not gate tuning. Full detail:
  `reports/SETTLEMENT_REPLAY__sh5b82e809.md`, log `SESSION_LOG__sh5b82e809.md`.

## 2026-12-28 max-execution session (arena/4b843912, sh_4b843912)

- **P0 dead-book fix**: markets ingest stored fictitious mids ($0.00/$0.50)
  for empty books on 91.7% of rows and exits consumed them (two resting
  trades frozen at a fake $0.50). Single `usable_yes_price` rule now feeds
  ingest/exits/pricing/weather/dashboard; DB mids repaired (32,001+31,053).
- **Category backfill**: "Other" 11,500 → 171 (title-evidenced mappings;
  KXQUICKSETTLE left Other per prior frozen decision).
- **Gate tournament + permanent leaderboard** (`gate_tournament.py`, 432
  configs over 193 signals with real 1-unit staking replay, walk-forward
  STABLE flag): today's emitting guards admit 1/193 historical signals —
  the incident-era bets are correctly excluded; drop-one ablation unlocks 0.
  See `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (model-implied ROI,
  settled_n=0 — hypotheses, not realized profit).
- **Estimator C** (Pythagorean win%-logit, pinned HCA) logged per sim +
  calibration harness; emitting A/B unchanged. NCAA club-code key bug fixed.
- **Multi-league Tier-B ESPN ingest** (NBA/NFL/NCAAF/NCAAMB/NCAWB standings
  + scoreboards, verified=0) + slate-final linker wired into live pipeline.
- **Resolution settlement planner** (dry-run; apply behind owner flag) and
  **live weather** (title parser + Open-Meteo; NWS can't cover the intl
  universe). Canonical **v4 workflow** consolidates auth/collect/live/
  tournament/tests/commit-back. Full detail:
  `reports/SESSION_2026-12-28__sh4b843912__MAXEXEC.md`, log:
  `SESSION_LOG__sh4b843912.md`. Resting MTM at corrected prices: +$1.59
  (settled still 0; realized closed −$0.59).

## 2026-12-25 integration session (arena/3210d634, Issue #43) — v2

- **Standardized 1-unit confidence staking** (`staking.confidence_tier_units`):
  every bet is 1.0 / 0.5 / 0.25 / 0 units from estimator disagreement + EV
  (High ≤0.03 & EV≥$0.05; Medium ≤0.08 & EV≥$0.02; Low EV>0). Never more than
  1 unit; fractional Kelly is a logged cross-check only. Finding from the
  first v2 seed run: high-EV props were de-staked to Low (0.25u) because the
  ladder uses game-level disagreement — intended confidence discipline.
- **Exit discipline** (`exits.py`): HARD_STOP (≤50% of entry), STOP_LOSS
  (≥$0.10 adverse), THESIS_INVALIDATED (model EV<0 at current price),
  TAKE_PROFIT (≥$0.30 gain or price ≥$0.90), evaluated every cycle with
  reasoning; idempotent DEMO sells; final+verified positions settle instead.
- **Parsed official NBA ingest** (`sports_data.fetch_official_nba`):
  stats.nba.com traditional+opponent+advanced merged by TEAM_ID, per-game
  player stats, scoreboardV2+LineScore quarters verified against finals
  before `verified=1`. Kalshi market ingest unified for collect+live;
  conservative both-teams title linking. Injury reports stored verbatim,
  content-addressed by SHA-256 with retrieval timestamps.
- **Settlement completion**: totals (push = no settle) and player props
  (verified `player_game_stats` only) now settle; unverified data never does.
- **Canonical workflow**: `.github/workflows/hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634.yml`
  (auth-check first, */15 collect, hourly full pipeline). The ~30 accumulated
  duplicate workflows from parallel sessions are flagged in
  `reports/LIMITATIONS.md` for owner consolidation.
- Strategy IDs versioned to `-v2` with fresh frozen pre-registrations (v1
  specs remain in the ledger as history). Seed mode still never bets
  (PROVENANCE hard gate). Sandbox egress to Kalshi/NBA/NWS is blocked, so
  live behavior is verified by 142 unit tests + mock transport here and by
  the Actions auth-check workflow with repo secrets — see Issue #37.

## Start here (new human or agent)
1. [`SUPREME_MASTER_RESEARCH_LINKS.md`](SUPREME_MASTER_RESEARCH_LINKS.md) — every link, claim board, runbook.
2. [`reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md) — main report.
3. [`reports/SCIENTIFIC_METHOD.md`](reports/SCIENTIFIC_METHOD.md) — hypothesis → falsification criteria.
4. [`AGENT_COORDINATION.md`](AGENT_COORDINATION.md) — parallel-agent rules (Issues board).

## Quickstart (offline, no keys, no network)
```bash
pip install -r requirements.txt
python -m pytest tests/ -q                      # full suite (142 tests)
python -m savehumanity.pipeline --mode seed     # synthetic slate -> sims -> gates -> reports + dashboard
python -m http.server 8000 --directory docs     # dashboard (or push and use GitHub Pages)
```
Seed mode uses **fictional** players/teams and is labeled SYNTHETIC everywhere;
its PROVENANCE gate fails by design, so it produces projections and logged
rejections — never bets. That is the anti-hallucination guard working.

## Live DEMO (GitHub Actions, secrets required)
Set repo secrets `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` (Ed25519 demo key;
RSA-PSS/ECDSA PEMs also auto-detected), then:
- **Kalshi DEMO auth check** workflow — read-only `GET /portfolio/balance` first.
- **Daily slate refresh** (12:00 UTC) — official NBA stats (traditional/opponent/advanced),
  Kalshi demo markets, simulations, 10-gate evaluation, gated demo orders, reports+dashboard committed back.
- **Market price collector** (every 15 min) — price ticks (price USD × seconds-to-close),
  flags moves ≥ $0.10 with news links.
- **Settle and report** (13:30 UTC) — settles ONLY verified official finals; verifies sealed ledger.

Local live run (needs network egress to kalshi.com):
```bash
python -m savehumanity.pipeline --mode auth-check   # read-only, never trades
python -m savehumanity.pipeline --mode live         # gated demo orders only
python -m savehumanity.pipeline --mode collect      # ticks + move alerts only
```

## How decisions are made
- **Two independent estimators**: A = points-differential with home-court
  *pinned* to the measured home-win rate; B = player-rotation Monte Carlo
  (injuries redistribute minutes at 85% replacement efficiency; rest/B2B/
  3-in-4 + travel fatigue). **Their disagreement is the headline confidence
  signal**; the market-anchored blend (inverse OOS log-loss weights) prints underneath.
- **10 validation gates per signal** (freshness, provenance, EV, agreement,
  luck band, sample/MC error, injury risk, liquidity, concentration, risk limits).
  Bet requires **≥75% passed incl. hard gates** (PROVENANCE + RISK_LIMITS).
- **1-unit confidence staking**: 1 unit = 1% bankroll; units rise with edge,
  fall with disagreement (max 5). Idempotent orders — duplicates impossible by construction.
- **Tamper-evident ledger**: every pick hash-chained and published before tip;
  strategies pre-registered (frozen thresholds) before their first bet.
- **Parlays** priced at the *joint* simulated probability (shared pace factor =
  measured rho) with the naive product printed beside it. Daily legs: players
  clearing their line in 9 of last 10.
- **Weather**: NWS forecast revisions → price event study (Δprice per revision unit),
  threshold probs from the forecast distribution, actuals vs forecasts.

Universes: NBA, NFL, NCAA football, NCAA M/W basketball (games + player props);
Kalshi weather, culture, crypto, elections/politics, tech/science, mentions,
economics, commodities, finance, companies, perps/invest via the price collector + rankings.

## Layout
`savehumanity/` code · `tests/` · `data/` (seed slate, arena coords, pre-registrations, DB) ·
`reports/` (generated analysis + content-addressed snapshots) · `docs/` (Pages dashboard:
projections vs bets strictly separated) · `.github/workflows/` · `file_registry.json`
(repo-wide SHA-256 registry; generated artifacts use Windows-safe
`<slug>__sh-<hash>.<ext>` names — see `savehumanity/ids.py`).

## Honest limitations
Sandbox egress here cannot reach Kalshi/official sports hosts, and repo secrets
can't be listed with this token — live behavior is proven by mock-transport tests
and must be confirmed by the Actions auth-check run. Calibration constants are
flagged VERIFY in `reports/LIMITATIONS.md`. Nothing is claimed verified without a check.

---

# Appendix — parallel implementation merged from PR #34 (session arena/b6744936-savehumanity)

> Merged into `main` first (commit 8d8c091), then integrated with the
> arena/0ce80721 implementation (PR #29) via merge. Both systems coexist:
> theirs lives in `src/h*__*.py` + `scripts/h*__*.py` with hashed filenames;
> the arena/0ce80721 system lives in `savehumanity/*.py` with reports in
> `reports/*.md` and dashboard in `docs/*.html`. Their original README
> (titled SUPREME MASTER RESEARCH LINKS) is preserved verbatim below.

# SUPREME MASTER RESEARCH LINKS

**SaveHumanity — autonomous GitHub research, simulation & analysis system.**
Kalshi **DEMO ONLY**. No real-money trades are possible: the client refuses any non-demo host.

| | |
|---|---|
| **Published dashboard** | https://bendiggity33-byte.github.io/SaveHumanity/ |
| **Repository** | https://github.com/bendiggity33-byte/SaveHumanity |
| **Runtime branch** | `arena/b6744936-savehumanity` (merged to `main`) |
| **Coordination board** | [h04781b50083__coordination_board.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h04781b50083__coordination_board.json) |
| **Main report** | [TRADE ANALYSIS & STRATEGY RESEARCH](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/h94d16caf554__trade_analysis_report.md) |
| **Method (frozen)** | [ha9696865e17__methodology.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/ha9696865e17__methodology.md) |
| **Pre-registration** | [h11229b90e2a__preregistration.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/h11229b90e2a__preregistration.md) |
| **Limitations** | [he963a0e701c__limitations_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/he963a0e701c__limitations_report.md) |

Every file name carries an 11-hex-character identifier derived from
`sha256("SaveHumanity:<name>")[:11]`, e.g. `h3ddd1ed648b__config.py`. All names are
Windows-safe (ASCII letters, digits, underscores) and collision-resistant across parallel
projects working on the same problem.

---

## 1. What the system actually does

1. **Collect** — official schedule/standings, three team-stat pages, injury reports, per-game results, NWS forecasts; every payload carries source, URL, retrieval time and an official-allowlist flag.
2. **Simulate** — two *independent* estimators (pace/possession, and rating + market-anchored prior). **Disagreement between them is the headline confidence signal**; the blend sits underneath. Home-court advantage is **pinned** to the measured home-win rate, never fitted. Injuries shift minutes/production before simulating.
3. **Gate** — ten validation gates per event, **trade allowed at >= 75% (8 of 10)**. Every gate records evidence and reasoning, for accepted *and* rejected candidates.
4. **Size** — 1-unit confidence system: 1 unit = 1% of the demo bankroll, tiers 1.0 / 0.5 / 0.25 by disagreement and EV, Kelly capped at 25% of a unit.
5. **Pre-register & seal** — the strategy is frozen before its first bet; each pick is hashed and the hash is published **before tip**.
6. **Trade** — demo orders only, with ledger fingerprint de-duplication so no duplicate order can be submitted.
7. **Settle** — only from verified official finals; the settlement stamp stays visible. The ledger is re-verified on every run.
8. **Learn** — gate-failure and negative-ROI analysis produces suggestions, tested in-sample, then promoted or pruned, with every change logged.
9. **Publish** — the dashboard separates a **PROJECTION** surface (safe to publish now) from a **BET** surface (gated), and never mixes them.

## 2. Source code

| Resource | What it is |
|----------|------------|
| [h3ddd1ed648b__config.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/h3ddd1ed648b__config.py) | Central config: demo endpoints, 5 sports universes, 13 Kalshi categories, 10 gate names, 0.75 threshold, 1-unit staking, official-source allowlist, freshness limits, hashed file registry. |
| [h265218fff19__kalshi_client.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/h265218fff19__kalshi_client.py) | Ed25519-signed Kalshi **demo-only** client; refuses any non-demo host; read-only auth check; order placement with ledger fingerprint de-duplication; WS subscribe descriptor. |
| [heb435d13f7e__data_collectors.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/heb435d13f7e__data_collectors.py) | Official collectors: schedule/standings, three team-stat pages (traditional, opponent, advanced), injuries, per-game results, NWS weather. Freshness + provenance gates, labelled seed fallback, rest/B2B/3-in-4 and haversine travel. |
| [hd671d2fff09__simulator.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/hd671d2fff09__simulator.py) | Two independent estimators, Monte Carlo with SE, disagreement as headline, blend underneath, home edge pinned to measured home-win rate, luck z-score, player props (season + career), parlay rho pricing, 9-of-10 form screen. |
| [hd95c4a3833a__validation_gates.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/hd95c4a3833a__validation_gates.py) | Evaluates all 10 gates per event, requires >=75% pass, logs evidence + reasoning for accepted *and* rejected decisions. |
| [ha7ce56db0e4__staking.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/ha7ce56db0e4__staking.py) | 1-unit confidence value betting: 1 unit = 1% bankroll, tiers by disagreement/EV, Kelly capped at 25% of a unit, reward:risk reported. |
| [hf6e67a8939c__ledger.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/hf6e67a8939c__ledger.py) | Tamper-evident hash-chained ledger: pre-tip pick hashes, sealed settlement stamps, full-chain verification, fingerprint index for duplicate prevention. |
| [h6b141215cca__injury_tracker.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/h6b141215cca__injury_tracker.py) | Stores every injury PDF with revision + retrieval timestamps, diffs consecutive reports, converts status into simulator point adjustments. |
| [h66a9de39622__parlay.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/h66a9de39622__parlay.py) | Daily parlays from players clearing the line in 9 of their last 10 games, priced naive vs rho-adjusted. |
| [h7f5d7f159df__live_tracker.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/h7f5d7f159df__live_tracker.py) | 24/7 price-vs-time tracking, >=$0.10 jump detection, official news links attached to every jump, resolution status yes/no/open. |
| [h2e2ba2025b4__report_gen.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/h2e2ba2025b4__report_gen.py) | TRADE ANALYSIS & STRATEGY RESEARCH report, ranking tables, rejected-opportunity log, questions list, time-price analysis, Brier/calibration/ROI-band hypothesis test. |
| [hc532d5179dc__self_improve.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/hc532d5179dc__self_improve.py) | Self-improvement engine: suggestion generation from gate failures and negative-ROI event types, in-sample testing, promote/prune. |
| [he0fa0164e29__pipeline.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/he0fa0164e29__pipeline.py) | End-to-end autonomous cycle: collect -> simulate -> gate -> stake -> pre-register -> demo trade -> settle -> report -> dashboard -> self-improve, plus the labelled replay hypothesis harness. |
| [hd7f59291f03__dashboard_data.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/src/hd7f59291f03__dashboard_data.py) | Builds a self-contained dashboard separating PROJECTION and BET surfaces, with rankings, injuries banner, sealed-ledger status, suggestions and Flagged for Review. |

## 3. Scripts & entry points

| Resource | What it is |
|----------|------------|
| [h7d6de3ea1a5__run_pipeline.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/scripts/h7d6de3ea1a5__run_pipeline.py) | One-command cycle: pipeline + all reports + dashboard. |
| [ha7435206100__auth_check.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/scripts/ha7435206100__auth_check.py) | READ-ONLY Kalshi demo authentication check. Runs before any trading in every workflow; exits 0 in simulated mode. |
| [h15856c230f3__refresh_official.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/scripts/h15856c230f3__refresh_official.py) | Scheduled official refresh (schedule, standings, stats, injuries, results); stores injury PDFs with timestamps and diffs revisions; rebuild only after freshness/provenance pass. |
| [hc2c89f791f0__live_ws_tracker.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/scripts/hc2c89f791f0__live_ws_tracker.py) | Demo WebSocket tracker: price-as-a-function-of-time snapshots + jump flags; degrades gracefully to a logged limitation. |
| [hf35c626a302__serve_dashboard.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/scripts/hf35c626a302__serve_dashboard.py) | Local/preview server for the dashboard (binds 0.0.0.0). |

Reproduce the whole cycle locally:

```bash
pip install -r requirements.txt
python3 scripts/ha7435206100__auth_check.py          # read-only demo auth check
python3 scripts/h7d6de3ea1a5__run_pipeline.py        # full autonomous cycle
python3 -m pytest -q                                 # 23 tests
python3 scripts/hf35c626a302__serve_dashboard.py     # local dashboard
```

## 4. Reports

| Resource | What it is |
|----------|------------|
| [h94d16caf554__trade_analysis_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/h94d16caf554__trade_analysis_report.md) | **Main focus.** Every trade with entry/exit reasoning, accepted vs rejected opportunities, market conditions, ROI, rankings, questions, parlay pricing, jump log, and the hypothesis test. |
| [hb349956229b__weather_deep_dive.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/hb349956229b__weather_deep_dive.md) | Weather markets: forecast vs actual, revisions, surprise events, price response in seconds, news attribution. |
| [h2ac58cfe7bc__gate_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/h2ac58cfe7bc__gate_report.md) | All ten gates, evidence and reasoning per event, and the trade/no-trade decision. |
| [h14fe56e62e3__simulation_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/h14fe56e62e3__simulation_report.md) | Estimator A vs B, disagreement, Monte Carlo SE, expected margin/total, EV. |
| [he1a4b08ed0a__suggestions_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/he1a4b08ed0a__suggestions_report.md) | Self-improvement suggestions, tests, and promoted/pruned changes. |
| [he963a0e701c__limitations_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/he963a0e701c__limitations_report.md) | Limitations and next steps for manual review. |

## 5. Research documents

| Resource | What it is |
|----------|------------|
| [index.html](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/index.html) | **Published dashboard** (GitHub Pages) - trade analysis first, projection vs bet surfaces separated, Flagged for Review included. |
| [ha9696865e17__methodology.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/ha9696865e17__methodology.md) | Frozen method: hypothesis, falsification criteria, data protocol, estimators, gates, staking, ledger, live tracking. |
| [h11229b90e2a__preregistration.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/h11229b90e2a__preregistration.md) | Pre-registration for `full-game-sim-v1`: signal, thresholds, universe, settlement rule, amendment log. |
| [ha302004a3a6__source_verification.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/ha302004a3a6__source_verification.md) | Which sources were actually verified here vs declared vs seed, and the rule the pipeline enforces. |
| [h4c1f9d2a7e6__dashboard_data.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/h4c1f9d2a7e6__dashboard_data.json) | Dashboard payload (machine-readable). |

## 6. Databases & state

| Resource | What it is |
|----------|------------|
| [h8bfe51cf408__trade_ledger.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h8bfe51cf408__trade_ledger.json) | Live demo trade ledger (hash-chained: pick hashes, trades, settlements). |
| [hf9285d8a43b__backtest_ledger.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/hf9285d8a43b__backtest_ledger.json) | Replay ledger - every row tagged `replay: true`. |
| [h34ffd845025__gate_evaluations.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h34ffd845025__gate_evaluations.json) | All 10 gate results per event for the live slate. |
| [h6f4c94c3dc6__backtest_evals.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h6f4c94c3dc6__backtest_evals.json) | Gate results per replayed game. |
| [h2d037dc5999__simulation_results.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h2d037dc5999__simulation_results.json) | Estimator A/B, disagreement, MC SE, expected margin/total, EV per game. |
| [h1c335ebb9f3__portfolio.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h1c335ebb9f3__portfolio.json) | Demo portfolio: bankroll, open exposure, realized PnL, win rate, order mode. |
| [hca571eda900__jump_events.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/hca571eda900__jump_events.json) | Detected >=$0.10 moves with official news links. |
| [hb4cfa73aef9__parlays.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/hb4cfa73aef9__parlays.json) | Daily parlay: legs, naive product, rho-adjusted price. |
| [hb1a5c7e0b06__suggestions_log.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/hb1a5c7e0b06__suggestions_log.json) | Self-improvement suggestions with test verdicts. |
| [h3ee9ed1f8bf__limitations_log.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h3ee9ed1f8bf__limitations_log.json) | Limitations log for manual review. |
| [h04781b50083__coordination_board.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h04781b50083__coordination_board.json) | Central coordination board: task, status, owning session, file scope, dependencies. |
| [h70aa3a98392__results_feed.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h70aa3a98392__results_feed.json) | Per-game result feed (date, teams, final score, quarter scores) - one row per game. |
| [h6d3472ed5f6__injury_reports_index.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h6d3472ed5f6__injury_reports_index.json) | Injury report index: revision + retrieval timestamps, stored report hashes, status diffs. |
| [h476fe101c42__market_snapshots.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h476fe101c42__market_snapshots.json) | Price-vs-time series per market (seconds). |
| [ha0b8734ddb0__team_stats_seed.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/ha0b8734ddb0__team_stats_seed.json) | Team + player model inputs (synthetic fixtures offline; live pulls replace them). |
| [hea1409a23d8__schedule_seed.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/hea1409a23d8__schedule_seed.json) | Rolling slate (synthetic fixtures offline). |
| [h3eb52d7d352__arena_coordinates.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h3eb52d7d352__arena_coordinates.json) | Sourced venue coordinates for travel features (flagged for re-verification). |
| [h9375a7ef404__pre_registrations.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h9375a7ef404__pre_registrations.json) | Frozen pre-registration per strategy before its first bet. |
| [h9b3c1a7e50d__run_summary.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h9b3c1a7e50d__run_summary.json) | Per-run summary: games, trades, gates, PnL, backtest ROI, ledger status. |
| [h0a7c3e59b21__run_manifest.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h0a7c3e59b21__run_manifest.json) | Append-only manifest of every run for the audit trail. |
| [h5e0c1b8a742__auth_checks.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h5e0c1b8a742__auth_checks.json) | History of read-only Kalshi demo auth checks. |

## 7. GitHub Actions workflows

| Resource | What it is |
|----------|------------|
| [h4f5a488e23a__daily_pipeline.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/h4f5a488e23a__daily_pipeline.yml) | Every 30 min: auth check (read-only) -> official refresh -> gate-aware rebuild -> autonomous cycle -> ledger verification -> commit artifacts. |
| [h7a644a53057__live_tracker_workflow.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/h7a644a53057__live_tracker_workflow.yml) | Every 15 min: demo WebSocket price-vs-time tracking and >=$0.10 jump flags. |
| [hb5bfc64944b__dashboard_deploy.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/hb5bfc64944b__dashboard_deploy.yml) | Rebuilds and publishes the dashboard to GitHub Pages. |
| [had1d9d674f3__weekly_research.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/had1d9d674f3__weekly_research.yml) | Weekly: full tests, replay the hypothesis at 12k sims, research notes, open a review issue. |

Secrets used (never committed): `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (Ed25519). The
read-only authentication check runs **before** any trading step in every workflow.

## 8. Configuration

| Resource | What it is |
|----------|------------|
| [hf44041e6763__universes.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/config/hf44041e6763__universes.json) | Sports universes + Kalshi categories + news sources. |
| [hafa91b6a7d6__gates.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/config/hafa91b6a7d6__gates.json) | The ten gates and the 0.75 threshold. |
| [ha7ce56db0e4__staking.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/config/ha7ce56db0e4__staking.json) | 1-unit system: tiers, Kelly cap, worked example. |
| [pytest.ini](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/pytest.ini) | Test discovery for hash-prefixed test files. |
| [requirements.txt](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/requirements.txt) | Pinned dependencies (cryptography, requests, websockets, pytest). |
| [.gitignore](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.gitignore) | Keeps credentials and caches out of the repo. |

## 9. Tests

| Resource | What it is |
|----------|------------|
| [h7761a67b293__test_simulator.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/tests/h7761a67b293__test_simulator.py) | Pinned home edge, dual estimators + disagreement identity, injury effect, luck symmetry, prop monotonicity, 9-of-10 forms, rho < naive. |
| [h419a1ce8db1__test_gates.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/tests/h419a1ce8db1__test_gates.py) | Exactly 10 gates, all-pass trades, **8/10 allowed**, 7/10 blocked, evidence+reasoning on every gate. |
| [h2114c15d340__test_ledger.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/tests/h2114c15d340__test_ledger.py) | Chain growth, tamper detection, pre-tip hash, settlement stamp, fingerprint set. |
| [h6401e958518__test_staking.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/tests/h6401e958518__test_staking.py) | 1% unit, confidence tiers, Kelly cap, reward:risk geometry. |

## 10. Validation gates (10 per event, >= 75% required)

| # | Gate | Protects against |
|---|------|------------------|
| 1 | `data_freshness_provenance` | stale or unofficial inputs |
| 2 | `simulation_convergence` | Monte Carlo noise dominating the edge |
| 3 | `estimator_agreement` | one model being confidently wrong |
| 4 | `expected_value_edge` | paying fees with no edge |
| 5 | `luck_band` | leaning on a team whose record is noise |
| 6 | `injury_certainty` | trading into unresolved status |
| 7 | `rest_travel_sanity` | ignoring fatigue and travel |
| 8 | `market_liquidity` | being unable to exit |
| 9 | `risk_reward` | bad payoff geometry |
| 10 | `preregistration_ledger` | post-hoc rationalisation |

## 11. Coordination board (parallel agents)

Source of truth: [h04781b50083__coordination_board.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h04781b50083__coordination_board.json).

| ID | Task | Status | Owner session | Files touched |
|----|------|--------|---------------|---------------|
| T01 | Central config, hashed file registry, universes, gates, staking params | done | arena/b6744936-savehumanity | `src/h3ddd1ed648b__config.py`, `config/*.json` |
| T02 | Kalshi demo-only REST/WS client with Ed25519 signing + read-only auth check | done | arena/b6744936-savehumanity | `src/h265218fff19__kalshi_client.py`, `scripts/ha7435206100__auth_check.py` |
| T03 | Official data collectors with freshness/provenance gates and seed fallback | done | arena/b6744936-savehumanity | `src/heb435d13f7e__data_collectors.py`, `scripts/h15856c230f3__refresh_official.py` |
| T04 | Dual-estimator simulator: disagreement headline, pinned home edge, luck z, props, parlays | done | arena/b6744936-savehumanity | `src/hd671d2fff09__simulator.py` |
| T05 | Ten validation gates per event with 75% threshold and logged reasoning | done | arena/b6744936-savehumanity | `src/hd95c4a3833a__validation_gates.py`, `config/hafa91b6a7d6__gates.json` |
| T06 | 1-unit confidence value betting staking system | done | arena/b6744936-savehumanity | `src/ha7ce56db0e4__staking.py`, `config/ha7ce56db0e4__staking.json` |
| T07 | Tamper-evident hash-chained ledger with pre-tip pick hashes and settlement stamps | done | arena/b6744936-savehumanity | `src/hf6e67a8939c__ledger.py` |
| T08 | Injury PDF storage, revision diffs, revision/retrieval timestamps | done | arena/b6744936-savehumanity | `src/h6b141215cca__injury_tracker.py` |
| T09 | Daily parlays from 9-of-10 form players, naive vs rho-adjusted pricing | done | arena/b6744936-savehumanity | `src/h66a9de39622__parlay.py` |
| T10 | 24/7 live price tracking, >= $0.10 jump detection with official news links | done | arena/b6744936-savehumanity | `src/h7f5d7f159df__live_tracker.py`, `scripts/hc2c89f791f0__live_ws_tracker.py` |
| T11 | TRADE ANALYSIS & STRATEGY RESEARCH report + weather deep dive + hypothesis test | done | arena/b6744936-savehumanity | `src/h2e2ba2025b4__report_gen.py`, `reports/h94d16caf554__trade_analysis_report.md`, `reports/hb349956229b__weather_deep_dive.md` |
| T12 | Self-improvement engine: suggestions, in-sample tests, promote/prune, change log | done | arena/b6744936-savehumanity | `src/hc532d5179dc__self_improve.py`, `reports/he1a4b08ed0a__suggestions_report.md` |
| T13 | End-to-end autonomous pipeline + demo order placement + duplicate prevention | done | arena/b6744936-savehumanity | `src/he0fa0164e29__pipeline.py`, `scripts/h7d6de3ea1a5__run_pipeline.py` |
| T14 | Dashboard: projection vs bet surfaces, rankings, flagged-for-review, ledger stamp | done | arena/b6744936-savehumanity | `src/hd7f59291f03__dashboard_data.py`, `docs/index.html` |
| T15 | Scheduled GitHub Actions: pipeline, live tracker, Pages deploy, weekly research | done | arena/b6744936-savehumanity | `.github/workflows/h4f5a488e23a__daily_pipeline.yml`, `.github/workflows/h7a644a53057__live_tracker_workflow.yml`, `.github/workflows/hb5bfc64944b__dashboard_deploy.yml` |
| T16 | Test suite for simulator, gates (incl. 8/10 boundary), ledger tamper detection, staking | done | arena/b6744936-savehumanity | `tests/h7761a67b293__test_simulator.py`, `tests/h419a1ce8db1__test_gates.py`, `tests/h2114c15d340__test_ledger.py` |
| T17 | SUPREME MASTER RESEARCH LINKS + link verification | done | arena/b6744936-savehumanity | `README.md` |
| T18 | Live credentials run: confirmed authenticated demo order placement with Kalshi secrets | needs review | arena/b6744936-savehumanity | `data/h8bfe51cf408__trade_ledger.json` |
| T19 | NCAA football / NCAA men's+women's basketball model inputs | needs review | arena/b6744936-savehumanity | `data/ha0b8734ddb0__team_stats_seed.json` |
| T20 | GitHub Projects automation for the coordination board | needs review | arena/b6744936-savehumanity | `data/h04781b50083__coordination_board.json` |

**Rules.** Claim a task by writing your session ID + file scope into the board before you
start. Never start a task another session claimed within the last 60 minutes. Keep scopes
non-overlapping; request changes to someone else's files in the board instead of editing
them. Shared outputs (database, dashboard, this README) are updated only by the integration
agent after tasks complete. Stale claims (>60 min, no progress) may be taken over **with the
handoff recorded** in the `handoffs` array. Checkpoints are pushed as commits.

## 12. Universes

- **Sports:** NBA, NFL, NCAA football, NCAA women's basketball, NCAA men's basketball.
- **Kalshi:** weather, culture, crypto, elections, politics, tech & science, mentions, economics, commodities, finance, companies, perps, invest.

## 13. Time <-> price research

Every tracked market is sampled continuously (target 60 s) as `(market, timestamp, price)`.
The dashboard and time-price table report per-market duration in seconds, start/end price,
total move, the correlation between timestamp and price, and the largest single move. Any
move >= **$0.10** either way is flagged with official news links for attribution.

## 14. Flagged for Review

Unverified items are published here rather than blocking the project. Full list with sources
on the dashboard and in [he963a0e701c__limitations_report.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/he963a0e701c__limitations_report.md).

| Item | Why it is flagged | Source |
|------|-------------------|--------|
| Kalshi credentials absent in the build runtime | Orders recorded as `demo_simulated: true`; live demo execution happens in Actions with secrets | [h5e0c1b8a742__auth_checks.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h5e0c1b8a742__auth_checks.json) |
| Official sports endpoints unreachable from the build sandbox | Offline rows use labelled seed data; the provenance gate correctly fails on them | [hea1409a23d8__schedule_seed.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/hea1409a23d8__schedule_seed.json) |
| Arena venue coordinates | Public venue coordinates, not re-verified against a league directory | [h3eb52d7d352__arena_coordinates.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h3eb52d7d352__arena_coordinates.json) |
| GitHub Projects automation | `gh` 2.23.0 in the build sandbox has no `gh project`; the board is committed as JSON and mirrored here | [h04781b50083__coordination_board.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h04781b50083__coordination_board.json) |
| NCAA football / NCAA basketball live inputs | Universes are wired end-to-end but official NCAA pulls need the Actions runtime | [ha0b8734ddb0__team_stats_seed.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/ha0b8734ddb0__team_stats_seed.json) |
| Replay hypothesis sample | 26 replayed games is below the 30-settled-trade threshold for a verdict; the report says "insufficient sample" | [TRADE ANALYSIS & STRATEGY RESEARCH](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/h94d16caf554__trade_analysis_report.md) |

## 15. Limitations of the connected tools (manual review)

1. **Kalshi demo API** — reachable only with Ed25519 credentials; none exist in the build sandbox, so execution there is simulated and clearly labelled.
2. **Official league endpoints** (`stats.nba.com`, `nflverse`, `stats.ncaa.org`, `api.weather.gov`) — blocked for this runtime; the code path is identical in Actions.
3. **GitHub Projects v2 CLI** — unavailable in the installed `gh`; the board is committed JSON plus a mirror table here. Migration path: Projects v2 GraphQL via `GITHUB_TOKEN`.
4. **Injury PDFs** — official reports are PDFs; offline we store a canonical JSON rendering of the parsed rows plus its hash. The live job stores the PDF bytes and diffs consecutive revisions.
5. **WebSocket longevity** — a scheduled runner cannot hold a socket for 24 h; the tracker runs in bounded windows (12 min every 15 min) and the gap is documented rather than hidden.

## 16. Security

No credentials, keys or tokens appear in this repository, in any report, or in any link.
Secrets are read only from the environment (`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`) and the
client refuses anything that is not a Kalshi demo host.

---

*Last integration pass: every link above points at a file that exists on `main`; the
dashboard is published to GitHub Pages by the deploy workflow; the ledger is verified on
every run.*

---

## Additional pack — session `arena/814a7b9c-savehumanity` (PR #26, merged on top)

A second, independently-built implementation of the same specification, kept
additive (unique `__sh<16hex>` file names, see `FILE_MANIFEST.json`) so both
packs coexist and can be compared/A-B tested by the integration agent:

| Resource | What it is |
|----------|------------|
| [SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md) | This pack's master index (all relative links verified) |
| [src/pipeline__sh49e7a8bb2f34a123.py](src/pipeline__sh49e7a8bb2f34a123.py) | End-to-end pipeline: collect → simulate (A/B) → 10 gates (≥75% + hard vetoes) → 1-unit staking → sealed ledger → settle → reports/dashboard |
| [src/gates__sh95949396a3ae20e8.py](src/gates__sh95949396a3ae20e8.py) | 10 validation gates with hard-veto semantics |
| [src/simulators__shf12fb27a7fc4b4a9.py](src/simulators__shf12fb27a7fc4b4a9.py) | Estimator A (ratings, pinned HCA) + Estimator B (player MC, injury redistribution); disagreement headline |
| [src/staking__sh9e233c20fbcd23ae.py](src/staking__sh9e233c20fbcd23ae.py) | 1-unit confidence staking (quarter-Kelly, capped 1.00) |
| [src/parlays__shb0ecbcb77b6be52c.py](src/parlays__shb0ecbcb77b6be52c.py) | Gaussian-copula parlay pricing at measured rho; naive product printed alongside |
| [src/ledger__sh6f39a7d5818cde9b.py](src/ledger__sh6f39a7d5818cde9b.py) | Hash-chained publish-before-tip ledger + frozen preregistrations |
| [src/kalshi_client__sh3540e5294dff36ee.py](src/kalshi_client__sh3540e5294dff36ee.py) | Demo-only signed REST + WS handlers, deterministic dedupe |
| [src/auth_check__shd62a83eb3c927277.py](src/auth_check__shd62a83eb3c927277.py) | Read-only demo auth check (runs first; secrets `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`) |
| [src/sports_data__sh16d241a67a536335.py](src/sports_data__sh16d241a67a536335.py) | Official finals feed (1 row/game), standings, 3-view stats, injury diffing |
| [src/weather__shef4ba2d87e9dd91a.py](src/weather__shef4ba2d87e9dd91a.py) | NWS forecast revisions vs Kalshi price reaction latency |
| [dashboard/index.html](dashboard/index.html) | Dual-surface (PROJECTION/BET) dashboard |
| [reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__shb0e521fd64552440.md](reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__shb0e521fd64552440.md) | Trade analysis report from verified 2026-12-25 seed run (G02 hard-veto demo) |
| [docs/limitations_and_flagged_review__sh511671696d86147b.md](docs/limitations_and_flagged_review__sh511671696d86147b.md) | Limitations & flagged-for-review (Issue #20–#23 tracking) |

Verified for this pack: 19/19 unit tests (`tests/test_system__sh3452af72c7c8dd7b.py`);
offline pipeline on verified live seed (SA 93 @ NY 91 final; Kalshi demo
KXNBAGAME Dec-29 $0.00 listings hard-vetoed, 0 bets, reasoned rejections).
No demo credentials existed in its sandbox, so no executed trades are claimed.

## SH2 parallel implementation (arena/37e08203, merged via PR #16)

An independent second implementation of the same spec lives in `src/*_sh2*.py`
(gates, sizing, estimators, simulation, ledger, Kalshi demo client with a
pure-Python RFC 8032-verified Ed25519 signer, tracker, weather lane, props
parlay pricing with measured rho, report/dashboard builders), with tests in
`tests/test_*_sh2*.py`, pre-registrations in `strategies/`, dated reports in
`reports/trade_analysis_report_*_sh2*.md`, and workflows
`.github/workflows/cycle.yml` / `daily-settle-and-pages.yml` /
`kalshi-auth-check.yml`. Its dashboard builds to `docs/sh2_dashboard.html`
(does not overwrite this integrated `docs/index.html`). Run its tests with
`python3 -m unittest discover -s tests` (stdlib only, no network/keys).
Design docs: `scientific_method_and_hypothesis_sh26ad35d317d9ce5e5.md`,
`limitations_and_review_log_sh2965a22b840fcc37c.md`,
`project_board_and_agent_coordination_sh2f1aef7046f3b9c5b.md`,
`suggestions_and_changes_log_sh26f1100d18c2c5ee7.md`,
`kalshi_demo_auth_runbook_sh2e5eff9aca1c23216.md`.

## Parallel implementation (session arena-d6aa0ec7, PR #12 merge)

PR #12 (branch `arena/d6aa0ec7-savehumanity`) was built in parallel with the
implementation above. To merge without overwriting either system, its code
lives in **`savehumanity/arena_d6aa/`** as a self-contained subpackage (own
dual Ed25519/RSA-PSS signer, demo REST/WS clients, gates engine, SQLite store,
report/dashboard generators). Shared module names take main's versions.

```bash
python3 -m savehumanity.arena_d6aa.cli run-demo   # offline seed pipeline (PAPER, labeled)
python3 -m savehumanity.arena_d6aa.cli report     # its TRADE ANALYSIS report + dashboard
python3 tests/test_system.py                      # its 12 unit tests
```
Its unique-id report is `reports/SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md`;
see `LIMITATIONS_AND_FLAGGED_REVIEW.md` for its flagged items. Both
implementations enforce demo-only hosts and ≥75% gates.

---

## arena/dc1ff319-savehumanity pack (PR #61)

This branch adds a second, independently-named implementation pack:
dual estimators (disagreement headline), 10 gates/event ≥75%, 1-unit
confidence staking, tamper-evident hash ledger + frozen
pre-registrations (SH-SIM-GATE-v1, SH-EXIT-v1), Kalshi DEMO client
(pure-Python Ed25519), native WS streaming, price-time tracker with
≥$0.10 jump/exit flags, weather revision-lag backtest, totals/spread
evaluation, gate ablation + OOS/by-league log-loss, and a split
PROJECTION/BET dashboard. Master index with verified links:
[SUPREME-MASTER-RESEARCH-LINKS__sh-10cee315f8e1669c.md](SUPREME-MASTER-RESEARCH-LINKS__sh-10cee315f8e1669c.md)
(branch: arena/dc1ff319-savehumanity). Live demo execution remains
gated on repo secrets KALSHI_KEY_ID / KALSHI_PRIVATE_KEY (owner
actions #20/#33).

## Session arena/8b3f8f36-savehumanity — PR #60 (stdlib-only parallel implementation)

A second, dependency-free implementation lives under hashed filenames
(`system/sh8b3f2a9c_*`, Windows-safe, collision-proof vs parallel sessions):
two estimators with **disagreement as headline confidence**, 10 validation
gates/event (≥75% to trade), standardized **1-unit confidence sizing**,
Kalshi demo REST + WebSocket clients, hash-chained ledger with frozen
pre-registrations, weather forecast-revision tracking, and projection/bet
dashboard surfaces. Entry point:
`python3 system/sh8b3f2a9c_e08a1218_main.py run --paper` (36 unit tests in
`tests/sh8b3f2a9c_2b541713_test_system.py`). Full index: PR #60 and the
"Session arena/8b3f8f36-savehumanity" section of
`SUPREME_MASTER_RESEARCH_LINKS.md`. Coordination: Issue #25.
