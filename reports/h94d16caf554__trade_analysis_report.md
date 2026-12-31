# TRADE ANALYSIS & STRATEGY RESEARCH

Every trade with reasoning, verified demo trades, validation gates passed.
Demo account only. No real-money trades.

## Summary

- Trades recorded: 34 (live demo: 22, replay: 12)
- Settled trades: 32
- Total PnL (demo): $26.11
- ROI (demo): 22.30%
- Gate evaluations logged: 32
- Sharp jumps (>= $0.10) detected: 468

## Best performing trades (ranked)

| # | Event | Side | Price | Stake | PnL | ROI |
|---|-------|------|-------|-------|-----|-----|
| 1 | ESPN-401910195 | yes | $0.10 | $1.80 | $17.20 | 955.6% |
| 2 | BT-NFL-2002 (replay) | yes | $0.45 | $9.90 | $12.10 | 122.2% |
| 3 | BT-NBA-1004 (replay) | yes | $0.56 | $9.52 | $7.48 | 78.6% |
| 4 | BT-NBA-1011 (replay) | yes | $0.56 | $9.52 | $7.48 | 78.6% |
| 5 | BT-NBA-1018 (replay) | yes | $0.46 | $4.60 | $5.40 | 117.4% |
| 6 | BT-NBA-1009 (replay) | yes | $0.49 | $4.90 | $5.10 | 104.1% |
| 7 | ESPN-401910188 | yes | $0.34 | $2.01 | $3.99 | 198.5% |
| 8 | BT-NBA-1015 (replay) | yes | $0.39 | $2.34 | $3.66 | 156.4% |
| 9 | ESPN-401874429 | yes | $0.42 | $2.10 | $2.90 | 138.1% |
| 10 | BT-NBA-1002 (replay) | yes | $0.47 | $2.35 | $2.65 | 112.8% |

## Best performing event types (ranked)

| Event type | Trades | PnL | ROI |
|------------|--------|-----|-----|
| sports_full_game_backtest | 12 | $38.25 | 67.4% |
| sports_full_game | 22 | $-12.14 | -20.1% |

## Every trade: reasoning

### SEED-NFL-1001 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27SFSFEA-SF` — yes
- **Entry reasoning:** Model blend 0.649 vs market 0.55 (EV +0.089); estimators A=0.646 B=0.652, disagreement 0.007; 1.0 unit (High confidence); pick hash 92c91004e9426ad3 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.007, EV=+0.089, luck_z=+1.76
- **Price / time:** $0.55 at 2026-12-25T21:09:04Z
- **Outcome:** open | PnL: $0.00

### ESPN-401873145 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC26CININD-IND` — yes
- **Entry reasoning:** Buy YES on IND at $0.21: model 0.293 (home 0.293) vs market 0.227 after fees (EV +0.066); estimators A=0.466 B=0.120, disagreement 0.346; luck_z -0.56; 0.25 unit (Low confidence); pick hash 5d4ca41160facc5f published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.346, EV=+0.066, luck_z=-0.56
- **Price / time:** $0.21 at 2026-12-25T23:14:17Z
- **Outcome:** no | PnL: $-2.36 | final 23-41

### ESPN-401873144 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27CARPIT-PIT` — yes
- **Entry reasoning:** Buy YES on PIT at $0.41: model 0.557 (home 0.557) vs market 0.422 after fees (EV +0.135); estimators A=0.607 B=0.508, disagreement 0.099; luck_z +0.51; 0.25 unit (Low confidence); pick hash a5d997a7d398ddda published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.099, EV=+0.135, luck_z=+0.51
- **Price / time:** $0.41 at 2026-12-25T23:14:17Z
- **Outcome:** no | PnL: $-2.43 | final 6-16

