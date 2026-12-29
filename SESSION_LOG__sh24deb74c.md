# Session log — sh24deb74c (branch arena/24deb74c-savehumanity, 2026-12-29)

Ask ("Kalshi github 4.0"): make the ROI analysis simple to understand, easy to
reproduce, and rank the best signals by ROI — with clear tables at the beginning
of the repository. Plus the standing directive: autonomous, keep testing
strategies/gates/categories, preserve checkpoints, never real money.

## Audit findings (before changing anything)

1. Four differently-defined ROI numbers coexisted and were interleaved through a
   649-line README: R1 recorded demo (+40.5%, n=5), R3 stored-BET ladder
   (+27.7%, n=12), R4 all-settled ladder (+11.9%), R5 canonical 1-contract
   (−5.1%, n=63), R6 frozen snapshot (−5.2%, n=51). Each engine was verified;
   no page reconciled them for a newcomer.
2. `python3 -m savehumanity.roi_rank__sh6cae3694 --check` FAILED on arrival:
   committed `reports/ROI_ANALYSIS.md` was stale (DB/finals SHA-256 drifted as
   scheduled bots appended ticks). Regeneration proved every *number* identical
   — only the two DB hashes and the payload fingerprint (which hashes them)
   changed. Fragile contract: file-hash fingerprints break on harmless appends.
3. `reports/ROI_RANKING.md` was linked from README and the roi-ranking workflow
   but **did not exist** (broken link). Regenerated from the frozen snapshot.
4. `signal_roi --verify` and `roi_rank rank --check` already passed; 66 existing
   ROI tests passed. Pending 160 signals are genuinely unsettled at snapshot
   time (next close 2027-01-01); no offline resolver miss was found.
5. Category coverage: only NBA has scored signals. Weather (40 settled mkts),
   Economics (868), Crypto (137), NFL/NCAA (0 scored) etc. are
   `INSUFFICIENT_DATA`, not zero ROI.

## Decision

Do **not** build a fifth ROI engine. Build one reconciler
(`savehumanity/roi_frontpage.py`) that recomputes the canonical and ladder
engines live (read-only DB), loads the frozen snapshot as a labelled
cross-check, asserts agreement where definitions coincide, and renders ONE
deterministic front page. Fingerprints cover consumed rows/numbers, never raw
DB file hashes (the lesson of finding 2).

## Implemented

- `savehumanity/roi_frontpage.py`
  - `build()` → reconciliation R1–R6, strategies/gate-count/decision/price-band
    rankings (n≥30 first), **new realized minimum-gates sweep k=1..10**,
    per-gate diagnostics, category coverage, best/worst signals, frozen
    144-config grid summary, frozen roi_rank top-5 + walk-forward, engine
    agreement checks, fingerprints.
  - Renders `reports/ROI_LEADERBOARD.md`, `data/roi/roi_frontpage_latest.{json,csv}`,
    and the generated marker block at the TOP of `README.md`. No timestamps in
    md/csv/README block → byte-stable artifacts.
  - CLI: default regenerate; `--check` → `REPRODUCTION MATCH` (exit 0) or exact
    drift (exit 1), writes nothing; `--explain <id>` delegates to `signal_roi`.
- Findings published (all from the 63 settled canonical signals):
  canonical ROI −5.1% ($−1.65/$32.65, p=0.654, RANKED-not-significant);
  k-sweep is **not** monotone (k≥8 +5.5% n=25 directional; k≥10 n=1 loser);
  `risk_limits` (+44.2 pts) and `edge_ev` (+34.3) discriminate,
  `edge_vs_market` (−38.8) is counter-productive; 144-config grid still
  0 STABLE / 0 Bonferroni-significant. Best strategy by ROI remains
  `SH-STRAT-005-…-v1` (n=59, −5.1%) simply because v2 has n=4 (NO EVIDENCE).
- Regenerated stale `reports/ROI_ANALYSIS.md` + `data/roi_rankings__sh6cae3694.json`
  + CSV (numbers unchanged; hashes/fingerprint refreshed) and restored
  `reports/ROI_RANKING.md`.
- Tests `tests/test_roi_frontpage__sh24deb74c.py` (10): determinism + DB
  read-only hash, engine agreement, R1–R6 reconciliation shape, n≥30 ranking
  rule on synthetic rows, hand fee/PnL arithmetic for signal 106, k-sweep
  monotonicity of n, committed-artifact reproduction, tamper-fails-fingerprint,
  README block position/sync, leaderboard sections, CSV completeness.
- CI `.github/workflows/roi-frontpage-check__sh24deb74c.yml`: front-page tests
  + all three engine checks.
- Pointers: `SUPREME_MASTER_RESEARCH_LINKS.md` (new Kalshi 4.0 section),
  `docs/ROI_IN_60_SECONDS.md` §8, `SUGGESTIONS_AND_CHANGES.md` S37–S41,
  `LIMITATIONS_AND_FLAGGED_REVIEW.md` (this session), `file_registry.json`
  regenerated.

## Verification (this session)

- `python3 -m savehumanity.roi_frontpage --check` → `REPRODUCTION MATCH`
  fingerprint `9734527e10f4a0ce74026599089e72115a425323ac84d89f3ebf012cbfc618e7`
- `signal_roi --verify` MATCH; `roi_rank__sh6cae3694 --check` OK
  (payload `373940f5…`); `roi_rank rank --check` OK.
- pytest: new 10 + existing ROI 66 = 76 passed; **full suite exit 0** (after
  `pip install -r requirements.txt`).

## Not done / queued (no silent gaps)

- S41: grow resolved n (160 pending close from 2027-01-01) via the scheduled
  read-only backfill in Actions — sandbox egress cannot reach Kalshi, and no
  demo/live run was attempted here. No orders placed anywhere.
- Category signal emission (S-C6 from session sh2f20767d) remains queued in
  the live pipeline; front page §5 will surface their ROI automatically once
  scored.
- `docs/roi.html` still renders the older `signal_roi` payload layout; it now
  trails the front page by one regeneration. Linking it to
  `ROI_LEADERBOARD.md` is a follow-up, not done here to avoid dashboard churn.
