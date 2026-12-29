# Category 4.0 read-only provenance, settlement & paper leaderboard

> **Canonical cross-run summary:** see [ROI_LEADERBOARD.md](../../ROI_LEADERBOARD.md) for the reproducible development/holdout, matched-event, risk, and entry/exit tables. This report remains the Category 4 collection and replay audit record.

- Generated: `2026-12-29T02:59:31.961810Z`
- Run: `ec038bc622af0c43` · schema `2.1`
- Execution: **PAPER_RESEARCH_ONLY_NO_ORDERS**
- Inputs: archive `7e86b98498dae546`; resolutions `089c355973921cc1`
- No orders, live execution, or real-money trades were performed.

> **FLAGGED FOR REVIEW:** finalized DEMO exchange settlements are verified as exchange outcomes, not independently cross-checked physical/index measurements. NO-side entries use the explicitly labelled implied-NO complement assumption; this replay contains **814** such paper positions. Rows overlap across scopes/models and must not be summed. Zero-entry categories have no measurable ROI.

## Collection and verification

- Archived rows inspected: **372**; unsigned DEMO market GETs: **314**; verified rows after collection: **372**
- Verification counts: `{"verified": 58, "verified_exchange": 314}`
- Verified categories: `{"Crypto": 218, "NBA": 34, "NFL": 24, "Weather": 96}`
- Unverified reasons preserved: `{}`
- Replay split: development **260**, chronological holdout **112**.
- Audit rows retained (including failures): **372**.

## Holdout leaderboard (category rows; ALL is the overlapping total)

