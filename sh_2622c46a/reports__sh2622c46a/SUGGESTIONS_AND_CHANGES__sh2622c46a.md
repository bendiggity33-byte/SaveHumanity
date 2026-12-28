# SUGGESTIONS & CHANGES — TESTED — sh2622c46a

- Session: `sh2622c46a` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): 2026-12-28T00:37:13.048220+00:00 | Today (user tz): 2026-12-28
- Source DB (read-only): `data/savehumanity.db` sha256 `58740ad5eca7995e8145797b…` | Ledger verify: `{'ok': True, 'entries': 647, 'first_bad_seq': None, 'reason': ''}`
- Kalshi: DEMO only. Live probe present: False (sandbox egress blocked; see Limitations)
- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot


Each suggestion was actually executed against the snapshot (or explicitly marked not executable here with the blocker). Low performers are removed/flagged; nothing is adopted on intuition.

## E1-phantom-move-filter
- Rule tested: Drop price_moves with from_price==0.0; re-derive >=$0.10 moves from quoted ticks only.
- Result: stored=4231 phantom_from_zero=3186 (75.3%); rederived_from_ticks=339
- Verdict: ADOPT as research filter: stored jump alerts are majority-placeholder artifacts. Do not attach news/trades to unfiltered alerts.

## E2-price-floor-and-gap-cap
- Rule tested: BET requires price>=$0.10 and model-market gap<=0.20 (canonical fix after trade #1).
- Result: of 12 stored BETs: below_floor=1 over_gap=1 blocked_signal_ids=[81]
- Verdict: KEEP (already canonical): prevents 2-cent lottery sizing; verify on every future BET.

## E3-resting-order-ttl
- Rule tested: Resting demo orders whose game date has passed must be status-synced or cancelled within 24h; never counted as open exposure.
- Result: resting=8 tickers=['KXNBAGAME-26DEC26PHXDAL-PHX', 'KXNBAGAME-26DEC26MEMLAC-LAC', 'KXNBAGAME-26DEC26CHAATL-CHA', 'KXNBAGAME-26DEC27PHILAC-LAC', 'KXNBAGAME-26DEC27CHAMIA-CHA', 'KXNBAGAME-26DEC27MILORL-MIL', 'KXNBAGAME-26DEC27OKCHOU-OKC', 'KXNBAGAME-26DEC28CLEBOS-CLE'] ages_days=[1.99, 1.99, 1.99, 1.99, 1.99, 1.99, 1.99, 1.99]
- Verdict: ADOPT operationally: needs authenticated demo order-status sync (Actions-only here). Until synced, report resting exposure separately from filled exposure.

## E4-gate-threshold-ablation
- Rule tested: Compare BET-eligible counts at 75/80/90/100% (hard gates always on).
- Result: {0.75: 12, 0.8: 12, 0.9: 8, 1.0: 1}
- Verdict: 75% (8/10) retained per spec; stricter thresholds mainly remove Low-tier signals. Revisit only with verified OOS outcomes.

## E5-zero-quote-exclusion
- Rule tested: Exclude bid=ask=last=0 markets/ticks from price statistics.
- Result: placeholder_ticks=20702/35217 (58.8%)
- Verdict: ADOPT in all time-price stats (done in this pack). Canonical move detector fix flagged for integration.

## Not executable in this sandbox (blocker + exact next step)
- Authenticated demo order-status sync for resting trades → needs KALSHI_* secrets; step exists in GitHub Actions (auth-check workflow dispatched from this branch after push; results in probe/auth JSON).
- Live ESPN/NWS/Kalshi fetches from sandbox → egress allowlist (TLS reset verified 2026-12-28T00:34Z); Actions probe workflow in this pack fetches and commits JSON.
- Removing/altering canonical gates → integration-agent decision with OOS outcomes; this pack supplies ablation counts only.
