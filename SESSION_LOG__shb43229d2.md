# SESSION_LOG__shb43229d2 — arena/b43229d2-savehumanity (2026-12-28)

Claim: GitHub issue #195 (non-overlapping scope; avoided #130/#132/#141/#165/#168 scopes).
Branch: `arena/b43229d2-savehumanity` from `a81b7db` (main).

## Baseline (verified before edits)
- Full suite: 737 tests, **5 failures** — `file_registry.json` stale vs tree;
  `sh_5d218550` staking study asserted frozen `len(records)==27` (live archive now 17);
  `sh_e7bad6cb` deep-analysis asserted exactly 1 settled trade @ -$2.39 (live ledger now 12 settled);
  integration-verification registry test failing on the same stale registry.
- Canonical DB census: games 30, simulations 52 (**4 seed games × 13 rows** — the #188
  duplication mechanism, verified live), signals 193 (12 BET / 181 REJECT), trades 10
  (2 closed realized -$0.59, 8 resting, 0 settled), price_ticks 35,217, price_moves 4,231,
  markets 26,227, ledger 647, weather_revisions 18 (all SEED_SYNTHETIC), injury_diffs 0.

## Changes
1. **Defect #188 (dashboard repeats seed rows)** — `savehumanity/dashboard.py`:
   headline now shows latest simulation per game; projections/bets show latest signal
   per (ticker, side, strategy); all-history totals printed next to shown counts.
   New tests `tests/test_dashboard_dedup_ledger_export__shb43229d2.py` (13-cycle fixture).
   Verified on seed E2E: each SEED game appears exactly once in `docs/index.html`.
2. **Incident #182 persistence path** — canonical workflow
   (`4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml`):
   commit step rewritten from commit-then-`pull --rebase` (binary-DB conflict loop that
   lost run 52013461482) to fresh whole-file commits on latest origin, with TEXT-ONLY
   fallback commit, DB snapshot uploaded as workflow artifact, a read-only
   demo-order reconcile step (GET orders/positions vs DB open trades → annotation +
   `data/auth_checks/reconcile_latest.json`), and a text ledger mirror via new
   `savehumanity.ledger.export_ledger_jsonl`. YAML parsed + embedded bash `bash -n` clean.
   **No live dispatch performed this session.** Historical reconcile of run 52013461482
   still requires Actions UI + Kalshi DEMO portfolio with secrets (flagged, #182 stays open).
3. **Brittle tests repaired** — frozen-count assertions replaced with invariants +
   uniqueness/agreement checks (`tests/sh_5d218550__test_staking_standardization.py`,
   `tests/sh_e7bad6cb__test_deep_analysis.py`); fixture-level hash-join coverage unchanged.
4. **Session analysis** — `scripts/maxexec_report__shb43229d2.py` (read-only) →
   `reports/SESSION_2026-12-28__shb43229d2__MAXEXEC.md` + `data/shb43229d2__session_payload.json`:
   every-trade table, event-type ROI ranking (NBA n=2, flagged small-n), gate ablation
   (RISK_LIMITS 21.8% pass is dominated by 0-unit plans — open question Q1 from
   deep_analysis), 1-unit re-pricing of latest signals (55 tickers: 0 High / 0 Medium /
   20 Low / 35 None — no live simulation disagreement exists for market-slate games, so
   cap is Low by construction), time×price census, weather flag.
5. **Registry** — `file_registry.json` regenerated repo-relative after all edits.

## Environment findings (sandbox-bounded, logged not fabricated)
- `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`: absent here (Actions secrets by design;
  `gh secret list` → 403). `--mode auth-check` → `authenticated:false` + logged limitation, exit 0.
- Egress to `external-api.demo.kalshi.co` and `cdn.nba.com` → TLS EOF (blocked);
  `api.github.com` reachable. Sibling Actions run "Kalshi Demo Auth Check (read-only)"
  completed success 2026-12-28 → secrets appear configured at repo level; live proof
  belongs to Actions (owner claim #168), not this sandbox.
- Seed E2E (`--mode seed` to tmp artifact root): 8 signals, 0 bets (PROVENANCE hard gate
  by design), 7 pre-registrations frozen, ledger chain verified.

## Verification
- Targeted: dashboard dedup + ledger export + staking + deep-analysis + dashboard + ledger tests green.
- Full suite: see PR; registry regenerated last so hash invariants hold at commit time.

## Flagged for review
- #182 historical reconciliation (run 52013461482 orders unknown) — needs human/Actions read.
- RISK_LIMITS 0-unit-plan semantics (deep_analysis Q1): attribution change only, needs
  pre-registered -v3 sign-off; not changed here.
- Live NWS weather revisions: none persisted yet (seed only) — weather event study waits
  for first live Actions cycle with real forecasts.
