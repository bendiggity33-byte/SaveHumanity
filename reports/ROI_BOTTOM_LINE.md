# ROI — bottom line

Across 189 signals with a verified outcome, one contract each held to settlement lost **$5.43** on **$99.43** staked — ROI **-5.5%** (win rate 49.7%, p=0.344164). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 34 more signal(s) are pending settlement and will enter this ranking automatically.

| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|
| 189 | 34 | 128/0/0 | $-5.43 | $99.43 | -5.5% | 0.344 | RANKED (losing, significant) |

## Strategies by ROI

| # | Strategy | n | ROI | Verdict |
|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 100 | -5.0% | RANKED (not significant) |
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

_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. Result fingerprint `bef45d778314bb9f…`. Rule: 1 contract at the recorded price, held to verified settlement, net of the published taker fee._
