# ROI — bottom line

Across 207 signals with a verified outcome, one contract each held to settlement lost **$6.26** on **$109.26** staked — ROI **-5.7%** (win rate 49.8%, p=0.302607). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 16 more signal(s) are pending settlement and will enter this ranking automatically.

| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|
| 207 | 16 | 128/0/0 | $-6.26 | $109.26 | -5.7% | 0.303 | RANKED (losing, significant) |

## Strategies by ROI

| # | Strategy | n | ROI | Verdict |
|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 118 | -5.6% | RANKED (not significant) |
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

**effective_gate** — `edge_vs_market` shows a +15.7 pt ROI edge across 150 passes / 57 fails.  
_Proposed:_ Keep `edge_vs_market` as a hard requirement and re-measure at n>=100; if the edge survives, tighten its threshold under a new strategy id. (strong, nothing changed)

## Verify it yourself

```bash
python3 -m savehumanity.signal_roi --verify        # RECOMPUTES and compares
python3 -m savehumanity.signal_roi --explain <id>  # trace one row by hand
```

_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. Result fingerprint `42942d4f1b987591…`. Rule: 1 contract at the recorded price, held to verified settlement, net of the published taker fee._
