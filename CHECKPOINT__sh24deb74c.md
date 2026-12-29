# Checkpoint — sh24deb74c (2026-12-29, branch arena/24deb74c-savehumanity)

Resume here. Demo only; never real money. Read `reports/ROI_LEADERBOARD.md` first.

## State

- Canonical ROI: **−5.1%** (63 resolved, $−1.65/$32.65, p=0.654) — RANKED, not
  significant. Nothing promotable. Front-page fingerprint
  `9734527e10f4a0ce74026599089e72115a425323ac84d89f3ebf012cbfc618e7`.
- Verify (offline, ~2s): `python3 -m savehumanity.roi_frontpage --check`
  → `REPRODUCTION MATCH`. Regenerate after any DB/report change:
  `python3 -m savehumanity.roi_frontpage` (also refreshes README top block).
- Engines: `signal_roi --verify` OK; `roi_rank__sh6cae3694 --check` OK
  (payload `373940f5…`); `roi_rank rank --check` OK (frozen n=51 snapshot).
- Gates: k=1..10 realized sweep + diagnostics in leaderboard §3;
  `risk_limits`/`edge_ev` helpful, `edge_vs_market` counter-productive
  (all directional). 144-config grid: 0 STABLE, 0 Bonferroni-significant.

## Next highest-value steps (in order)

1. Let the scheduled read-only backfill
   (`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`, Actions) resolve the
   160 pending signals as their Jan-2027 closes pass; regenerate front page;
   re-rank. Do not tune thresholds until resolved n ≥ ~2× current.
2. Emit scored signals for non-NBA categories (weather/politics/elections/
   mentions/crypto/economics) via existing category models/gates; leaderboard
   §5 surfaces them automatically once resolved ≥1 (ranked at ≥30).
3. Point `docs/roi.html` at `ROI_LEADERBOARD.md` / regenerate from front-page
   payload.
4. When distinct settled games ≥30: re-run gate-config promotion criteria
   (STABLE walk-forward + Bonferroni) — nothing passes today.

## Constraints remembered

- DB opened `mode=ro` by all ROI engines; fingerprints are over consumed
  rows/numbers, **not** DB file hashes (ticks append constantly).
- Frozen artifacts (`strategies_prereg/`, roi_dataset snapshot) are never
  rewritten; refresh reports instead.
- Sandbox has no Kalshi egress and no repo secrets: live/demo behaviour is
  proven by tests here and by Actions there. See `SESSION_LOG__sh24deb74c.md`.
