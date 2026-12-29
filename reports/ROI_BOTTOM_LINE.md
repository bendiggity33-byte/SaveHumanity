# ROI — bottom line

No stored signal has a verified outcome yet, so no ROI can be ranked. 8 signal(s) are synthetic fixtures (fictional teams/prices) and can never settle, so they are excluded rather than counted as zero.

| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 8/0/0 | — | — | — | — | NO DATA |

## Strategies by ROI

_No strategy has a verified outcome yet._

## Best individual signals (per-dollar ROI)

| Signal | Ticker | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|
| — | _no resolved signals_ | — | — | — | — |

## The single most important next step

**no_data** — No signal has a verified outcome yet.  
_Proposed:_ Prioritise resolution coverage (backfill workflow) before any threshold work. (n/a, nothing changed)

## Verify it yourself

```bash
python3 -m savehumanity.signal_roi --verify        # RECOMPUTES and compares
python3 -m savehumanity.signal_roi --explain <id>  # trace one row by hand
```

_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. Result fingerprint `9408827482f6567e…`. Rule: 1 contract at the recorded price, held to verified settlement, net of the published taker fee._