### ESPN-401873142 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC25BUFDEN-DEN` — yes
- **Entry reasoning:** Buy YES on DEN at $0.27: model 0.391 (home 0.391) vs market 0.279 after fees (EV +0.112); estimators A=0.529 B=0.252, disagreement 0.277; luck_z +1.56; 0.25 unit (Low confidence); pick hash bd4a3bca6578825b published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.277, EV=+0.112, luck_z=+1.56
- **Price / time:** $0.27 at 2026-12-25T23:14:17Z
- **Outcome:** no | PnL: $-2.39 | final 20-24

### ESPN-401873149 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27CLEBAL-CLE` — yes
- **Entry reasoning:** Buy YES on CLE at $0.40: model 0.549 (home 0.451) vs market 0.412 after fees (EV +0.137); estimators A=0.563 B=0.339, disagreement 0.224; luck_z +0.73; 0.25 unit (Low confidence); pick hash 1aca5dafbbe89894 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.224, EV=+0.137, luck_z=+0.73
- **Price / time:** $0.40 at 2026-12-25T23:14:17Z
- **Outcome:** no | PnL: $-2.37 | final 23-20

### ESPN-401873150 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27LACMIA-MIA` — yes
- **Entry reasoning:** Buy YES on MIA at $0.33: model 0.489 (home 0.489) vs market 0.340 after fees (EV +0.148); estimators A=0.568 B=0.409, disagreement 0.159; luck_z -1.17; 0.25 unit (Low confidence); pick hash 50647086bcb72cc1 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.159, EV=+0.148, luck_z=-1.17
- **Price / time:** $0.33 at 2026-12-25T23:14:18Z
- **Outcome:** no | PnL: $-2.27 | final 20-22

### ESPN-401873152 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27TENLV-TEN` — yes
- **Entry reasoning:** Buy YES on TEN at $0.42: model 0.315 (home 0.685) vs market 0.442 after fees (EV -0.127); estimators A=0.653 B=0.716, disagreement 0.063; luck_z -0.63; 0.25 unit (Low confidence); pick hash 98803e6ca423605e published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.063, EV=-0.127, luck_z=-0.63
- **Price / time:** $0.42 at 2026-12-25T23:14:18Z
- **Outcome:** no | PnL: $-2.12 | final 16-10

### ESPN-401915453 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-26DEC28DUKEARIZ-DUKE` — yes
- **Entry reasoning:** Buy YES on DUKE at $0.33: model 0.412 (home 0.588) vs market 0.345 after fees (EV +0.067); estimators A=0.587 B=0.588, disagreement 0.001; luck_z +1.13; 1.0 unit (High confidence); pick hash 0fcc2ce9fba500d1 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 10 passed — 10/10 gates passed (100% vs required 75%); disagreement=0.001, EV=+0.067, luck_z=+1.13
- **Price / time:** $0.33 at 2026-12-25T23:14:18Z
- **Outcome:** no | PnL: $-9.57 | final 24-14

### ESPN-401874423 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-26DEC28ARMYVT-VT` — yes
- **Entry reasoning:** Buy YES on VT at $0.58: model 0.547 (home 0.547) vs market 0.597 after fees (EV -0.050); estimators A=0.552 B=0.542, disagreement 0.011; luck_z +1.67; 0.25 unit (Low confidence); pick hash f924fa62b48375a9 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.011, EV=-0.050, luck_z=+1.67
- **Price / time:** $0.58 at 2026-12-25T23:14:18Z
- **Outcome:** no | PnL: $-2.32 | final 18-34

### ESPN-401874427 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-26DEC30LOUAUB-LOU` — yes
- **Entry reasoning:** Buy YES on LOU at $0.31: model 0.496 (home 0.504) vs market 0.325 after fees (EV +0.171); estimators A=0.409 B=0.599, disagreement 0.190; luck_z +1.85; 0.25 unit (Low confidence); pick hash 722922f3285c290b published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.190, EV=+0.171, luck_z=+1.85
- **Price / time:** $0.31 at 2026-12-25T23:14:19Z
- **Outcome:** no | PnL: $-2.17 | final 61-17

