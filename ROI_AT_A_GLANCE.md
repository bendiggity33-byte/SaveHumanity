# ROI — at a glance

> **The 4.0 front door.** One page, every number below reproduces from committed artifacts (fingerprint `a6bd3d5f74ed6fda…`). Full method: `reports/ROI_ANALYSIS.md`. Read in 60 seconds.

_No wall-clock fields — byte-stable; `--check` fails on any drift._

## 1. The bottom line, in plain words

Across 63 signals with a verified outcome, one contract each held to settlement lost **$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%, p=0.653766). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 160 more signal(s) are pending settlement and will enter this ranking automatically.

| What | Value |
|---|---|
| Resolved signals | **63** |
| Pending settlement | 160 |
| Excluded (synthetic/bad) | 128 / 0 |
| Net P&L (one-contract rule) | **$-1.65** |
| Staked | $32.65 |
| ROI | **-5.1%** |
| Win rate | 49.2% (31/63) |
| p-value (win rate) | 0.653766 |
| Max drawdown | $2.24 |
| Verdict | **RANKED (not significant)** |

**Ladder replay (what the system would have staked, 1-unit confidence ladder):** BET-signals **$+8.57** net on $30.91 (**+27.7%**, n=12) · all-settled **$+7.34** net on $61.73 (**+11.9%**, n=24 bets / 63 settled).

## 2. What the three packs measure

All three are reproduced from the same committed databases, by different rules:

| Pack | Command | Rule | Trust |
|---|---|---|---|
| [SIGNAL_ROI_RANKING](reports/SIGNAL_ROI_RANKING.md) | `python3 -m savehumanity.signal_roi --verify` | 1 contract at the recorded price, held to verified settlement, net of ASSUMED fee | RANKED (n≥30) rows only; everything else directional |
| [ROI_ANALYSIS (ladder)](reports/ROI_ANALYSIS.md) | `python3 -m savehumanity.roi_rank__sh6cae3694 --check` | real 1-unit confidence staking ladder, net of ASSUMED fee | Kernel numbers; gate-grid rows are hypotheses, never promotable |
| [ROI_RANKING (snapshot)](reports/ROI_RANKING.md) | `python3 -m savehumanity.roi_rank rank --check` | counterfactual flat stake at the stored price, net of ASSUMED fee; snapshot-based | n≥30 Bonferroni-ranked groups; walk-forward check is descriptive |

**One-line intuition:** a win pays `1 − price` and the loss costs `price`; the ASSUMED fee is `0.07 × price × (1 − price)` per contract. Everything on this page is that arithmetic, grouped differently.

## 3. Strategies ranked by ROI (one-contract baseline)

_Ranked rows first; n < 30 is a hint, not a ranking._

| # | Strategy | n | W/L | Win % | ROI | p | Verdict |
|---|---|---:|---:|---:|---:|---:|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | **-5.1%** | 0.657189 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | **-3.7%** | 0.945975 | NO EVIDENCE |

## 4. Best signals by ROI (one-unit confidence ladder)

_Ranked by realized ladder ROI: net PnL ÷ ladder cost, hold-to-settlement, plain fees. Small-cost rows show extreme ROI% — read the cost column._

| # | Signal | Ticker | Side | Gates | Price | Outcome | Cost | Net | Ladder ROI |
|---|---:|---|---|---:|---:|---|---:|---:|---:|
| 1 | #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8/10 | $0.29 | WIN | $2.32 | **$+5.56** | **+239.9%** |
| 2 | #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 8/10 | $0.30 | WIN | $2.40 | **$+5.48** | **+228.4%** |
| 3 | #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 7/10 | $0.30 | WIN | $2.40 | **$+5.48** | **+228.4%** |
| 4 | #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 9/10 | $0.35 | WIN | $4.90 | **$+8.88** | **+181.2%** |
| 5 | #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 9/10 | $0.35 | WIN | $2.45 | **$+4.44** | **+181.2%** |
| 6 | #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 8/10 | $0.35 | WIN | $2.45 | **$+4.44** | **+181.2%** |
| 7 | #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 9/10 | $0.37 | WIN | $2.22 | **$+3.68** | **+165.9%** |
| 8 | #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 9/10 | $0.39 | WIN | $2.34 | **$+3.56** | **+152.1%** |
| 9 | #92 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | 6/10 | $0.58 | WIN | $2.32 | **$+1.61** | **+69.5%** |
| 10 | #142 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | 7/10 | $0.60 | WIN | $2.40 | **$+1.53** | **+63.9%** |


## 5. Best signals by per-dollar ROI (one-contract baseline)

_Same rule as the strategies above; the top-of-list is noisy by construction (cheap longshot winners always top it). Read §1 alongside it._

