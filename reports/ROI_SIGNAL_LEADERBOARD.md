# ROI SIGNAL LEADERBOARD — simple realized results

_Generated 2026-12-29T06:12:00.065037Z · DB `dd56cf124df0bd12…` · frozen spec `SH-5B82E809-SETTLEMENT-REPLAY-v2`._

> **Bottom line: No signal is validated yet; rankings are exploratory.**

## The 30-second explanation

1. Buy a binary contract at its executable entry price.
2. Resolve it against Kalshi's verified YES/NO settlement (official finals are fallback evidence).
3. Subtract the explicitly assumed fee.
4. **ROI = net profit / entry cost.** Open trades and model predictions do not count.
5. Rank evidence quality before ROI, so a lucky one-market result cannot win the leaderboard.

## What the current production signal did

| Status | Signals | Independent markets | Wins | Cost | Net P&L | ROI | Cluster 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|
| TOO_SMALL | 10 | 10 | 4 | $23.70 | $+2.13 | +9.01% | -79.38% to +99.44% |

The interval resamples whole market tickers, not repeated pipeline rows. `TOO_SMALL` means fewer than 30 independent settled markets.

## Best gate configurations (equivalent signal sets collapsed)

| Rank | Status | Configuration | Markets | Net P&L | ROI | ROI 95% CI | Stable halves | Significant | Aliases |
|---:|---|---|---:|---:|---:|---:|:---:|:---:|---:|
| 1 | TOO_SMALL | `k5|prov+risk|ev0.0|disNone|px0.0` | 10 | $+2.13 | +9.01% | -79.38% to +99.44% | no | no | 16 |
| 2 | TOO_SMALL | `k5|prov+risk|ev0.0|disNone|px0.1` | 9 | $+4.81 | +22.67% | -72.06% to +122.27% | no | no | 16 |
| 3 | TOO_SMALL | `k9|prov+risk|ev0.0|disNone|px0.0` | 7 | $+1.38 | +8.23% | -70.60% to +94.92% | no | no | 4 |
| 4 | TOO_SMALL | `k9|prov+risk|ev0.0|disNone|px0.1` | 6 | $+4.05 | +28.36% | -63.47% to +125.45% | no | no | 4 |
| 5 | TOO_SMALL | `k5|prov+risk|ev0.0|dis0.15|px0.0` | 1 | $-2.56 | -104.13% | -104.13% to -104.13% | no | no | 104 |

## Best signal patterns

Patterns are descriptive slices, not newly frozen strategies. They become candidates for a future preregistration only after enough independent outcomes.

| Rank | Status | Pattern | Dimension | Markets | Wins | Net P&L | ROI | ROI 95% CI |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | TOO_SMALL | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | strategy | 10 | 4 | $+2.13 | +9.01% | -79.38% to +99.44% |
| 2 | TOO_SMALL | `category_NBA` | category | 10 | 4 | $+2.13 | +9.01% | -79.38% to +99.44% |
| 3 | TOO_SMALL | `confidence_low` | confidence | 10 | 4 | $+2.13 | +9.01% | -79.38% to +99.44% |
| 4 | TOO_SMALL | `league_NBA` | league | 10 | 4 | $+2.13 | +9.01% | -79.38% to +99.44% |
| 5 | TOO_SMALL | `gates_9_of_10` | gate_count | 6 | 3 | $+3.94 | +27.51% | -64.95% to +126.33% |
| 6 | TOO_SMALL | `price_30_40c` | entry_price | 4 | 3 | $+9.42 | +102.77% | -35.50% to +174.15% |
| 7 | TOO_SMALL | `price_20_30c` | entry_price | 4 | 1 | $-2.06 | -21.48% | -105.19% to +150.58% |
| 8 | TOO_SMALL | `gates_8_of_10` | gate_count | 3 | 1 | $+0.75 | +10.91% | -105.11% to +239.86% |
| 9 | TOO_SMALL | `gates_10_of_10` | gate_count | 1 | 0 | $-2.56 | -104.13% | -104.13% to -104.13% |
| 10 | TOO_SMALL | `price_40_50c` | entry_price | 1 | 0 | $-2.56 | -104.13% | -104.13% to -104.13% |
| 11 | TOO_SMALL | `price_00_10c` | entry_price | 1 | 0 | $-2.67 | -106.86% | -106.86% to -106.86% |

## Individual settled signals (descriptive only)