### ESPN-401874429 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-26DEC31FLANEB-NEB` — yes
- **Entry reasoning:** Buy YES on NEB at $0.42: model 0.610 (home 0.610) vs market 0.437 after fees (EV +0.173); estimators A=0.761 B=0.458, disagreement 0.302; luck_z +1.72; 0.25 unit (Low confidence); pick hash e389c83b2143e6c8 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.302, EV=+0.173, luck_z=+1.72
- **Price / time:** $0.42 at 2026-12-25T23:14:19Z
- **Outcome:** yes | PnL: $2.90 | final 22-18

### ESPN-401923399 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-27JAN02OHIONDSU-OHIO` — yes
- **Entry reasoning:** Buy YES on OHIO at $0.21: model 0.297 (home 0.703) vs market 0.222 after fees (EV +0.076); estimators A=0.755 B=0.651, disagreement 0.104; luck_z +1.93; 0.25 unit (Low confidence); pick hash be9ab041859a607c published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.104, EV=+0.076, luck_z=+1.93
- **Price / time:** $0.21 at 2026-12-25T23:14:19Z
- **Outcome:** open | PnL: $0.00

### ESPN-401874418 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-26DEC26JMUPITT-PITT` — yes
- **Entry reasoning:** Buy YES on PITT at $0.28: model 0.347 (home 0.347) vs market 0.299 after fees (EV +0.048); estimators A=0.307 B=0.388, disagreement 0.082; luck_z +1.61; 0.25 unit (Low confidence); pick hash f6824c58ea641e6f published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.082, EV=+0.048, luck_z=+1.61
- **Price / time:** $0.28 at 2026-12-26T06:13:16Z
- **Outcome:** no | PnL: $-2.28 | final 17-31

### ESPN-401910189 — TRADE [LIVE DEMO]

- **Market / side:** `KXNBAGAME-26DEC26INDUTA-UTA` — yes
- **Entry reasoning:** Buy YES on UTAH at $0.43: model 0.391 (home 0.391) vs market 0.452 after fees (EV -0.061); estimators A=0.504 B=0.279, disagreement 0.225; luck_z -1.12; 0.25 unit (Low confidence); pick hash c1c9669fe60a062e published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.225, EV=-0.061, luck_z=-1.12
- **Price / time:** $0.43 at 2026-12-26T16:31:34Z
- **Outcome:** no | PnL: $-2.17 | final 114-118

### ESPN-401910188 — TRADE [LIVE DEMO]

- **Market / side:** `KXNBAGAME-26DEC26CHAATL-CHA` — yes
- **Entry reasoning:** Buy YES on CHA at $0.34: model 0.244 (home 0.756) vs market 0.351 after fees (EV -0.107); estimators A=0.719 B=0.793, disagreement 0.074; luck_z +0.32; 0.25 unit (Low confidence); pick hash 108d11f7d47fd3d0 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.074, EV=-0.107, luck_z=+0.32
- **Price / time:** $0.34 at 2026-12-26T16:31:34Z
- **Outcome:** yes | PnL: $3.99 | final 107-111

### ESPN-401874419 — TRADE [LIVE DEMO]

- **Market / side:** `KXNCAAFGAME-26DEC26ILLUNC-UNC` — yes
- **Entry reasoning:** Buy YES on UNC at $0.43: model 0.591 (home 0.591) vs market 0.452 after fees (EV +0.139); estimators A=0.717 B=0.466, disagreement 0.250; luck_z +2.24; 0.25 unit (Low confidence); pick hash 6a54e5d9ac8d22fb published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.250, EV=+0.139, luck_z=+2.24
- **Price / time:** $0.43 at 2026-12-26T21:31:22Z
- **Outcome:** no | PnL: $-2.17 | final 14-35

### ESPN-401910199 — TRADE [LIVE DEMO]

