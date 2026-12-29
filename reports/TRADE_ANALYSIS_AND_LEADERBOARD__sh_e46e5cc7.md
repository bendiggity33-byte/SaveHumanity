# TRADE ANALYSIS & PERMANENT STRATEGY LEADERBOARD (`sh_e46e5cc7`)

- **Generated:** `2026-12-29T02:42:52.917983+00:00`
- **Branch:** `arena/e46e5cc7-savehumanity`
- **Primary Replay Archive:** `data/sh_c57367ad_trades.jsonl` (`32,658` trades, mode `research_replay_mtm`; IS 70% = `22,860`, OOS 30% = `9,798`)
- **Settlement basis:** only `506` trades (`1.55%`) exit at a settled 0/1 price. The other `32,152` exit at mid-trade mark-to-market prices. **Headline ROI below is mark-to-market unless labelled SETTLED.**
- **Hash-Chained Ledgers:** `data/LEDGER.jsonl` (`14,251` entries), `data/ledger_export.jsonl` (`672` entries)
- **Synthetic Separation (`TRADE_LOG.csv`):** `10` SYN/synthetic rows **excluded** from real ROI; `2,015` non-synthetic rows retained.
- **Sharp-Move Archive (`hca571eda900__jump_events.json`):** `466` events (`466` >= $0.10, `270` >= $0.20)

## 1. Permanent Strategy Leaderboard

Verdict rules: `PROMOTE` needs settled n>=30, settled ROI>+5%, settled Wilson-lo>40%, and positive full + OOS MTM ROI. MTM-only evidence can never PROMOTE.

| Rank | Strategy | Verdict | n (MTM) | Win% (95% Wilson) | MTM ROI% | MTM OOS ROI% | Settled n | Settled Win% | Settled ROI% | Max DD ($) |
|---:|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `sharp_reversion_h5` | **MONITOR** | 8,145 | 56.1% (55.0–57.2%) | +30.85% | +37.38% | 124 | 25.8% | +17.47% | 1.66 |
| 2 | `sharp_reversion_h20` | **MONITOR** | 8,145 | 52.5% (51.4–53.6%) | +27.72% | +30.92% | 126 | 25.4% | +16.19% | 3.45 |
| 3 | `sharp_reversion_h5_quoted` | **CANDIDATE_MTM_UNVERIFIED** | 39 | 48.7% (33.9–63.8%) | +25.09% | +43.71% | 3 | 66.7% | +155.53% | 0.44 |
| 4 | `sharp_momentum_h5_quoted` | **ELIMINATE_MTM** | 39 | 25.6% (14.6–41.1%) | -31.63% | -56.29% | 3 | 0.0% | -157.29% | 3.82 |
| 5 | `sharp_momentum_h20` | **ELIMINATE** | 8,145 | 12.1% (11.4–12.8%) | -33.65% | -36.49% | 126 | 13.5% | -17.40% | 1189.73 |
| 6 | `sharp_momentum_h5` | **ELIMINATE** | 8,145 | 9.6% (9.0–10.2%) | -36.78% | -42.95% | 124 | 12.1% | -18.65% | 1300.49 |

## 2. Mirror-Pair Check (Strategies That Are The Same Bet)

| Strategy A | Strategy B | Shared events | Opposite-side events | Interpretation |
|---|---|---:|---:|---|
| `sharp_momentum_h5` | `sharp_reversion_h5` | 7,835 | 7,835 (100.0%) | Mirror images: the two are one bet, not independent confirmation. |
| `sharp_momentum_h20` | `sharp_reversion_h20` | 7,835 | 7,835 (100.0%) | Mirror images: the two are one bet, not independent confirmation. |
| `sharp_momentum_h5_quoted` | `sharp_reversion_h5_quoted` | 39 | 39 (100.0%) | Mirror images: the two are one bet, not independent confirmation. |

## 3. Validation-Gate Count Ablation (K = 0..10 Minimum Gates Passed, MTM basis)

| Min Gates (K) | Retention% | n | Win% | Cum PnL ($) | ROI% | Max DD ($) | IS ROI% | OOS ROI% |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| >= 0 | 100.0% | 32,658 | 32.6% | -420.19 | -2.97% | 428.28 | -3.16% | -2.55% |
| >= 1 | 100.0% | 32,658 | 32.6% | -420.19 | -2.97% | 428.28 | -3.16% | -2.55% |
| >= 2 | 100.0% | 32,658 | 32.6% | -420.19 | -2.97% | 428.28 | -3.16% | -2.55% |
| >= 3 | 100.0% | 32,658 | 32.6% | -420.19 | -2.97% | 428.28 | -3.16% | -2.55% |
| >= 4 | 100.0% | 32,658 | 32.6% | -420.19 | -2.97% | 428.28 | -3.16% | -2.55% |
| >= 5 | 100.0% | 32,658 | 32.6% | -420.19 | -2.97% | 428.28 | -3.16% | -2.55% |
| >= 6 | 99.4% | 32,458 | 32.5% | -428.36 | -3.03% | 436.45 | -3.25% | -2.55% |
| >= 7 | 92.5% | 30,213 | 31.1% | -693.84 | -5.14% | 699.82 | -4.85% | -5.76% |
| >= 8 | 66.9% | 21,861 | 25.4% | -1318.74 | -13.19% | 1319.59 | -12.23% | -15.38% |
| >= 9 | 29.2% | 9,543 | 21.2% | -882.20 | -20.31% | 882.20 | -19.11% | -23.52% |
| >= 10 | 5.4% | 1,766 | 16.5% | -262.13 | -33.07% | 262.13 | -32.18% | -36.37% |