| # | Signal | Ticker | Side | Gates | Price | Outcome | Net | ROI |
|---|---:|---|---|---:|---:|---|---:|---:|
| 1 | #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8/10 | $0.29 | WIN | $+0.70 | **+228.4%** |
| 2 | #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 8/10 | $0.30 | WIN | $+0.69 | **+217.8%** |
| 3 | #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 7/10 | $0.30 | WIN | $+0.69 | **+217.8%** |
| 4 | #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 9/10 | $0.35 | WIN | $+0.63 | **+173.2%** |
| 5 | #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 8/10 | $0.35 | WIN | $+0.63 | **+173.2%** |
| 6 | #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 9/10 | $0.35 | WIN | $+0.63 | **+173.2%** |
| 7 | #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 9/10 | $0.37 | WIN | $+0.61 | **+158.8%** |
| 8 | #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 9/10 | $0.39 | WIN | $+0.59 | **+145.9%** |
| 9 | #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 7/10 | $0.44 | WIN | $+0.54 | **+118.7%** |
| 10 | #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 7/10 | $0.47 | WIN | $+0.51 | **+105.1%** |

## 6. Gate-configuration grid (frozen 144-config search)

_144 frozen configs · **0 STABLE** · 0 Bonferroni-significant (α=0.000347) · 120 net-positive._

| # | Config | Bets | Win % | Net | ROI | p | STABLE |
|---|---|---:|---:|---:|---:|---:|:--:|
| 1 | `k5|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | 0.5779 | no |
| 2 | `k5|prov+risk|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | 0.5779 | no |
| 3 | `k6|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | 0.5779 | no |
| 4 | `k6|prov+risk|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | 0.5779 | no |
| 5 | `k7|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | 0.5779 | no |

These rows are **not promotable** — no config has both a STABLE flag and Bonferroni significance. The grid exists so the wrong config cannot be promoted by a lucky winner; the pre-registration guardrails are doing their job.

## 7. Reproduce it

```bash
python -m savehumanity.roi_reproduce          # ONE COMMAND — everything below
# or, pack by pack:
#   python3 -m savehumanity.signal_roi --verify
#   python3 -m savehumanity.roi_rank__sh6cae3694 --check
#   python3 -m savehumanity.roi_rank rank --check
```

Reproducible without ANY DB, network or keys:

```bash
python3 -m savehumanity.roi_rank rank --check    # snapshot pack
python3 -m savehumanity.roi_glance --check     # this page
```

Tests:

```bash
python3 -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh6cae3694.py \
  tests/test_roi_rank__sh214a4f89.py tests/test_roi_glance.py -q
```

## 8. Where the details live

| Doc | What it is |
|---|---|
| [SIGNAL_ROI_RANKING](reports/SIGNAL_ROI_RANKING.md) | 1 contract at the recorded price, held to verified settlement, net of ASSUMED fee — see the doc's honesty notes |
| [ROI_ANALYSIS (ladder)](reports/ROI_ANALYSIS.md) | real 1-unit confidence staking ladder, net of ASSUMED fee — see the doc's honesty notes |
| [ROI_RANKING (snapshot)](reports/ROI_RANKING.md) | counterfactual flat stake at the stored price, net of ASSUMED fee; snapshot-based — see the doc's honesty notes |
| [reports/ROI_BOTTOM_LINE.md](reports/ROI_BOTTOM_LINE.md) | 20-line bottom line |
| [docs/ROI_IN_60_SECONDS.md](docs/ROI_IN_60_SECONDS.md) | Method walkthrough + fee arithmetic |
| [reports/SETTLEMENT_REPLAY__sh5b82e809.md](reports/SETTLEMENT_REPLAY__sh5b82e809.md) | Gate/replay method (R3/R4 source) |
| [reports/SUGGESTIONS_AND_CHANGES.md](reports/SUGGESTIONS_AND_CHANGES.md) | Second pack's honest status |

## 9. Honest limits (read before acting)

- **Sample is small**: 351 stored signals → 63 settled / 160 pending / 128 synthetic-excluded. Distinct settled games: 16, tickers: 31.
- **No config is promotable**: 0/144 frozen grid configs are STABLE and 0 are Bonferroni-significant. Everything on this page is a hypothesis until ≥30 distinct settled games accumulate (current: 16).
- **Fees are ASSUMED** (7% of price×(1−price) per contract) and NOT verified against the live Kalshi schedule. Sizing off this page before that check is a mistake.
- **Model-implied numbers are not profit.** R6 leaderboard (frozen model probabilities) is a hypothesis ranking, never a trade.
- **Seeded/synthetic rows are excluded everywhere and never scored.**
- **One game moves everything**: n=63 across 16 games means a single event can swing a group's ROI by tens of percent.

---

_Regenerated by `python3 -m savehumanity.roi_glance`. Byte-stable: `python3 -m savehumanity.roi_glance --check` compares this page to a fresh render from the committed payloads._