- **Market / side:** `KXNBAGAME-26DEC27MILORL-ORL` — yes
- **Entry reasoning:** Buy YES on ORL at $0.76: model 0.825 (home 0.825) vs market 0.768 after fees (EV +0.057); estimators A=0.781 B=0.869, disagreement 0.088; luck_z -0.44; 0.25 unit (Low confidence); pick hash 0b0b475c8cca06ff published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.088, EV=+0.057, luck_z=-0.44
- **Price / time:** $0.76 at 2026-12-27T16:33:39Z
- **Outcome:** yes | PnL: $0.49 | final 113-92

### ESPN-401910195 — TRADE [LIVE DEMO]

- **Market / side:** `KXNBAGAME-26DEC27OKCHOU-OKC` — yes
- **Entry reasoning:** Buy YES on OKC at $0.10: model 0.190 (home 0.810) vs market 0.101 after fees (EV +0.089); estimators A=0.719 B=0.902, disagreement 0.183; luck_z -0.59; 0.25 unit (Low confidence); pick hash 39dc1539e1bd4e6c published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 9 passed — 9/10 gates passed (90% vs required 75%); disagreement=0.183, EV=+0.089, luck_z=-0.59
- **Price / time:** $0.10 at 2026-12-27T16:33:39Z
- **Outcome:** yes | PnL: $17.20 | final 102-119

### ESPN-401873148 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27ARINO-NO` — yes
- **Entry reasoning:** Buy YES on NO at $0.77: model 0.678 (home 0.678) vs market 0.778 after fees (EV -0.100); estimators A=0.718 B=0.638, disagreement 0.080; luck_z +0.85; 0.25 unit (Low confidence); pick hash fccfa306ae4c176f published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.080, EV=-0.100, luck_z=+0.85
- **Price / time:** $0.77 at 2026-12-27T17:59:05Z
- **Outcome:** yes | PnL: $0.47 | final 41-16

### ESPN-401873151 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27NENYJ-NYJ` — yes
- **Entry reasoning:** Buy YES on NYJ at $0.88: model 0.539 (home 0.539) vs market 0.887 after fees (EV -0.348); estimators A=0.579 B=0.500, disagreement 0.079; luck_z -0.65; 0.25 unit (Low confidence); pick hash d27a5199e279a9a5 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.079, EV=-0.348, luck_z=-0.65
- **Price / time:** $0.88 at 2026-12-27T19:16:45Z
- **Outcome:** yes | PnL: $0.24 | final 34-0

### ESPN-401873153 — TRADE [LIVE DEMO]

- **Market / side:** `KXNFLGAME-26DEC27SFKC-SF` — yes
- **Entry reasoning:** Buy YES on SF at $0.54: model 0.587 (home 0.413) vs market 0.552 after fees (EV +0.035); estimators A=0.562 B=0.263, disagreement 0.299; luck_z +1.32; 0.25 unit (Low confidence); pick hash 8a1ad54aa64a87ce published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.299, EV=+0.035, luck_z=+1.32
- **Price / time:** $0.54 at 2026-12-27T21:02:29Z
- **Outcome:** no | PnL: $-1.60 | final 20-9

### ESPN-401910197 — TRADE [LIVE DEMO]

- **Market / side:** `KXNBAGAME-26DEC27CHAMIA-MIA` — yes
- **Entry reasoning:** Buy YES on MIA at $0.60: model 0.720 (home 0.720) vs market 0.622 after fees (EV +0.099); estimators A=0.677 B=0.764, disagreement 0.086; luck_z +1.55; 0.25 unit (Low confidence); pick hash 08993b7c93b19a20 published before tip.
- **Exit reasoning:** Hold to resolution; settle from official final score feed.
- **Gates:** 8 passed — 8/10 gates passed (80% vs required 75%); disagreement=0.086, EV=+0.099, luck_z=+1.55
- **Price / time:** $0.60 at 2026-12-28T00:41:21Z
- **Outcome:** no | PnL: $-1.21 | final 123-129

### BT-NBA-1000 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1000-MIA` — yes
- **Entry reasoning:** Replay: model 0.522 vs market 0.37 (EV +0.142); A=0.647 B=0.398, disagreement 0.249; 0.25u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.37 at 2026-12-25T21:09:47Z
- **Outcome:** no | PnL: $-2.22 | final 101-105