| Strategy | Model | Gates | Category | Settled | P&L $ | ROI | Win rate | Mean EV/contract | Max DD $ | Risk/reward |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| SL2-REVERSION_SHORT-G4-T75-V1 | reversion_short | 4 | ALL | 15 | 12.0811 | 0.3176 | 0.1333 | 0.00803 | 25.7278 | 1.6057 |
| SL2-REVERSION_SHORT-G5-T75-V1 | reversion_short | 5 | ALL | 15 | 12.0811 | 0.3176 | 0.1333 | 0.00803 | 25.7278 | 1.6057 |
| SL2-REVERSION_BLEND-G4-T75-V1 | reversion_blend | 4 | ALL | 14 | 9.2144 | 0.2377 | 0.0714 | 0.01084 | 28.4259 | 2.9348 |
| SL2-REVERSION_BLEND-G5-T75-V1 | reversion_blend | 5 | ALL | 14 | 9.2144 | 0.2377 | 0.0714 | 0.01084 | 28.4259 | 2.9348 |
| SL2-REVERSION_SHORT-G10-T75-V1 | reversion_short | 10 | ALL | 15 | 9.0766 | 0.2219 | 0.1333 | 0.01043 | 25.7278 | 1.6650 |
| SL2-REVERSION_SHORT-G6-T75-V1 | reversion_short | 6 | ALL | 15 | 9.0766 | 0.2219 | 0.1333 | 0.01043 | 25.7278 | 1.6650 |
| SL2-REVERSION_SHORT-G7-T75-V1 | reversion_short | 7 | ALL | 15 | 9.0766 | 0.2219 | 0.1333 | 0.01043 | 25.7278 | 1.6650 |
| SL2-REVERSION_SHORT-G8-T75-V1 | reversion_short | 8 | ALL | 15 | 9.0766 | 0.2219 | 0.1333 | 0.01043 | 25.7278 | 1.6650 |
| SL2-REVERSION_SHORT-G9-T75-V1 | reversion_short | 9 | ALL | 15 | 9.0766 | 0.2219 | 0.1333 | 0.01043 | 25.7278 | 1.6650 |
| SL2-REVERSION_BLEND-G10-T75-V1 | reversion_blend | 10 | ALL | 14 | 6.2099 | 0.1492 | 0.0714 | 0.01310 | 28.4259 | 3.0431 |
| SL2-REVERSION_BLEND-G6-T75-V1 | reversion_blend | 6 | ALL | 14 | 6.2099 | 0.1492 | 0.0714 | 0.01310 | 28.4259 | 3.0431 |
| SL2-REVERSION_BLEND-G7-T75-V1 | reversion_blend | 7 | ALL | 14 | 6.2099 | 0.1492 | 0.0714 | 0.01310 | 28.4259 | 3.0431 |
| SL2-REVERSION_BLEND-G8-T75-V1 | reversion_blend | 8 | ALL | 14 | 6.2099 | 0.1492 | 0.0714 | 0.01310 | 28.4259 | 3.0431 |
| SL2-REVERSION_BLEND-G9-T75-V1 | reversion_blend | 9 | ALL | 14 | 6.2099 | 0.1492 | 0.0714 | 0.01310 | 28.4259 | 3.0431 |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | momentum_blend | 10 | ALL | 15 | 0.1631 | 0.0039 | 0.8667 | 0.01503 | 9.2044 | 0.2226 |
| SL2-MOMENTUM_BLEND-G6-T75-V1 | momentum_blend | 6 | ALL | 15 | 0.1631 | 0.0039 | 0.8667 | 0.01503 | 9.2044 | 0.2226 |
| SL2-MOMENTUM_BLEND-G7-T75-V1 | momentum_blend | 7 | ALL | 15 | 0.1631 | 0.0039 | 0.8667 | 0.01503 | 9.2044 | 0.2226 |
| SL2-MOMENTUM_BLEND-G8-T75-V1 | momentum_blend | 8 | ALL | 15 | 0.1631 | 0.0039 | 0.8667 | 0.01503 | 9.2044 | 0.2226 |
| SL2-MOMENTUM_BLEND-G9-T75-V1 | momentum_blend | 9 | ALL | 15 | 0.1631 | 0.0039 | 0.8667 | 0.01503 | 9.2044 | 0.2226 |
| SL2-MOMENTUM_BLEND-G4-T75-V1 | momentum_blend | 4 | ALL | 15 | -0.5820 | -0.0149 | 0.8667 | 0.01292 | 9.2044 | 0.2292 |
| SL2-MOMENTUM_BLEND-G5-T75-V1 | momentum_blend | 5 | ALL | 15 | -0.5820 | -0.0149 | 0.8667 | 0.01292 | 9.2044 | 0.2292 |
| SL2-MOMENTUM_SHORT-G10-T75-V1 | momentum_short | 10 | ALL | 15 | -3.0674 | -0.0779 | 0.8000 | 0.01299 | 11.8619 | 0.3323 |
| SL2-MOMENTUM_SHORT-G6-T75-V1 | momentum_short | 6 | ALL | 15 | -3.0674 | -0.0779 | 0.8000 | 0.01299 | 11.8619 | 0.3323 |
| SL2-MOMENTUM_SHORT-G7-T75-V1 | momentum_short | 7 | ALL | 15 | -3.0674 | -0.0779 | 0.8000 | 0.01299 | 11.8619 | 0.3323 |
| SL2-MOMENTUM_SHORT-G8-T75-V1 | momentum_short | 8 | ALL | 15 | -3.0674 | -0.0779 | 0.8000 | 0.01299 | 11.8619 | 0.3323 |
| SL2-MOMENTUM_SHORT-G9-T75-V1 | momentum_short | 9 | ALL | 15 | -3.0674 | -0.0779 | 0.8000 | 0.01299 | 11.8619 | 0.3323 |
| SL2-MOMENTUM_SHORT-G4-T75-V1 | momentum_short | 4 | ALL | 15 | -3.8125 | -0.1025 | 0.8000 | 0.01059 | 11.8619 | 0.3425 |
| SL2-MOMENTUM_SHORT-G5-T75-V1 | momentum_short | 5 | ALL | 15 | -3.8125 | -0.1025 | 0.8000 | 0.01059 | 11.8619 | 0.3425 |
| SL2-MARKET-G10-T75-V1 | market | 10 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-MARKET-G4-T75-V1 | market | 4 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-MARKET-G5-T75-V1 | market | 5 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-MARKET-G6-T75-V1 | market | 6 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-MARKET-G7-T75-V1 | market | 7 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-MARKET-G8-T75-V1 | market | 8 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-MARKET-G9-T75-V1 | market | 9 | ALL | 0 | 0 | n/a | n/a | n/a | 0.0000 | n/a |
| SL2-REVERSION_BLEND-G10-T75-V1 | reversion_blend | 10 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_BLEND-G4-T75-V1 | reversion_blend | 4 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_BLEND-G5-T75-V1 | reversion_blend | 5 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_BLEND-G6-T75-V1 | reversion_blend | 6 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_BLEND-G7-T75-V1 | reversion_blend | 7 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_BLEND-G8-T75-V1 | reversion_blend | 8 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_BLEND-G9-T75-V1 | reversion_blend | 9 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00844 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G10-T75-V1 | reversion_short | 10 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G4-T75-V1 | reversion_short | 4 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G5-T75-V1 | reversion_short | 5 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G6-T75-V1 | reversion_short | 6 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G7-T75-V1 | reversion_short | 7 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G8-T75-V1 | reversion_short | 8 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-REVERSION_SHORT-G9-T75-V1 | reversion_short | 9 | NBA | 8 | 26.7647 | 1.2144 | 0.1250 | 0.00813 | 15.4867 | 3.2734 |
| SL2-MOMENTUM_BLEND-G4-T75-V1 | momentum_blend | 4 | Weather | 3 | 2.5910 | 0.4119 | 1.0000 | 0.00730 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G5-T75-V1 | momentum_blend | 5 | Weather | 3 | 2.5910 | 0.4119 | 1.0000 | 0.00730 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G10-T75-V1 | momentum_short | 10 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G4-T75-V1 | momentum_short | 4 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G5-T75-V1 | momentum_short | 5 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G6-T75-V1 | momentum_short | 6 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G7-T75-V1 | momentum_short | 7 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G8-T75-V1 | momentum_short | 8 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G9-T75-V1 | momentum_short | 9 | NFL | 4 | 3.0838 | 0.3974 | 1.0000 | 0.01093 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | momentum_blend | 10 | Weather | 3 | 3.3361 | 0.3925 | 1.0000 | 0.01784 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G6-T75-V1 | momentum_blend | 6 | Weather | 3 | 3.3361 | 0.3925 | 1.0000 | 0.01784 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G7-T75-V1 | momentum_blend | 7 | Weather | 3 | 3.3361 | 0.3925 | 1.0000 | 0.01784 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G8-T75-V1 | momentum_blend | 8 | Weather | 3 | 3.3361 | 0.3925 | 1.0000 | 0.01784 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G9-T75-V1 | momentum_blend | 9 | Weather | 3 | 3.3361 | 0.3925 | 1.0000 | 0.01784 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | momentum_blend | 10 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G4-T75-V1 | momentum_blend | 4 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G5-T75-V1 | momentum_blend | 5 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G6-T75-V1 | momentum_blend | 6 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G7-T75-V1 | momentum_blend | 7 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G8-T75-V1 | momentum_blend | 8 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_BLEND-G9-T75-V1 | momentum_blend | 9 | NFL | 4 | 3.5070 | 0.3402 | 1.0000 | 0.01749 | 0.0000 | n/a |
| SL2-MOMENTUM_SHORT-G10-T75-V1 | momentum_short | 10 | Weather | 3 | 0.5289 | 0.0577 | 0.6667 | 0.01642 | 2.6575 | 2.7778 |
| SL2-MOMENTUM_SHORT-G6-T75-V1 | momentum_short | 6 | Weather | 3 | 0.5289 | 0.0577 | 0.6667 | 0.01642 | 2.6575 | 2.7778 |
| SL2-MOMENTUM_SHORT-G7-T75-V1 | momentum_short | 7 | Weather | 3 | 0.5289 | 0.0577 | 0.6667 | 0.01642 | 2.6575 | 2.7778 |
| SL2-MOMENTUM_SHORT-G8-T75-V1 | momentum_short | 8 | Weather | 3 | 0.5289 | 0.0577 | 0.6667 | 0.01642 | 2.6575 | 2.7778 |
| SL2-MOMENTUM_SHORT-G9-T75-V1 | momentum_short | 9 | Weather | 3 | 0.5289 | 0.0577 | 0.6667 | 0.01642 | 2.6575 | 2.7778 |
| SL2-MOMENTUM_SHORT-G4-T75-V1 | momentum_short | 4 | Weather | 3 | -0.2162 | -0.0311 | 0.6667 | 0.00442 | 2.6575 | 3.1493 |
| SL2-MOMENTUM_SHORT-G5-T75-V1 | momentum_short | 5 | Weather | 3 | -0.2162 | -0.0311 | 0.6667 | 0.00442 | 2.6575 | 3.1493 |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | momentum_blend | 10 | NBA | 8 | -6.6801 | -0.2973 | 0.7500 | 0.01274 | 9.2044 | 0.1671 |
| SL2-MOMENTUM_BLEND-G4-T75-V1 | momentum_blend | 4 | NBA | 8 | -6.6801 | -0.2973 | 0.7500 | 0.01274 | 9.2044 | 0.1671 |
| SL2-MOMENTUM_BLEND-G5-T75-V1 | momentum_blend | 5 | NBA | 8 | -6.6801 | -0.2973 | 0.7500 | 0.01274 | 9.2044 | 0.1671 |

