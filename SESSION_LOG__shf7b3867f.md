# Session arena/f7b3867f-savehumanity (2026-12-28) — gate-config sweep & settlement audit

Branch: `arena/f7b3867f-savehumanity` (from `ad88931`). DEMO-only research; no
orders placed, no credentials used, committed DB never written (md5
`3fde28c031972fa3ed4b65ee64d15d8a` before and after).

## Baseline audit (verified, not assumed)
- Full test suite at session start: exit 0 (1354 tests collected at session end).
- DB: 193 signals / 1,930 gate rows (two 10-gate rosters), 63 deduped
  latest-per-key signals (47 market_slate + 16 sports), 33,472 markets,
  36,181 price_ticks, 10 trades (2 closed exits booked −$1.25/+$0.66,
  8 resting), **0 settlements**, 704 ledger entries.
- Live egress probes: Kalshi demo / ESPN / stats.nba.com / NWS all TLS-fail
  (curl 35) from this sandbox; no KALSHI_* env vars. Live verification below
  therefore uses committed in-repo artifacts only (flagged F1).

## Implemented
1. **Frozen sweep spec first**: `strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json`
   + `.sha256` sidecar (`e192f232…`), written and hashed BEFORE any sweep run.
   Promotion rule: no config promoted without ≥30 OOS settled under a new prereg.
2. **`savehumanity/gate_sweep__shf7b3867f.py`** (read-only, `mode=ro`):
   threshold sweep 5–10 × 5 hard sets (30 configs), EV floors, leave-one-gate-out
   (12 configs), bootstrap CIs (seed 20261228), outcome layer vs Kalshi demo poll
   resolutions, ESPN cross-check, two-book trade audit, DB + WS time×price studies.
3. **Report**: `reports/GATE_SWEEP_AND_SETTLEMENT_AUDIT__shf7b3867f.md` +
   payload `data/gate_sweep__shf7b3867f.json`.
4. **`tests/test_gate_sweep__shf7b3867f.py`**: 15 tests (synthetic selection
   logic, dedupe, PnL arithmetic, init-tick exclusion, WS identical-price
   exclusion, prereg hash, real-DB read-only hash invariance).
5. Registry: surgical `file_registry.json` update (indent=1 round-trip verified;
   full `write_registry` regen churns ~29k lines of volatile bot entries and
   rewrites formatting indent=2 vs committed indent=1 — flagged implicitly by
   using the surgical path; integration owner may canonicalize).

## Key results
- **Funnel**: ≥8/10 = 16 deduped signals; PROVENANCE pass 47; RISK_LIMITS pass 7;
  both hard = 4. Thresholds 5–8 select identically — hard gates bind, not the
  fraction (latest-per-key RISK_LIMITS carries dup/used_today cycle state).
- Frozen 8/10 selects 4/63, mean EV $0.1164/ctr (95% CI [0.055, 0.199]) — but one
  selected row is the $0.02 LAL penny entry (stored gates predate the $0.10 floor).
- Outcome layer (19 resolved deduped signals): model Brier 0.2293 vs market
  0.2601; model won 9/19. Small-n — hypothesis ranking only.
- **Counterfactual book** (resting trades 3–9 as-if-filled): 3W/4L, net **+$3.80**
  after est. fees on $16.40 cost (+23.2%); gross +$4.60. NOT booked ROI (F2).
- Trade 2 exit review queued (S26): THESIS_INVALIDATED exit at $0.50 booked +$0.66;
  ticker resolved YES (hold gross +$3.66).
- Time×price: DB ticks are >24h-to-close dominated ([0,60) empty); WS addendum
  required identical-price dedupe (9,880 rows excluded) — near-close study needs
  sustained Actions tracking (F5).
- Float-edge bug found by tests: 0.60−0.50 < 0.10 in binary; 1e-9 epsilon applied
  in sweep jump detection (F6).

## Settlement dry-run (DB COPY only, /tmp — committed DB untouched)
Injected ESPN finals (quarters present, `verify_final_consistency` True for all
14 matched games) into a copy, ran canonical `settle_ready_trades`:
settled trades 3–9 exactly as the counterfactual book (3W/4L, gross +$4.60:
−2.16, −2.50, +3.78, −2.32, +4.55, −2.43, +5.68); trade 10 (CLEBOS Dec 28)
correctly still open; ledger chain **verifies** (711 entries). This proves the
S23 settlement path works end-to-end once (a) demo fill status is confirmed by
read-only order sync in Actions and (b) a canonical cycle ingests verified
finals. Neither was done to the committed DB this session.

## Verification
- `python -m pytest tests/test_gate_sweep__shf7b3867f.py -q` → 15 passed.
- Full suite → exit 0 (1354 collected; pre-existing xfail/skip markers unchanged).
  One registry-currency failure appeared after adding files; fixed by surgical
  registry registration (committed == rebuilt for code prefixes).
- Sweep rerun is deterministic (seeded bootstrap); prereg hash verified at runtime.

## Checkpoint / next steps (in priority order)
1. Actions (owner): read-only demo order-status sync for trades 3–10 → confirm
   fills → canonical cycle ingests verified finals → settlement books (dry-run
   proves the path; F2).
2. Sweep v2 prereg (S27): first-signal-per-key universe + $0.10 floor/gap cap
   dimensions; then re-rank configurations.
3. Exit-rule v-next prereg (S26): THESIS_INVALIDATED semantics review.
4. Price_tracker owner: adopt series-init exclusion + jump epsilon in live alerts (F6/S25).
5. Integration: regenerate SUPREME_MASTER_RESEARCH_LINKS + dashboard from main
   after merge (not hand-edited here, per coordination protocol).

Regenerate sweep: `python3 -m savehumanity.gate_sweep__shf7b3867f`
