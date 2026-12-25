# Strategy pre-registrations (frozen before first bet)

Frozen in the tamper-evident ledger (`state/hash-ledger__sh-09207668e4014150.jsonl`, kind=`PREREGISTRATION`) — this document mirrors them for humans. Editing thresholds requires a NEW strategy_id.

## SH-SIM-GATE-v1 (active)
- **Signal:** market-anchored prior (two-estimator blend + closing-line anchor weighted by measured OOS log-loss) minus backed-side price ≥ 0.05, with ≥75% of 10 validation gates passed and no hard blocker (duplicate, negative EV, non-official provenance for live orders).
- **Thresholds:** `config.GateConfig` defaults at freeze (freshness ≤30h; disagreement ≤0.12; luck |z|≤1.5; spread ≤6¢; price ∈ [0.05,0.95]; injury minutes-impact ≤0.25; travel ≤2,500 km; no 3-in-4). `required_fraction` ∈ [0.70, 0.75] enforced by validation.
- **Universe:** NBA, NFL, NCAA football, NCAA men's basketball, NCAA women's basketball (full-game + player props); Kalshi demo categories: weather, culture, crypto, elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, invest.
- **Staking:** 1-unit confidence system, 0.5–2.0 units (demo $10/unit), Kelly reported only.
- **Settlement:** official final score / Kalshi demo resolution; settle only after verified finals; ties never settle; stake returned per outcome on the backed side.
- **Parlay rule:** 9-of-last-10-clearing players form candidates; price = Gaussian-copula at measured ρ, naive product printed alongside.

## SH-EXIT-v1 (frozen; paper-evaluation only)
- **Signal:** tracked backed-side price move ≥15¢ from entry (exit-review flag).
- **Rule:** v1 entries still hold to settlement; exits are paper-evaluated against the hold counterfactual until ≥30 settled paper exits exist, then a reviewed v2 may go live under its own pre-registration.
- **Settlement:** paper exit at flagged price; official-final settlement unchanged for counterfactual.

## Future (require new pre-registrations before any bet)
- SH-SIM-GATE-v2: gate ablation outcome (Suggestions #1) — thresholds set only from ≥100 settled picks.
- SH-WX-REV-v1: weather forecast-revision trading rule (Suggestions #5) — needs live NWS+Kalshi lag measurement first.