## Entry/exit and ≥$0.10 movement audit

- Paper positions exported: **1552** (open and settled rows are labelled).
- Per-contract settlement payout moves ≥$0.10: **1438**; these are paper payout moves, not claimed news events or total P&L.

| Strategy | Category | Ticker | Side | Entry UTC | Entry price | Exit/settlement UTC | Payout | Gross move $/contract | P&L $ | Gates |
|---|---|---|---|---|---:|---|---:|---:|---:|---:|
| SL2-REVERSION_SHORT-G6-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 6/6 |
| SL2-REVERSION_SHORT-G7-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/7 |
| SL2-REVERSION_SHORT-G8-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/8 |
| SL2-REVERSION_SHORT-G9-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/9 |
| SL2-REVERSION_SHORT-G10-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/10 |
| SL2-REVERSION_BLEND-G4-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 4/4 |
| SL2-REVERSION_BLEND-G5-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 5/5 |
| SL2-REVERSION_BLEND-G6-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 6/6 |
| SL2-REVERSION_BLEND-G7-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/7 |
| SL2-REVERSION_BLEND-G8-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/8 |
| SL2-REVERSION_BLEND-G9-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/9 |
| SL2-REVERSION_BLEND-G10-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/10 |
| SL2-MOMENTUM_SHORT-G4-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 4/4 |
| SL2-MOMENTUM_SHORT-G5-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 5/5 |
| SL2-MOMENTUM_SHORT-G6-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 6/6 |
| SL2-MOMENTUM_SHORT-G7-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 7/7 |
| SL2-MOMENTUM_SHORT-G8-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 7/8 |
| SL2-MOMENTUM_SHORT-G9-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 8/9 |
| SL2-MOMENTUM_SHORT-G10-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 8/10 |
| SL2-MOMENTUM_BLEND-G4-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 4/4 |
| SL2-MOMENTUM_BLEND-G5-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 5/5 |
| SL2-MOMENTUM_BLEND-G6-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 6/6 |
| SL2-MOMENTUM_BLEND-G7-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 7/7 |
| SL2-MOMENTUM_BLEND-G8-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 7/8 |
| SL2-MOMENTUM_BLEND-G9-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 8/9 |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | no | 2026-12-27T23:19:01Z | 0.6600 | 2026-12-28T01:44:25.268901Z | 1.00 | 0.3400 | 0.9729 | 8/10 |
| SL2-REVERSION_SHORT-G4-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 4/4 |
| SL2-REVERSION_SHORT-G5-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 5/5 |
| SL2-REVERSION_SHORT-G6-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 6/6 |
| SL2-REVERSION_SHORT-G7-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/7 |
| SL2-REVERSION_SHORT-G8-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/8 |
| SL2-REVERSION_SHORT-G9-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/9 |
| SL2-REVERSION_SHORT-G10-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/10 |
| SL2-REVERSION_BLEND-G4-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 4/4 |
| SL2-REVERSION_BLEND-G5-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 5/5 |
| SL2-REVERSION_BLEND-G6-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 6/6 |
| SL2-REVERSION_BLEND-G7-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/7 |
| SL2-REVERSION_BLEND-G8-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 7/8 |
| SL2-REVERSION_BLEND-G9-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/9 |
| SL2-REVERSION_BLEND-G10-T75-V1 | NFL | KXNFLGAME-26DEC27SFKC-SF | yes | 2026-12-27T23:19:01Z | 0.3500 | 2026-12-28T01:44:25.268901Z | 0.00 | -0.3500 | -2.5615 | 8/10 |

## Review limitations

- This is an archived, point-in-time paper replay. It does not establish live-demo fill quality or future ROI.
- Categories without verified settlements or valid two-sided historical quotes remain at zero/n/a rather than receiving invented results.
- The archived price archive may contain listing/warm-up artifacts; the separate move audit uses only established two-sided quotes and labels news as not collected.
- Full specifications, collection failures, position evidence, near-miss counts/digests, and reproduction hashes are retained in companion artifacts; the full near-miss ledger is opt-in because it can be large.
- `settled_time_utc` is the replay's conservative resolution-observation cutoff, not a claim that the exchange settlement occurred at that instant; exchange settlement timestamps remain in the verified resolution evidence.