| Rank | Ticker | Side | Result | Entry | Gates | Net P&L | ROI |
|---:|---|:---:|:---:|---:|---|---:|---:|
| 1 | `KXNBAGAME-26DEC27OKCHOU-OKC` | YES | WIN | $0.29 | gates 8 of 10 | $+5.56 | +239.86% |
| 2 | `KXNBAGAME-26DEC27CHAMIA-CHA` | YES | WIN | $0.35 | gates 9 of 10 | $+4.44 | +181.16% |
| 3 | `KXNBAGAME-26DEC26CHAATL-CHA` | YES | WIN | $0.37 | gates 9 of 10 | $+3.68 | +165.86% |
| 4 | `KXNBAGAME-26DEC25OKCMIN-OKC` | YES | WIN | $0.39 | gates 9 of 10 | $+3.56 | +152.14% |
| 5 | `KXNBAGAME-26DEC26TORORL-TOR` | YES | LOSS | $0.41 | gates 10 of 10 | $-2.56 | -104.13% |
| 6 | `KXNBAGAME-26DEC26PHXDAL-PHX` | YES | LOSS | $0.36 | gates 8 of 10 | $-2.26 | -104.48% |
| 7 | `KXNBAGAME-26DEC27PHILAC-LAC` | YES | LOSS | $0.29 | gates 9 of 10 | $-2.44 | -104.97% |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | YES | LOSS | $0.27 | gates 8 of 10 | $-2.55 | -105.11% |
| 9 | `KXNBAGAME-26DEC26MEMLAC-LAC` | YES | LOSS | $0.25 | gates 9 of 10 | $-2.63 | -105.25% |
| 10 | `KXNBAGAME-26DEC25PHILAL-LAL` | YES | LOSS | $0.02 | gates 9 of 10 | $-2.67 | -106.86% |

## SUGGESTIONS & IMPROVEMENTS

| Priority | Evidence | Improvement | Promotion test |
|---|---|---|---|
| P0 | Only 10 independent emitted markets; interval spans large losses and gains. | Keep collecting verified settlements; do not change production thresholds from this sample. | Re-run after ≥30 independent tickers and require every validation condition. |
| P0 | 144 grid rows collapse to only 5 distinct signal sets. | Continue collapsing equivalent configurations before ranking to avoid fake multiplicity. | Unit test fingerprints and report alias counts on every run. |
| P1 | All currently settled tradable signals are NBA. | Accumulate independently preregistered weather, culture, elections/politics, mentions, and other category outcomes before cross-category comparison. | Report category only after executable entry plus verified settlement exists; never fill missing categories with synthetic ROI. |
| P1 | Fee is a frozen project assumption, not verified fill-level fee data. | Reconcile actual demo fills/fees when the API supplies them and show assumed versus observed ROI side by side. | Preserve this fee series as a frozen baseline; preregister the observed-fee amendment. |
| P2 | Price buckets are post-hoc descriptive slices. | Freeze any promising pattern before gathering its next outcomes. | Evaluate only future/OOS tickers; no retrospective promotion. |

## Reproduce exactly

```bash
python -m savehumanity.roi_analysis
```

Outputs: `reports/ROI_SIGNAL_LEADERBOARD.md`, `data/roi_signal_leaderboard.json`, `data/roi_signal_leaderboard.csv`, and `docs/roi.html`.

### Audit rules

- Formula: `ROI = 100 * (settlement payout - executable entry cost - assumed fee) / executable entry cost`
- Fee: `0.07 * price * (1-price) per contract`
- Validation: n>=30 independent tickers, positive chronological halves, Bonferroni significance, and positive cluster-bootstrap 95% lower bound.
- Deduplication: individual signals use earliest row per ticker+side; confidence intervals resample ticker clusters.
- Model-implied ROI is excluded. No real-money orders are made. The command is read-only except for report outputs.

## Recorded deviations

- main DB sha256 at run dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c != frozen 50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa; finals DB sha256 at run 4627bd75b8dfa680bc09482088b6e1d3a3d5d6c24013fa17b455f591e4fdbd33 != frozen 8d4e4f2736f74d89fd0f25123f94e592abad2b389fab0268fcfd69acedd32c89
- DEVIATION: v1 classify_settlement settlement_ts float() would have crashed on ISO-string settlement_ts at first real S1 match; v2 uses _to_epoch ISO parsing.
