# Session sh1beb199b — simple, reproducible ROI rankings (branch arena/1beb199b-savehumanity)

Task: *"turn our ROI analysis and make it simple to understand and way to reproduce
the results and rank best signals by ROI"* (under the standing Kalshi-github-4.0
autonomous directive; demo only, no keys touched, no network needed).

## Diagnosis (measured, not assumed)

Three existing tools gave three apparently contradictory ROI headlines, all from
the same canonical DB (`data/savehumanity.db`, 297 signals / 24 demo trades):

| Tool | Book | Headline |
|---|---|---|
| `leaderboard.py` (stale, generated 2026-12-28, 10 trades) | recorded demo exits | −12.2% (n=2) |
| `settlement_replay__sh5b82e809` (frozen, needs `--allow-different-db`) | BET signals held to settlement, ladder stakes | +9.0% (n=10, p=0.83) |
| `gate_tournament.py` | model-implied EV | hypothesis, not cash |

Plus: 51 settled signals are really **27 deduped (ticker,side) from 14 games**
(each game emits both legs, twice across cycles) — signal-count rankings
triple-count games. The committed leaderboard was also stale (missing the
v2 and SH-9531E0EA strategies now in the DB).

## Delivered

- **`savehumanity/roi.py`** (`python -m savehumanity.roi`) — single canonical,
  read-only, offline entry point. Frozen method (documented in module docstring):
  - Settlement via the existing frozen v2 resolver (S1 Kalshi > S3 finals > S2 ESPN), seed excluded, lookahead excluded.
  - **Headline ROI = 1 contract per deduped settled signal**, after the assumed
    `0.07·p·(1−p)` fee (gross shown alongside): `ROI% = 100·net/cost`.
  - Four books kept side-by-side and labelled in plain English (A recorded exits
    via leaderboard math, B BET ladder replay, C all-settled 1-contract, D model-implied).
  - Group rankings by strategy / gates passed / BET-vs-REJECT / entry price /
    model edge / staking tier / category; individual settled signals ranked by ROI.
  - **RANKED only at ≥30 distinct settled games**; Wilson CI on win rate; t/p per group.
  - Reproducibility: payload SHA-256 over canonical JSON excluding timestamp/paths;
    `--verify-only` recomputes and compares (exit 1 on tamper/drift). Records DB +
    finals-DB SHA-256, row counts, fee/unit assumptions.
- **Generated artifacts**: `reports/ROI_RANKINGS.md` + `.html`, `data/roi_rankings.json`,
  `data/roi_signals.csv` (27 ranked rows). Regenerated stale
  `reports/STRATEGY_LEADERBOARD.md` (+json/history) with its own CLI; added a
  durable ROI pointer to the leaderboard renderer.
- **CI** (`.github/workflows/ci.yml`): new step regenerates ROI artifacts to /tmp,
  runs `--verify-only`, asserts committed payload hash matches — drift fails CI.
- **README**: ROI rankings linked first under "Start here" + quickstart commands.
- **Tests**: `tests/test_roi_rankings.py` (12 tests: hand-computed PnL/ROI, dedup,
  bands, Wilson, ranked-above-provisional, hash stability, minimal-DB integration
  incl. tamper detection, canonical-DB read-only smoke).

## Headline findings (at DB snapshot dd56cf12…, payload 4aaa50cd…)

- **No group is RANKED; no signal type is proven profitable.** 14 distinct games < 30.
- Book A recorded exits: 2 trades, −$0.59 / −12.2%. Book B BET ladder replay:
  +$2.13 on $23.70 (+9.0%, p=0.83 — noise). Book C headline (deduped, 1-contract):
  −$0.73 on $13.32 (−5.5%, p=0.65). Book D model-implied promised **+$35.23** at
  ladder stakes vs **+$4.07 delivered** — the calibration gap is the finding.
- Directionally (PROVISIONAL only): BET filter helped vs REJECT (+49.7% vs −18.8%
  1-contract ROI, both n.s.); 9/10-gate slice +75.0% (6 games); edge ≥0.15 slice
  lost everything (2 games, 0% wins) — treat as hypotheses to test out-of-sample,
  never as promotion signals.
- Best individual settled signal by ROI: `KXNBAGAME-26DEC27OKCHOU-OKC`
  (+239.9% 1-contract) — mostly entry-price luck; see report §4 caveat.

## Reproduce / verify

```bash
python -m savehumanity.roi
python -m savehumanity.roi --verify-only
python -m pytest tests/test_roi_rankings.py -q
```

## Next (standing directive, unchanged)

Re-run as settlements accumulate toward ≥30 distinct games; only then revisit
promotion. Calibration (Book D vs C gap) is the highest-value modelling target.

## Follow-up (same session): tables at the beginning of the repository

Request: *"Organize and provide easy clear to read tables at the beginning of
the repository."* The README previously opened with chronology (session notes)
and buried ROI under "Start here" item 0. Now, directly under the title/intro
and DEMO warning (lines ~12-69), a generated **"ROI at a glance"** block holds:

- verdict bullets (evidence size, promised-vs-delivered, bottom line),
- the 4-books table (A recorded / B BET ladder / C headline 1-contract / D model-implied),
- compact rankings by strategy, by gates passed, by BET-vs-REJECT,
- top-8 settled signals by ROI, and the 30-second reproduce commands.

Implementation: `render_readme_tables` / `splice_readme` / `update_readme` in
`savehumanity/roi.py`, spliced between `<!-- ROI-TABLES:BEGIN/END -->` markers
(idempotent regex splice — a first version accumulated a stray `-->` on
re-runs; caught by `--verify-only --update-readme` mismatch, fixed and pinned
by test). Refresh: `python -m savehumanity.roi --update-readme`; CI now also
runs `--verify-only --update-readme` so stale README tables fail the build.
3 new tests (15 total in `tests/test_roi_rankings.py`); full suite re-run green
after registry regeneration.