### BT-NBA-1002 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1002-LAL` — yes
- **Entry reasoning:** Replay: model 0.534 vs market 0.47 (EV +0.054); A=0.619 B=0.450, disagreement 0.169; 0.25u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.47 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $2.65 | final 124-102

### BT-NBA-1004 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1004-DEN` — yes
- **Entry reasoning:** Replay: model 0.734 vs market 0.56 (EV +0.164); A=0.739 B=0.730, disagreement 0.009; 1.0u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.56 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $7.48 | final 131-101

### BT-NBA-1009 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1009-MIL` — yes
- **Entry reasoning:** Replay: model 0.618 vs market 0.49 (EV +0.118); A=0.642 B=0.594, disagreement 0.048; 0.5u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 8 passed — 9/10 gates effective (90%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.49 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $5.10 | final 114-101

### BT-NBA-1011 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1011-MIL` — yes
- **Entry reasoning:** Replay: model 0.636 vs market 0.56 (EV +0.066); A=0.642 B=0.631, disagreement 0.011; 1.0u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.56 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $7.48 | final 116-102

### BT-NBA-1013 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1013-BOS` — yes
- **Entry reasoning:** Replay: model 0.711 vs market 0.48 (EV +0.221); A=0.749 B=0.673, disagreement 0.076; 0.5u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 8 passed — 9/10 gates effective (90%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.48 at 2026-12-25T21:09:47Z
- **Outcome:** no | PnL: $-4.80 | final 108-117

### BT-NBA-1015 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1015-GSW` — yes
- **Entry reasoning:** Replay: model 0.510 vs market 0.39 (EV +0.110); A=0.663 B=0.358, disagreement 0.305; 0.25u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.39 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $3.66 | final 117-104

### BT-NBA-1017 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1017-GSW` — yes
- **Entry reasoning:** Replay: model 0.670 vs market 0.70 (EV -0.040); A=0.685 B=0.655, disagreement 0.030; 0.25u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.70 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $0.90 | final 114-89

### BT-NBA-1018 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1018-DEN` — yes
- **Entry reasoning:** Replay: model 0.714 vs market 0.46 (EV +0.244); A=0.741 B=0.687, disagreement 0.053; 0.5u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 8 passed — 9/10 gates effective (90%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.46 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $5.40 | final 108-104

### BT-NBA-1019 — TRADE [REPLAY]

- **Market / side:** `KXNBAGAME-NBA-1019-NYK` — yes
- **Entry reasoning:** Replay: model 0.641 vs market 0.42 (EV +0.211); A=0.722 B=0.560, disagreement 0.162; 0.25u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.42 at 2026-12-25T21:09:47Z
- **Outcome:** no | PnL: $-2.10 | final 113-117

### BT-NFL-2002 — TRADE [REPLAY]

- **Market / side:** `KXNFLGAME-NFL-2002-KC` — yes
- **Entry reasoning:** Replay: model 0.645 vs market 0.45 (EV +0.185); A=0.649 B=0.640, disagreement 0.009; 1.0u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 8 passed — 9/10 gates effective (90%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.45 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $12.10 | final 27-14

### BT-NFL-2005 — TRADE [REPLAY]

- **Market / side:** `KXNFLGAME-NFL-2005-SEA` — yes
- **Entry reasoning:** Replay: model 0.455 vs market 0.48 (EV -0.035); A=0.587 B=0.323, disagreement 0.264; 0.25u
- **Exit reasoning:** Settled from the recorded final score at replay end.
- **Gates:** 7 passed — 8/10 gates effective (80%) after 1 replay waiver(s); replay game, settlement known
- **Price / time:** $0.48 at 2026-12-25T21:09:47Z
- **Outcome:** yes | PnL: $2.60 | final 31-19

## Rejected opportunities (why we did not trade)

- SEED-NBA-0001: failed gates ['data_freshness_provenance', 'luck_band', 'injury_certainty', 'risk_reward'] — 6/10 gates passed (60% vs required 75%); disagreement=0.023, EV=+0.030, luck_z=+4.40
- SEED-NBA-0002: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'risk_reward'] — 6/10 gates passed (60% vs required 75%); disagreement=0.094, EV=-0.026, luck_z=+1.61
- SEED-NBA-0003: failed gates ['data_freshness_provenance', 'luck_band', 'injury_certainty', 'risk_reward'] — 6/10 gates passed (60% vs required 75%); disagreement=0.037, EV=+0.149, luck_z=+2.60
- SEED-NBA-0004: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'market_liquidity'] — 6/10 gates passed (60% vs required 75%); disagreement=0.210, EV=+0.003, luck_z=+1.09
- SEED-NFL-1002: failed gates ['data_freshness_provenance', 'estimator_agreement', 'luck_band'] — 7/10 gates passed (70% vs required 75%); disagreement=0.105, EV=+0.084, luck_z=+3.55
- BT-NBA-1000: failed gates ['data_freshness_provenance', 'estimator_agreement', 'injury_certainty', 'market_liquidity'] — 7/10 gates effective (70%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1001: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'luck_band', 'market_liquidity', 'risk_reward'] — 5/10 gates effective (50%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1002: failed gates ['data_freshness_provenance', 'estimator_agreement', 'luck_band', 'market_liquidity'] — 7/10 gates effective (70%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1003: failed gates ['data_freshness_provenance', 'expected_value_edge', 'luck_band', 'market_liquidity', 'risk_reward'] — 6/10 gates effective (60%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1004: failed gates ['data_freshness_provenance', 'luck_band', 'market_liquidity', 'risk_reward'] — 7/10 gates effective (70%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1005: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'luck_band', 'injury_certainty', 'market_liquidity'] — 5/10 gates effective (50%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1006: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'luck_band', 'market_liquidity', 'risk_reward'] — 5/10 gates effective (50%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1007: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'luck_band', 'injury_certainty', 'market_liquidity'] — 5/10 gates effective (50%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1008: failed gates ['data_freshness_provenance', 'luck_band', 'injury_certainty', 'market_liquidity', 'risk_reward'] — 6/10 gates effective (60%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1010: failed gates ['data_freshness_provenance', 'expected_value_edge', 'luck_band', 'injury_certainty', 'market_liquidity', 'risk_reward'] — 5/10 gates effective (50%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1011: failed gates ['data_freshness_provenance', 'luck_band', 'market_liquidity', 'risk_reward'] — 7/10 gates effective (70%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1012: failed gates ['data_freshness_provenance', 'estimator_agreement', 'luck_band', 'injury_certainty', 'market_liquidity'] — 6/10 gates effective (60%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1014: failed gates ['data_freshness_provenance', 'estimator_agreement', 'expected_value_edge', 'injury_certainty', 'market_liquidity', 'risk_reward'] — 5/10 gates effective (50%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1015: failed gates ['data_freshness_provenance', 'estimator_agreement', 'luck_band', 'market_liquidity'] — 7/10 gates effective (70%) after 1 replay waiver(s); replay game, settlement known
- BT-NBA-1016: failed gates ['data_freshness_provenance', 'expected_value_edge', 'luck_band', 'market_liquidity', 'risk_reward'] — 6/10 gates effective (60%) after 1 replay waiver(s); replay game, settlement known

## Daily parlay — players clearing the line in 9 of their last 10

Qualifiers: 2 · legs priced using measured rho = 0.10

| Leg | Line | P(over) |
|-----|------|---------|
| J. Tatum | 26.5 | 0.536 |
| N. Jokic | 27.5 | 0.530 |

**Naive product (independence assumed): 0.2840** · **Rho-adjusted price: 0.2504**

Naive product assumes independence; rho-adjusted accounts for measured leg correlation.

The naive product overstates the joint probability whenever legs are positively correlated;
the rho-adjusted price is the one used for any gated parlay position.


## Sharp jumps (>= $0.10) with news links

- KXNBAGAME-26DEC25LALGSW-LAL: $0.41 -> $0.51 (+0.10) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXHIGHNY-26DEC25-T45: $0.45 -> $0.58 (+0.13) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXMVEONEMISS-S2026O25XO246Y73OHYLB-JFXZBOEZJ: $0.45 -> $0.01 (-0.44) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H03-UP: $0.57 -> $0.77 (+0.20) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H03-UP: $0.77 -> $0.58 (-0.18) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H03-UP: $0.63 -> $0.86 (+0.23) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H22-UP: $0.76 -> $0.30 (-0.46) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H22-UP: $0.30 -> $0.55 (+0.25) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H22-UP: $0.55 -> $0.30 (-0.25) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXDEMOFUTHOURLY-26DEC27H22-UP: $0.30 -> $0.56 (+0.27) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.05 -> $0.63 (+0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.65 -> $0.05 (-0.60) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.05 -> $0.65 (+0.60) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.63 -> $0.05 (-0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.05 -> $0.63 (+0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.63 -> $0.05 (-0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.05 -> $0.63 (+0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.64 -> $0.06 (-0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.06 -> $0.65 (+0.59) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXNFLTDPROT-26DEC27JACDAL-DALTGOODSON32-1: $0.65 -> $0.07 (-0.58) — sources: https://www.nba.com, https://www.nfl.com, https://www.espn.com

## Questions to significantly increase performance

1. Which gate fails most often, and does tightening it improve out-of-sample ROI?
2. Does estimator disagreement predict losses better than the blended probability?
3. What is the measured rho between parlay legs, and does rho-pricing beat naive pricing?
4. Do weather forecast revisions lead contract price moves, and by how many seconds?
5. Does the market-anchored prior improve log-loss out-of-sample vs the pure model?
6. Which event types have positive ROI after fees, and which should be removed from the universe?
7. Does injury news move prices before the official report timestamp?
8. What is the optimal unit fraction: does 1.0 unit beat 0.5 units on a risk-adjusted basis?
9. Do back-to-back / 3-in-4 teams underperform their simulated win probability?
10. How long does a >= $0.10 jump take to mean-revert, and can that be traded?
11. Does travel distance correlate with upset frequency after controlling for team strength?
12. Are player props with 9-of-10 form more profitable than full-game markets?

## Limitations

See the limitations & manual review report. Offline runs use labelled seed data;
live pulls happen in GitHub Actions with full internet access.


# HYPOTHESIS TEST — full-game simulation -> position hypothesis (replay sample)

**H1:** full-game simulation results provide a usable basis for entering a position in a sports market.

**Falsification criteria (pre-registered):** the strategy is rejected if, over a settled sample,
  (a) ROI after fees <= 0, or
  (b) the model Brier score is worse than the market's Brier score, or
  (c) realized win rate sits outside the calibration band (|realized - predicted| > 0.10 in any bucket).

## Sample

- Settled trades: 12
- Staked: $56.75 · PnL: $38.25 · ROI: 67.40%
- Win rate: 75.0%
- Model Brier: 0.2172 · Market Brier: 0.2332 (model better)

## Calibration

| Bucket | n | Predicted | Realized | Gap |
|--------|---|-----------|----------|-----|
| 0.4-0.6 | 4 | 0.506 | 0.750 | +0.244 |
| 0.6-0.8 | 8 | 0.671 | 0.750 | +0.079 |

## ROI by entry price

| Price band | n | Win rate | ROI |
|------------|---|----------|-----|
| $0.00-$0.40 | 2 | 50.0% | 31.58% |
| $0.40-$0.50 | 7 | 71.4% | 67.47% |
| $0.50-$0.60 | 2 | 100.0% | 78.57% |
| $0.60-$0.80 | 1 | 100.0% | 42.86% |

## Verdict

**insufficient sample — collect more settled games** (sample n=12)

Nothing here is claimed as verified performance: the offline rows are labelled replay/seed data.
