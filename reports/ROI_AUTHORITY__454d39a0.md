# ROI authority decision (session arena/454d39a0, 2026-12-30)

Directive item 2: one authoritative ROI report, with actual, counterfactual and
synthetic results kept apart. Three ROI implementations existed and reported
different numbers for the same book. This page records which one is
authoritative, what each figure means, and why the rest are demoted.

## 1. The three implementations

| module | output | fee model | what it measures | verdict |
|---|---|---|---|---|
| `savehumanity/signal_roi.py` (`signal-roi-v1`) | `reports/SIGNAL_ROI_RANKING.md`, `reports/ROI_BOTTOM_LINE.md`, `data/roi/signal_roi_latest.json` | published Kalshi schedule, cent round-up (`kalshi_fees__sh22b68fa5`) | counterfactual: one contract per signal, held to settlement; reads signals + market_resolutions, never the `trades` table | **AUTHORITATIVE for counterfactual signal ROI** |
| `savehumanity/accounting_audit.py` (`accounting-audit-v1`, new) | `reports/ACCOUNTING_AUDIT__454d39a0.md`, `data/accounting/accounting_audit_latest.json` | none (recorded P&L only) | **actual**: each trade's recorded P&L, classified by evidence | **AUTHORITATIVE for actual ROI** |
| `savehumanity/roi_rank.py` | `reports/ROI_RANKING.md` | assumed `Config.fee_rate * p * (1-p)` | counterfactual ladder, Bonferroni | **Demoted**: assumed fee; not the publication path |
| `savehumanity/roi_rank__sh6cae3694.py` (`make roi-check`) | `reports/ROI_ANALYSIS.md` | assumed fee | counterfactual ladder plus a recorded-demo headline | **Demoted**: its "actual" headline mixed unconfirmed exit P&L (fixed this session, see §4) |

Why `signal_roi.py` is the counterfactual authority: it uses the published fee
schedule, is reproducible (input and result fingerprints, `--verify`), opens the
DB read-only, uses Benjamini-Hochberg across tables, and its module docstring
states the same one-contract metric the others use. Its numbers are the ones
the owner should cite for "what would signals have returned".

Why it is not the actual authority: it does not read the `trades` table. Actual
ROI must come from confirmed fills, which only `accounting_audit.py` classifies.

## 2. Figures as they stand on the committed DB (2026-12-30)

Each row is labelled with its evidence class. The rows are never summed.

**Actual (exchange-linked; `accounting_audit.py`):**

| item | value | source |
|---|---|---|
| Trades recorded | 32 (closed 5, executed 17, resting 10) | `trades` |
| Actual realized P&L, exchange-confirmed or status-inferred | **$0.00** (no trade has settled) | accounting audit |
| Closed-trade P&L excluded as UNCONFIRMED | $5.95 across 5 trades (ids 1, 2, 11, 21, 24) | exit sell never shown filled |
| Requested contracts on orders not held | 52 (resting, zero fills; not trades) | `trades` |
| Resolved on the exchange but still open | 8 | `market_resolutions` join |

**Counterfactual signal ROI (`signal_roi.py`, generated 2026-12-30T06:38:55Z):**

| item | value |
|---|---|
| Resolved signals (verified outcome) | 63 |
| Pending (NBA `KXNBAGAME`, close after 2026-12-30T06:41Z) | 160 |
| Excluded synthetic / look-ahead / bad data | 128 / 0 / 0 (all `SEED_SYNTHETIC`, strategies 001/002) |
| One-contract net P&L on $32.65 staked | −$1.65, ROI −5.1%, win rate 49.2% |
| Significance | p = 0.654; 0 strategies both ≥30 settled and significant |
| Model Brier vs market Brier | 0.2069 vs 0.2121 (n = 63) |

**Counterfactual ladder (`roi_rank__sh6cae3694.py`, demoted, shown only to explain the gap):**

| item | value |
|---|---|
| 12 BET signals replayed through the 1-unit ladder | +27.7% on $30.91 (n = 12, p ≈ 0.83) |
| `roi_rank.py` on the same BET population (assumed fee) | +35.8% (n = 12) |

The 27.7% vs 35.8% gap for the same 12 signals is a fee-model and sizing
difference, not new information. Neither number is an actual result. Both sit
on 12 signals and are not significant.

## 3. Discrepancies explained

* **63-signal book: −5.1% (`signal_roi`) vs −5.2% on $31.70 (`roi_rank`).** The
  denominators differ ($32.65 vs $31.70) and `roi_rank` uses the assumed fee.
* **BET subset: +27.7% (ladder) vs +35.8% (`roi_rank`).** Same signals, different
  fee and sizing rules.
* **"Actual demo +40.5%" in `ROI_ANALYSIS.md` (before this session).** That figure
  was the recorded P&L of five closed trades, four of which had no exit-fill
  confirmation. It is now excluded from actual (see §4). The true confirmed
  actual figure is $0.00 because nothing has settled on a confirmed fill.
* **Resolved/pending/synthetic counts.** 63 resolved + 160 pending + 128 synthetic
  = 351 signals. Resolved counts are consistent across the modules. The 160
  pending are all NBA signals whose games had not started at the 06:41Z snapshot.

## 4. Changes made to enforce this

* `roi_rank__sh6cae3694.py` now classifies each recorded P&L with
  `accounting_audit.classify_trade`. The ACTUAL headline counts only
  `EXCHANGE_CONFIRMED_*` and `LEGACY_STATUS_INFERRED` evidence. Unconfirmed P&L
  is reported on its own line. Regression test:
  `tests/test_roi_actual_vs_unconfirmed__454d39a0.py`.
* The committed artifacts (`reports/ROI_ANALYSIS.md`,
  `data/roi_rankings__sh6cae3694.json`) were regenerated with the module; the
  committed-artifact invariant tests pass.
* `signal_roi.py` and `roi_rank.py` are unchanged. Neither mixes actual trades
  into its counterfactual figures.

## 5. Rule for publishing any ROI figure

1. Actual figures come only from `accounting_audit` and count only the
   `ACTUAL_CLASSES`. Currently $0.00 actual.
2. Counterfactual figures come only from `signal_roi` (authoritative). Each is
   labelled "counterfactual, one contract, published fee".
3. Synthetic and backtested figures are never placed in a table with actual or
   counterfactual figures. Seed data (`SEED_SYNTHETIC`) is excluded everywhere.
4. Nothing is summed across these classes. A headline must name its class.
5. `roi_rank.py` and `roi_rank__sh6cae3694.py` figures may appear only with
   "assumed fee, demoted" labels, and never as a headline.

Losing and unfavorable results are kept. The current counterfactual result is
negative (−5.1%) and is reported as such.
