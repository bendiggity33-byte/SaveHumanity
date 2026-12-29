# ROI — simple version (ranked signals, realistic labels)

_One report, three meanings of ROI, never blended. Read the labels:_
**BOOKED** = demo trades already closed · **REALIZED** = signals settled vs verified outcomes · **MODEL-IMPLIED\*** = expected *if the model were right* (not profit).

## TL;DR

- **Verdict:** Best realized group on the primary (deduped, 1-contract) basis is `SH-STRAT-005-market-slate-neutral-fullgame-v1` at ROI -5.5% (n=27 settled signals, 14 distinct games, status PROVISIONAL). Stored-BET ladder replay: $+2.13 net on $23.70 cost (ROI 9.01%, p=0.826175 — not statistically significant, i.e. consistent with luck at this n). The settled pool is only 27 deduped signals over 14 distinct games (promotion needs >=30 settled signals over >=10 distinct games in one group). No group is promotable yet — treat every ROI above as provisional. Booked demo trades: 2 settled/closed, ROI -12.2%.
- **Best realized signal group (deduped, 1 contract each):** `SH-STRAT-005-market-slate-neutral-fullgame-v1` — ROI -5.5%, net $-0.73 on $13.32 cost, n=27, 14 distinct games (PROVISIONAL).
- **Stored BETs at real ladder stakes:** net $+2.13 on $23.70 cost, ROI +9.0%, n=10 bets, p=0.826175 (REALIZED).
- **Booked demo trades:** net $-0.59 on $4.84, ROI -12.2%, n=2 settled/closed of 24 trades (BOOKED).
- **Model expectation for stored BET signals:** model-implied ROI +28.8% over n=18 deduped signals (MODEL-IMPLIED* — a forecast, not money won; BET subset is selected for +EV, so this flatters by construction).

## Reproduce it (offline, read-only, ~seconds)

```bash
python -m savehumanity.roi            # regenerate ROI_SIMPLE.md/.json/.csv in reports/
python -m savehumanity.roi --check    # recompute and verify outputs match the DB
```

- Inputs: canonical DB `data/savehumanity.db` opened read-only; signals joined to `market_resolutions` (S1) then main-DB finals (S3), seed/synthetic excluded, lookahead (settlement at/before signal time) excluded. Legacy ESPN finals DB is **not** read.
- Input hash (determines every number below): `9524e4d7bc6f8474…` · full content hash: `df72e880fa452ab1…` · DB file SHA-256 at run: `dd56cf124df0bd12…` (file hash moves with price ticks; input hash does not).
- Generated 2026-12-29T06:16:37Z UTC. Fee ASSUMED 0.07 × price×(1−price) per contract.
- Outputs: `reports/ROI_SIMPLE.md` (this file) · `reports/roi_simple.json` · `reports/roi_signals.csv` (all settled signals ranked) · `reports/roi_rankings.csv`.

## The one formula

Kalshi contracts pay $1 if they win. Buy 1 contract at price `c` (e.g. $0.40 = 40¢):

- **Win:** profit = `1 − c − fee`. At $0.40: `1 − 0.40 − 0.017 ≈ +$0.58`.
- **Lose:** profit = `−c − fee`. At $0.40: `−0.40 − 0.017 ≈ −$0.42`.
- **ROI = total profit ÷ total spent on contracts.** Cheap winners show huge ROI% (win at $0.10 ≈ +800%) and every loser is ≈ −100%, so *individual* ROI mostly says "was it cheap?" — rank **groups** of similar signals (below), not single trades.

## 1. BOOKED — demo trades already closed (ground truth, tiny n)

- Trades: 24 total · 2 settled/closed · 22 still resting (exposure, not results).
- Net $-0.59 on $4.84 spent → ROI -12.2%; win rate 50.0%; max drawdown $1.25.

