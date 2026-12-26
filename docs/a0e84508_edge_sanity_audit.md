# Edge-sanity audit & fix — branch `arena/a0e84508-savehumanity`

Date: 2026-12-26 (UTC). Scope: the SH-STRAT-005 market-slate path (`savehumanity/market_slate.py`,
gates in `savehumanity/validation.py`). Kalshi **demo only**. Evidence below is read from the
committed database `data/savehumanity.db` (no network access was used for this audit).

## 1. Finding

| # | Finding | Evidence (committed DB) | Status |
|---|---------|-------------------------|--------|
| A1 | A BET was placed at ask **$0.02** with model p = **0.261** (gap 0.241, EV $0.239/contract). It passed 9/10 gates. | `signals` id 81, `trades` id 1, ticker `KXNBAGAME-26DEC25PHILAL-LAL` | **FIXED** (blocked by new rule) |
| A2 | It was stopped out at $0.01 by the 50% HARD_STOP: a single 1-cent tick on a 2-cent contract is a 50% move. Realized P&L **−$1.25** on 125 contracts. | `trades` id 1, `exit_reason` HARD_STOP | Documented; price floor prevents recurrence |
| A3 | `EDGE_VS_MARKET` had **no upper bound and no price floor**; `EDGE_EV` was a **soft** gate, so 8/10 passes could place a bet with a broken edge. | `config.py` (`hard_gates` only PROVENANCE/RISK_LIMITS), `validation.py` | **FIXED** for the market path |
| A4 | **9 of 10 demo orders still show `resting`**; no fill or status refresh has been recorded. Realized P&L is therefore unknown for those positions. | `trades` status counts: resting 9, closed 1 | OPEN — see §5 |
| A5 | Two BET signals (**#140, #176**) have **no trade row** (order not placed, or failed silently). | `signals` decision=BET with no matching `trades.signal_id` | OPEN — see §5 |
| A6 | `settlements` table is **empty (0 rows)**. No outcome data exists, so no ROI, Brier score or calibration can be computed from realized results yet. | `settlements` = 0 | OPEN — blocks all performance claims |
| A7 | On every historical BET, model probability is **above** the ask (mean gap ≈ +0.11, all "yes"). Systematic upward bias is possible and is untested. | §3 table | OPEN — calibration question Q1 |

## 2. Change made (branch `arena/a0e84508-savehumanity`)

| File | Change |
|------|--------|
| `savehumanity/config.py` | Added `min_entry_price_usd=0.10`, `max_model_market_gap=0.20`, `market_hard_gates=("PROVENANCE","RISK_LIMITS","EDGE_VS_MARKET","EDGE_EV")`. Main-pipeline `hard_gates` unchanged. |
| `savehumanity/validation.py` | New `edge_vs_market_ok()`: edge must satisfy `min_edge_prob <= gap <= max_model_market_gap` **and** ask `>= min_entry_price_usd`. `evaluate_market_gates()` takes `entry_price_usd` (optional; legacy callers unchanged). `decision_from_gates()` takes optional `hard_gates`. |
| `savehumanity/market_slate.py` | Passes the ask into the gate and uses `cfg.market_hard_gates` for the decision. |
| `tests/test_edge_sanity_a0e84508.py` | 8 regression tests: audit case rejected at 8/10, price floor, gap cap, minimum edge, sane ledger trades still pass, negative EV hard-blocked, pipeline hard-gate list unchanged, legacy behaviour when ask not supplied. |
| `file_registry.json` | Regenerated (the registry test requires it to match the tree). |

Verification: `python -m pytest -q` → all tests pass (sandbox, Python 3.11, requirements.txt).
Live demo verification is **not** claimed: the sandbox cannot reach Kalshi, and the change takes effect
on the next scheduled Actions cycle.

## 3. Historical impact (replay of the 12 stored BET signals against the new rule)

| Signal | Ticker (short) | Ask | Model p | Gap | EV/contract | New result |
|-------:|----------------|----:|--------:|----:|------------:|------------|
| 81 | PHILAL-LAL | 0.02 | 0.261 | 0.241 | 0.239 | **BLOCK** (was −$1.25) |
| 82 | OKCMIN-OKC | 0.39 | 0.485 | 0.095 | 0.078 | PASS |
| 84 | PHXDAL-PHX | 0.36 | 0.465 | 0.105 | 0.089 | PASS |
| 87 | MEMLAC-LAC | 0.25 | 0.401 | 0.151 | 0.138 | PASS |
| 88 | CHAATL-CHA | 0.37 | 0.444 | 0.074 | 0.057 | PASS |
| 101 | PHILAC-LAC | 0.29 | 0.382 | 0.092 | 0.078 | PASS |
| 103 | CHAMIA-CHA | 0.35 | 0.429 | 0.079 | 0.063 | PASS |
| 105 | MILORL-MIL | 0.27 | 0.330 | 0.060 | 0.046 | PASS |
| 106 | OKCHOU-OKC | 0.29 | 0.424 | 0.134 | 0.120 | PASS |
| 110 | CLEBOS-CLE | 0.21 | 0.324 | 0.114 | 0.102 | PASS |
| 140 | TORORL-TOR | 0.41 | 0.462 | 0.052 | 0.035 | PASS |
| 176 | LACIND-LAC | 0.32 | 0.448 | 0.128 | 0.112 | PASS |

Result: 12 → 11 BET signals. The rule removes only the signal that lost money. It is a narrow guard, not a
performance claim. Mean gap of the surviving bets is ≈ 0.10, so the **systematic** question (A7) remains open.

## 4. Ranking tables

**Trades ranked by realized P&L (closed trades only):**

| Rank | Trade id | Ticker | Entry | Contracts | P&L | Note |
|-----:|---------:|--------|------:|----------:|----:|------|
| 1 | — | none with realized profit | — | — | — | No settlements yet (A6) |

**Signals ranked by EV/contract (BET decisions, pre-fix):**

| Rank | Signal | Ask | EV/contract | Gates passed | Post-fix |
|-----:|-------:|----:|------------:|-------------:|----------|
| 1 | 81 | 0.02 | 0.239 | 9/10 | BLOCK |
| 2 | 87 | 0.25 | 0.138 | 9/10 | PASS |
| 3 | 106 | 0.29 | 0.120 | 8/10 | PASS |
| 4 | 176 | 0.32 | 0.112 | 8/10 | PASS |
| 5 | 110 | 0.21 | 0.102 | 9/10 | PASS |

**Event type:** all 12 BET signals are NBA full-game moneylines (`KXNBAGAME`). No other sport produced a
BET in the stored ledger, so no cross-event ranking is possible yet.

**Gate pass rates (all evaluated signals, from `validation_gates`):**

| Gate | Passed | Evaluated | Rate |
|------|-------:|----------:|-----:|
| CONCENTRATION | 177 | 177 | 100% |
| SAMPLE_MC | 177 | 177 | 100% |
| FRESHNESS | 160 | 177 | 90% |
| EDGE_EV | 53 | 177 | 30% |
| LIQUIDITY | 83 | 177 | 47% |
| RISK_LIMITS | 42 | 177 | 24% |
| AGREEMENT | 118 | 177 | 67% |
| PROVENANCE | 89 | 177 | 50% |
| EDGE_VS_MARKET | 67 | 89 | 75% |
| INJURY_RISK | 88 | 88 | 100% |
| LUCK_BAND | 88 | 88 | 100% |
| EVENT_INTEGRITY | 89 | 89 | 100% |

Reading: EDGE_EV passes only 30% of evaluated signals, yet it was a soft gate. That is the mechanism that
let A1 through. PROVENANCE passes 50%, so half of all evaluated signals lacked official, hashed inputs.

## 5. Open items (not fixed here, logged for review)

- **A4 — order status never refreshed.** Need a read-only `GET /portfolio/orders` sync (demo only) that
  updates `trades.status` and fills, then a mark-to-market step. Without it, portfolio ROI is unknowable.
- **A5 — BET signals with no trade row (#140, #176).** Check whether the order call raised (logged to
  `limitations_log`) or was skipped. Needs the Actions log, which the sandbox cannot read.
- **A6 — no settlements.** The settlement path must run after official finals (`settlements` = 0).
- **A7 — calibration.** See §6, Q1.

## 6. Questions that would most improve performance (ordered)

1. **Q1 — Is the model biased upward versus the market on NBA moneylines?** Compare `model_prob` with the
   settled outcome for every signal (Brier, reliability curve), per team and per side.
2. **Q2 — Does the 50% HARD_STOP destroy value on any entry below $0.40?** Replay closed trades under a
   fixed-cents stop (for example −$0.10) against the same price paths.
3. **Q3 — Which gate is the most predictive of a positive settled return?** Logistic regression on the
   gate vector, with out-of-sample split by date.
4. **Q4 — Does EDGE_EV at a higher threshold (for example $0.05 vs the current $0.03) improve realized ROI?**
   Test on settled history; do not change the threshold without an out-of-sample check.
5. **Q5 — Why do 2 of 12 BETs have no trade row?** Fix the silent-failure path before measuring anything.
6. **Q6 — What is the realized fill rate at the ask for resting orders?** Quotes can move between
   signal and order.
7. **Q7 — Does the 7% fee assumption (`fee_rate`) match demo fills?** Refit from fill data.
8. **Q8 — Do injury-driven probability swings (INJURY_RISK) predict mispricing?** Only 88 evaluations exist.
9. **Q9 — Which signals are correlated?** Two bets on the same game or team should share risk. Measure
   pairwise return correlation once settlements exist.
10. **Q10 — What is the time-price path between signal and tip?** Compare the first and last quote per ticker.

## 7. Limitations (manual review)

- Sandbox has no Kalshi or official-sports network access. This audit is read-only against the committed DB.
- No settled outcomes exist, so no ROI, win rate or calibration result is claimed in this document.
- The 12-signal sample is far too small for any statistical conclusion.
- The change is verified by unit tests only, not by a live demo cycle.
