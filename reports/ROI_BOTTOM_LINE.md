# ROI — bottom line

Across 141 signals with a verified outcome, one contract each held to settlement lost **$3.93** on **$73.93** staked — ROI **-5.3%** (win rate 49.6%, p=0.433432). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 82 more signal(s) are pending settlement and will enter this ranking automatically.

| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|
| 141 | 82 | 128/0/0 | $-3.93 | $73.93 | -5.3% | 0.433 | DIRECTIONAL (small n, negative) |

## Strategies by ROI

| # | Strategy | n | ROI | Verdict |
|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 52 | -4.2% | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | -5.9% | RANKED (not significant) |

## Best individual signals (per-dollar ROI)

| Signal | Ticker | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | $0.29 | WIN | $+0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | $0.30 | WIN | $+0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | $0.30 | WIN | $+0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | $0.35 | WIN | $+0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | $0.35 | WIN | $+0.63 | +173.2% |

## The single most important next step

**untested_gate** — `concentration` passed on every resolved signal, so its ROI contribution is unmeasured.  
_Proposed:_ Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. (structural, nothing changed)

## Verify it yourself

```bash
python3 -m savehumanity.signal_roi --verify        # RECOMPUTES and compares
python3 -m savehumanity.signal_roi --explain <id>  # trace one row by hand
```

_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. Result fingerprint `e53a2d9daaf56f87…`. Rule: 1 contract at the recorded price, held to verified settlement, net of the published taker fee._