| Strategy | Status | Settled | Net $ | ROI |
|---|---|---:|---:|---:|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 2 | $-0.59 | -12.2% |
| `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL | 0 | — | — |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL | 0 | — | — |

## 2. REALIZED — settled signals, 1 contract each (primary ranking)

- Coverage: 297 stored signals → 51 settled (120 seed excluded, 126 unresolved, 0 lookahead excluded) → **27 deduped** (first signal per strategy+ticker+side) over 14 distinct games (27 distinct tickers raw). Deduped is primary because the same game is re-signalled every cycle — raw n flatters significance.
- Raw (reconciles to the frozen settlement replay): n=51, net $-1.33 on $25.55, ROI -5.2%, win rate 49.0%.
- Deduped primary: n=27, net $-0.73 on $13.32, ROI -5.5%, win rate 48.1%, max drawdown $1.67.

> Ranking rule: RANKED groups (≥30 settled signals over ≥10 distinct games) always sort above PROVISIONAL ones — a 3-trade wonder cannot top the board. Within a tier: ROI ↓, net $ ↓, n ↓.

### Best signal groups by strategy (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 27 | 14 | 48.1% | 13.32 | $-0.73 | -5.5% | -4.7% |

### Did more gates help? By gates passed (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `9/10` | PROVISIONAL | 6 | 6 | 50.0% | 1.67 | $+1.25 | +75.0% | +39.2% |
| 2 | `6/10` | PROVISIONAL | 6 | 5 | 66.7% | 3.73 | $+0.18 | +4.7% | -12.7% |
| 3 | `8/10` | PROVISIONAL | 5 | 4 | 40.0% | 1.97 | $-0.05 | -2.4% | +7.4% |
| 4 | `7/10` | PROVISIONAL | 10 | 8 | 40.0% | 5.95 | $-2.11 | -35.4% | -16.0% |

### Did the BET/REJECT decision help? (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `BET` | PROVISIONAL | 9 | 9 | 44.4% | 2.59 | $+1.29 | +49.7% | +35.1% |
| 2 | `REJECT` | PROVISIONAL | 18 | 13 | 50.0% | 10.73 | $-2.01 | -18.8% | -14.3% |

### Stored BETs at the real 1-unit ladder stakes (REALIZED)

- n=10 bets (skipped 0), win rate 40.0%, net $+2.13 (gross $+3.30, fees $+1.17) on $23.70 cost → ROI +9.0%, max drawdown $7.45, t=0.2261, p=0.826175.
- Dedup per ticker: net $+2.13, ROI +9.0%.
- Gate-threshold sweep on the *same* settled signals (hard gates provenance+risk, EV≥0, price≥$0.10, no disagreement cap; only the pass-count k varies — the frozen 144-grid's top rows, so k5..k8 should read n=9, +$4.81):

| Config | Status | Bets | Win% | Net $ | ROI | p |
|---|---|---:|---:|---:|---:|---:|
| `k>=9/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` | PROVISIONAL | 6 | 50.0% | $+4.05 | +28.4% | 0.633717 |
| `k>=5/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` | PROVISIONAL | 9 | 44.4% | $+4.81 | +22.7% | 0.654806 |
| `k>=6/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` | PROVISIONAL | 9 | 44.4% | $+4.81 | +22.7% | 0.654806 |
| `k>=7/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` | PROVISIONAL | 9 | 44.4% | $+4.81 | +22.7% | 0.654806 |
| `k>=8/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` | PROVISIONAL | 9 | 44.4% | $+4.81 | +22.7% | 0.654806 |
| `k>=10/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` | PROVISIONAL | 1 | 0.0% | $-2.56 | -104.1% | None |

_The full 144-config frozen grid lives in `reports/SETTLEMENT_REPLAY__sh5b82e809.md`; its headline (stored-BET +$2.13 on $23.70) must match the line above — if it ever doesn't, `--check` failing is the alarm._

## 3. Best & worst individual settled signals (deduped, 1 contract each)

For audit, not decisions: ROI here mostly reflects entry price (see formula).

| Result | Ticker | Side | Decision | Gates | Price | Model p | Net $/ct | ROI |
|---|---|---|---|---|---:|---:|---:|---:|
| WIN | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | BET | 8/10 | 0.29 | 0.424125 | $+0.70 | +239.9% |
| WIN | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | BET | 9/10 | 0.35 | 0.429025 | $+0.63 | +181.2% |
| WIN | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | BET | 9/10 | 0.37 | 0.443525 | $+0.61 | +165.9% |
| WIN | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | BET | 9/10 | 0.39 | 0.48505 | $+0.59 | +152.1% |
| WIN | `KXNBAGAME-26DEC26DETCHI-DET` | yes | REJECT | 6/10 | 0.58 | 0.60595 | $+0.40 | +69.5% |
| WIN | `KXNBAGAME-26DEC27PORDET-DET` | yes | REJECT | 6/10 | 0.58 | 0.578925 | $+0.40 | +69.5% |
| WIN | `KXNBAGAME-26DEC26TORORL-ORL` | yes | REJECT | 7/10 | 0.59 | 0.521775 | $+0.39 | +66.6% |
| WIN | `KXNBAGAME-26DEC27MEMLAL-LAL` | yes | REJECT | 8/10 | 0.62 | 0.579975 | $+0.36 | +58.6% |
| WIN | `KXNBAGAME-26DEC26PHXDAL-DAL` | yes | REJECT | 6/10 | 0.65 | 0.5296 | $+0.33 | +51.4% |
| WIN | `KXNBAGAME-26DEC27INDDEN-DEN` | yes | REJECT | 7/10 | 0.66 | 0.640125 | $+0.32 | +49.1% |
| LOSS | `KXNBAGAME-26DEC27OKCHOU-HOU` | yes | REJECT | 6/10 | 0.72 | 0.570625 | $-0.73 | -102.0% |
| LOSS | `KXNBAGAME-26DEC27CHAMIA-MIA` | yes | REJECT | 7/10 | 0.67 | 0.5597 | $-0.69 | -102.3% |
| LOSS | `KXNBAGAME-26DEC26CHAATL-ATL` | yes | REJECT | 7/10 | 0.64 | 0.5503 | $-0.66 | -102.5% |
| LOSS | `KXNBAGAME-26DEC25OKCMIN-MIN` | yes | REJECT | 7/10 | 0.62 | 0.50945 | $-0.64 | -102.7% |
| LOSS | `KXNBAGAME-26DEC26DETCHI-CHI` | yes | REJECT | 7/10 | 0.44 | 0.383475 | $-0.46 | -103.9% |
| LOSS | `KXNBAGAME-26DEC27PORDET-POR` | yes | REJECT | 6/10 | 0.44 | 0.410175 | $-0.46 | -103.9% |
| LOSS | `KXNBAGAME-26DEC26TORORL-TOR` | yes | REJECT | 7/10 | 0.43 | 0.46725 | $-0.45 | -104.0% |
| LOSS | `KXNBAGAME-26DEC27MEMLAL-MEM` | yes | REJECT | 8/10 | 0.43 | 0.3946 | $-0.45 | -104.0% |
| LOSS | `KXNBAGAME-26DEC27INDDEN-IND` | yes | REJECT | 7/10 | 0.37 | 0.3449 | $-0.39 | -104.4% |
| LOSS | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | BET | 8/10 | 0.36 | 0.465425 | $-0.38 | -104.5% |

Full ranked list (every deduped settled signal): `reports/roi_signals.csv`.

### By entry price (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `$0.50-0.70` | PROVISIONAL | 9 | 9 | 66.7% | 5.61 | $+0.24 | +4.3% | -12.2% |
| 2 | `$0.70-0.90` | PROVISIONAL | 4 | 4 | 75.0% | 3.01 | $-0.06 | -2.1% | -21.8% |
| 3 | `$0.10-0.30` | PROVISIONAL | 4 | 4 | 25.0% | 1.10 | $-0.16 | -14.2% | +34.7% |
| 4 | `$0.30-0.50` | PROVISIONAL | 9 | 9 | 33.3% | 3.58 | $-0.73 | -20.4% | +2.6% |
| 5 | `<$0.10` | PROVISIONAL | 1 | 1 | 0.0% | 0.02 | $-0.02 | -106.9% | +1196.9% |

### By model probability (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `0.6-0.7` | PROVISIONAL | 3 | 3 | 100.0% | 2.00 | $+0.95 | +47.7% | -7.2% |
| 2 | `0.4-0.5` | PROVISIONAL | 8 | 8 | 50.0% | 2.88 | $+0.99 | +34.5% | +18.0% |
| 3 | `0.5-0.6` | PROVISIONAL | 10 | 10 | 60.0% | 6.62 | $-0.77 | -11.7% | -18.0% |
| 4 | `0.3-0.4` | PROVISIONAL | 5 | 5 | 0.0% | 1.80 | $-1.88 | -104.4% | -2.4% |
| 5 | `0.2-0.3` | PROVISIONAL | 1 | 1 | 0.0% | 0.02 | $-0.02 | -106.9% | +1196.9% |

### By model EV/contract (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `EV>=$0.10` | PROVISIONAL | 3 | 3 | 33.3% | 0.56 | $+0.41 | +73.4% | +88.8% |
| 2 | `EV $0-0.02` | PROVISIONAL | 1 | 1 | 100.0% | 0.58 | $+0.40 | +69.5% | +1.5% |
| 3 | `EV $0.05-0.10` | PROVISIONAL | 5 | 5 | 60.0% | 1.76 | $+1.16 | +65.9% | +20.8% |
| 4 | `EV<0` | PROVISIONAL | 16 | 13 | 50.0% | 9.72 | $-1.97 | -20.3% | -16.1% |
| 5 | `EV $0.02-0.05` | PROVISIONAL | 2 | 2 | 0.0% | 0.70 | $-0.73 | -104.4% | +9.5% |

### By league (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `NBA` | PROVISIONAL | 27 | 14 | 48.1% | 13.32 | $-0.73 | -5.5% | -4.7% |

### By Kalshi category (REALIZED, deduped)

| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `NBA` | PROVISIONAL | 27 | 14 | 48.1% | 13.32 | $-0.73 | -5.5% | -4.7% |

## 4. MODEL-IMPLIED* — what we *expect* if the model is right (not profit)

Same formula, but using the model's probability instead of the realized outcome (expected profit per contract = p − c − fee). Useful for ranking hypotheses; it has been wildly optimistic before (+26% to +108% in the gate tournament) while realized ROI was near zero — that gap *is* the calibration problem to fix.

| Strategy | Signals (deduped, non-seed) | Model ROI* | Model EV $/ct total |
|---|---:|---:|---:|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 47 | -7.3% | $-1.74 |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 50 | -8.4% | $-2.19 |

## 5. What would make an ROI trustworthy?

- [ ] A group reaches RANKED: ≥30 settled signals over ≥10 **distinct games** (today: 27 deduped signals over 14 games — not there).
- [ ] p < 0.05 on per-trade ROI *and* positive in both time halves (walk-forward).
- [ ] It survives dedup (first signal per ticker) — repeated cycles are not new evidence.
- [ ] MODEL-IMPLIED and REALIZED agree in sign; a big gap means fix the model, not the gates.
- [ ] Re-run `--check` after new settlements land; ranks must update from data, not edits.

## Appendix — where the old numbers went

| Old home | What it was | Here |
|---|---|---|
| `reports/STRATEGY_LEADERBOARD.md` (`leaderboard.py`) | BOOKED demo-trade ROI | §1 |
| `reports/SETTLEMENT_REPLAY__sh5b82e809.md` | REALIZED 144-config grid, stored-BET ladder | §2 (+ladder) |
| `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (`gate_tournament.py`) | MODEL-IMPLIED ROI* | §4 |
| `reports/GATE_SWEEP_AND_SETTLEMENT_AUDIT__shf7b3867f.md` | older EV-layer sweep, penny-price inflation | superseded; price floor ≥$0.10 in §2 sweep |
| `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` | everything, 60+ KB | unchanged; §2–3 here are the 2-minute summary |

_Generated by `savehumanity/roi.py` from the canonical DB read-only. Reproduce: `python -m savehumanity.roi` · Verify: `python -m savehumanity.roi --check`._
