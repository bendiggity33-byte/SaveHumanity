# Session log — arena/ade47268-savehumanity (shade47268), 2026-12-29

Branch: `arena/ade47268-savehumanity` (from `8d8f4d2` on main). Demo-only
throughout; no keys, no network needed for this session's work.
Directive for this session: *"turn our ROI analysis and make it simple to
understand and a way to reproduce the results and rank best signals by ROI"*,
under the standing Kalshi-github-4.0 autonomous-research directive.

## Diagnosis (verified at session start)

ROI existed in three places with three different meanings, which read as
contradicting each other:

| Home | Meaning | Headline at base |
|---|---|---|
| `savehumanity/leaderboard.py` → `reports/STRATEGY_LEADERBOARD.md` | BOOKED demo-trade ROI | −12.2% (n=2 closed) |
| `savehumanity/settlement_replay__sh5b82e809.py` → `reports/SETTLEMENT_REPLAY__sh5b82e809.md` | REALIZED hold-to-settlement (144-config grid) | stored-BET +$2.13/$23.70, p=0.83; grid top +$4.81 |
| `savehumanity/gate_tournament.py` / `gate_sweep__shf7b3867f.py` | MODEL-IMPLIED / EV-layer expectations | +25.9% emitting … +315% on 4 signals (penny inflation) |

Canonical DB at base: 297 signals (21 BET), 24 demo trades (2 closed),
4,160 resolutions. Re-running the frozen replay (`--allow-different-db`,
DB file hash had moved with price ticks) reproduced its headline exactly:
51 settled / 27 tickers / 14 games, stored-BET +$2.13 on $23.70 (9.01%,
p=0.826175), grid top k5–k8 +$4.81. That became the reconciliation target.

## What shipped

- **`savehumanity/roi.py`** (new, canonical name — no session suffix):
  one offline, read-only command regenerating three labelled layers that
  are never blended — BOOKED (`leaderboard.load_trades/metrics_for`),
  REALIZED (`settlement_replay.resolve_signal` S1>S3 — legacy ESPN finals
  DB deliberately not read, so the canonical DB is the only input;
  `stake_bet`/`summarize_bets` ladder; `gate_tournament.signal_qualifies`
  k-sweep), MODEL-IMPLIED (labelled "not profit" everywhere).
  Primary ranking universe is **deduped** (first signal per
  strategy+ticker+side): 51 raw → 27 deduped over 14 games. Groups are
  RANKED only at ≥30 settled signals over ≥10 distinct games, else
  PROVISIONAL below every ranked group; within a tier ROI↓, net↓, n↓,
  name↑ (deterministic). Slices: strategy, gates passed, BET/REJECT,
  price bucket, model-prob bucket, model-EV bucket, league, category.
  Outputs: `reports/ROI_SIMPLE.md`, `roi_simple.json`, `roi_signals.csv`
  (every deduped settled signal ranked by 1-contract ROI),
  `roi_rankings.csv`. `--check` recomputes from the DB and verifies all
  four files (input/content SHA-256; the DB *file* hash is reported but
  excluded from the check because price ticks move it without changing ROI).
- **`reports/ROI_SIMPLE.md`** — the readable deliverable: TL;DR verdict
  (“no group is promotable yet”), the one formula with a $0.40 example,
  BOOKED §1, REALIZED §2 with ranked groups + stored-BET ladder + k-sweep,
  best/worst individual signals (with the “individual ROI mostly says
  *was it cheap?*” warning), slice rankings, MODEL-IMPLIED §4, and a
  trust checklist. Numbers reconcile to the frozen replay (above).
- **`tests/test_roi_simple.py`** (12 tests): hand-computed fee/ROI/EV,
  bucket boundaries, RANKED thresholds (n *and* distinct games),
  provisional-below-ranked ordering, dedup, a synthetic fixture DB
  exercising S1/S3 settlement, lookahead exclusion, seed exclusion,
  booked-vs-realized separation, ladder replay; reproducibility
  (identical hashes on recompute) and `--check` tamper detection on both
  MD and CSV; canonical-DB smoke pinning the frozen replay headline
  (+$2.13 / $23.70 / n=10) so any future drift fails loudly.
- **`leaderboard.py`**: one pointer bullet to `ROI_SIMPLE.md` in
  “Reading this board”; regenerated `STRATEGY_LEADERBOARD.md/.json`
  (DB now holds 24 trades / 3 strategies — the committed board was stale
  at 10 trades / 1 strategy) + one history line.
- **`.github/workflows/roi-simple.yml`**: weekly (Mon 13:30 UTC) +
  dispatch; regenerates, `--check`s, runs ROI tests, commits back only
  report files if numbers moved. No secrets (fully offline).
- README “ROI, simply” section up top; `SUGGESTIONS_AND_CHANGES.md` S37.

## Findings surfaced by the simple view

- Best realized group is the only strategy, at **−5.5%** deduped
  1-contract ROI — i.e. the current best signal set is (provisionally)
  break-even-to-negative realized, while its MODEL-IMPLIED ROI on the
  BET subset is +28.8% (selection-flattered). That gap is the calibration
  problem, now visible in one table instead of three documents.
- BET beat REJECT realized (+49.7% vs −18.8%, provisional, n=9/18) — gates
  directionally help, nowhere near significant.
- Gate pass-count k is not binding realized: k5–k8 identical (+$4.81),
  k9 +$4.05 on fewer bets, k10 collapses to 1 bet −104%. The hard gates
  (provenance/risk) and the $0.10 price floor do the work. (An emitting
  disagreement cap ≤0.15 in a first draft left only 1 settled bet and hid
  this; the sweep therefore matches the frozen grid's top settings.)
- 9/10-gate slice tops ROI (+75%, n=6) on $1.67 of contracts — exactly the
  small-stake noise the RANKED rule exists to demote. It stays PROVISIONAL.

## Verification

- `python -m savehumanity.roi` → settled_raw 51, deduped 27;
  `--check` → ok (input `9524e4d7…`, content `df72e880…` at ship time).
- `pytest tests/test_roi_simple.py tests/test_leaderboard__sh_e2ac4cdc.py
  tests/test_settlement_replay__sh5b82e809.py
  tests/test_gate_tournament_deadbook__sh4b843912.py` — all pass.
- DB opened read-only throughout (mtime unchanged in smoke test).

## Queued / limitations

- Promotion still needs ≥30 settled signals over ≥10 distinct games in one
  group (today: 27 over 14 for the sole strategy) — a data-accumulation
  problem, not a tuning problem. The weekly workflow keeps ranks current.
- S3 (main-DB finals) is included; legacy S2 ESPN DB is not read by
  `roi.py` (contributed 0/51 in the frozen v2 replay). Dashboard panel for
  ROI_SIMPLE is a follow-up, not done here.
- Individual-signal ROI ranking is provided for audit only; decisions
  should use group rankings (cheap winners dominate individual ROI).