## 4. Single-Gate Marginal Ablation (MTM basis)

| Gate | Rule | Pass% | Pass ROI% | Fail ROI% | ROI Lift vs Baseline |
|---|---|---:|---:|---:|---:|
| `G01` | entry_price in [0.08, 0.92] | 85.2% | -3.21% | -0.75% | -0.25% |
| `G02` | hold_seconds >= 60 | 35.0% | -2.93% | -2.99% | +0.04% |
| `G03` | abs(jump_delta) >= 0.10 | 100.0% | -2.97% | +0.00% | +0.00% |
| `G04` | side aligned with jump direction | 50.0% | -35.21% | +29.28% | -32.24% |
| `G05` | fee_per_contract <= 0.04 | 100.0% | -2.97% | +0.00% | +0.00% |
| `G06` | entry_price outside [0.47, 0.53] | 63.0% | -2.57% | -3.50% | +0.40% |
| `G07` | hold_seconds <= 86400 | 100.0% | -2.97% | +0.00% | +0.00% |
| `G08` | entry_price <= 0.80 | 92.0% | -3.45% | -0.57% | -0.49% |
| `G09` | entry_price >= 0.15 | 81.7% | -2.87% | -6.32% | +0.10% |
| `G10` | abs(jump_delta) >= 0.15 | 86.6% | -2.90% | -3.48% | +0.07% |

## 5. Category / Market Breakdown (MTM basis)

| Category | n | Win% | Cum PnL ($) | ROI% | Max DD ($) | OOS ROI% |
|---|---:|---:|---:|---:|---:|---:|
| Crypto | 738 | 30.8% | -6.11 | -1.39% | 16.85 | -1.15% |
| Weather | 184 | 32.6% | -1.83 | -2.12% | 8.66 | -2.47% |
| Other | 1,476 | 32.6% | -15.31 | -2.18% | 19.98 | -1.66% |
| Finance | 148 | 27.0% | -2.03 | -2.42% | 2.58 | -2.42% |
| NBA | 22,360 | 30.7% | -304.00 | -2.96% | 312.69 | -2.64% |
| NFL | 7,340 | 38.5% | -86.55 | -3.50% | 91.55 | -3.21% |
| NCAA Football | 96 | 28.1% | -1.36 | -3.62% | 2.73 | -3.55% |
| Elections/Politics | 316 | 36.4% | -3.00 | -3.68% | 4.91 | -1.34% |

## 6. Entry Price Bucket Analysis (MTM basis)

| Entry Price Bucket | n | Win% | Cum PnL ($) | ROI% | Avg Fee ($) |
|---|---:|---:|---:|---:|---:|
| `0.00-0.09` | 4,288 | 37.9% | -12.49 | -6.51% | 0.0029 |
| `0.10-0.24` | 4,308 | 35.8% | -42.08 | -5.72% | 0.0098 |
| `0.25-0.39` | 4,018 | 35.7% | -60.65 | -4.72% | 0.0151 |
| `0.40-0.59` | 13,174 | 29.5% | -230.17 | -3.50% | 0.0175 |
| `0.60-0.74` | 3,184 | 32.6% | -48.00 | -2.21% | 0.0151 |
| `0.75-0.89` | 2,140 | 31.2% | -22.90 | -1.32% | 0.0107 |
| `0.90-1.00` | 1,546 | 29.1% | -3.90 | -0.26% | 0.0025 |

## 7. SUGGESTIONS & IMPROVEMENTS

1. **Gate-count result is MTM-only:** The best MTM OOS gate count is K>= 6 (-2.55%, n_OOS=9,796). This is not a settled result and should not be used for live demo sizing until re-tested on settled outcomes.
2. **Top leaderboard row:** `sharp_reversion_h5` (MONITOR) with MTM ROI `+30.85%`, but its settled n is only `124`. Momentum and reversion are mirror pairs (Section 2), so the reversion rows are not independent of the momentum rows.
3. **Promoted strategies:** none. No strategy qualifies for PROMOTE until settled n>=30 with positive settled ROI.
4. **Next experiment (hypothesis to test):** Collect settled outcomes for the sharp-move events (`hca571eda900`), then re-run this engine. Pre-register the settled-only gate set before testing.
5. **Data fix applied:** The sharp-move loader previously read a nonexistent `delta` field and reported 0 events >= $0.10. It now reads `move` (or `to_price - from_price`).
6. **Cost & tail filtering:** Review `G01` and `G05` lift in Section 4 before any demo execution, since average fees are small but tail entries dominate losses.

## 8. FLAGGED FOR REVIEW

- **MTM vs settlement:** `sh_c57367ad_trades.jsonl` is mark-to-market research replay. Only `1.5%` of exits are settled 0/1 prices. All leaderboard ROI is MTM unless labelled settled. Verdicts were revised accordingly (previous revision incorrectly marked reversion strategies PROMOTE).
- **Mirror strategies:** Momentum and reversion variants trade the same events on opposite sides, so their results are not independent. Treat them as one hypothesis tested in two directions.
- **Demo API Credentials:** Live Kalshi demo REST/WebSocket order execution requires GitHub Actions secrets `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` (Ed25519). This sandbox runs offline replay analysis only and never executes real-money trades.
- **Sandbox Egress:** Outbound internet access to Kalshi and ESPN hosts is restricted in this sandbox; live collection runs in GitHub Actions workflows.
- **Selection bias:** Settled subsets are trades that were held to resolution and may differ systematically from early-exited trades.
