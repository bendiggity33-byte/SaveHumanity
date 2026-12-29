# ROI — bottom line

Across 1 signals with a verified outcome, one contract each held to settlement made **$0.48** on **$0.52** staked — ROI **+93.2%** (win rate 100.0%, p=None). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below.

| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 0/0/0 | $+0.48 | $0.52 | +93.2% | — | NO EVIDENCE |

## Strategies by ROI

| # | Strategy | n | ROI | Verdict |
|---|---|---|---|---|
| 1 | `S` | 1 | +93.2% | NO EVIDENCE |

## Best individual signals (per-dollar ROI)

| Signal | Ticker | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|
| #1 | `KX-1` | $0.50 | WIN | $+0.48 | +93.2% |

## The single most important next step

**price_history_prerequisite** — No category has 100+ settled markets with a pre-close quote; the best is `NBA` with 1 of 1 settled markets (100.0% usable).  
_Proposed:_ Before adding signals to weather/economics/crypto/culture, fix the prerequisite: snapshot a two-sided quote at a fixed horizon before close for those series and store it with its timestamp. Without that, any category ROI number is lookahead. (structural, nothing changed)

## Verify it yourself

```bash
python3 -m savehumanity.signal_roi --verify        # RECOMPUTES and compares
python3 -m savehumanity.signal_roi --explain <id>  # trace one row by hand
```

_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. Result fingerprint `c73c8efc458f77b0…`. Rule: 1 contract at the recorded price, held to verified settlement, net of the published taker fee._
