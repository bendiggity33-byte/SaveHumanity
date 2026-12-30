# ROI — bottom line

Across 63 signals with a verified outcome (16 unique games; signals repeat within a game), one contract each held to settlement lost **$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%; game-clustered p=3.5e-08, naive signal-level p=0.65). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 160 more signal(s) are pending settlement and will enter this ranking automatically.

| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|
| 63 | 160 | 128/0/0 | $-1.65 | $32.65 | -5.1% | 3.55e-08 | DIRECTIONAL (small n, negative) |

## Strategies by ROI

| # | Strategy | n | ROI | Verdict |
|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | -5.1% | DIRECTIONAL (small n, negative) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | -3.7% | NO EVIDENCE |

## Best individual signals (per-dollar ROI)

| Signal | Ticker | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | $0.29 | WIN | $+0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | $0.30 | WIN | $+0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | $0.30 | WIN | $+0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | $0.35 | WIN | $+0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | $0.35 | WIN | $+0.63 | +173.2% |

## The single most important next step

**sample_is_the_constraint** — 160 signals are pending versus 63 resolved; coverage is 28.25% of the scoreable universe.  
_Proposed:_ Run the resolution backfill on a schedule (it is read-only) and do not tune thresholds until resolved n at least doubles — tuning at this n is overfitting. (structural, nothing changed)

## Verify it yourself

```bash
python3 -m savehumanity.signal_roi --verify        # RECOMPUTES and compares
python3 -m savehumanity.signal_roi --explain <id>  # trace one row by hand
```

_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. Result fingerprint `6a5e466ccee802f9…`. Rule: 1 contract at the recorded price, held to verified settlement, net of the published taker fee._
