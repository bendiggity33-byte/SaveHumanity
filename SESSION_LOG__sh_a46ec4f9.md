# Session checkpoint — `sh_a46ec4f9`

- **Branch:** `arena/a46ec4f9-savehumanity` (base `ad88931`)
- **Claim:** GitHub Issue #311 — isolated Tier-A/Tier-B provenance policy evaluation
- **Mode:** offline, read-only SQLite, Kalshi DEMO research only; no credentials, network requests, orders, cancellations, settlements, or real-money path.

## Completed work

1. Ran the full test suite in an isolated `.venv` with the repository's declared dependencies. The functional suite passed; the only failure was the expected registry-currency check for newly added session files.
2. Built `scripts/gate_sweep_leaderboard__sh_a46ec4f9.py`, a pure-stdlib read-only gate sweep and leaderboard. It evaluated 250 configurations (10 gate counts × 5 hard-gate sets × 5 EV thresholds) and produced the JSON/Markdown checkpoints listed below.
3. Froze `strategies/prereg_provenance_tierb_demo__sh_a46ec4f9.json` before the counterfactual run. It is explicitly `FROZEN_PROPOSAL_NOT_AUTHORIZED`, `emitting=false`, and `execution.enabled=false`.
4. Built `savehumanity/provenance_policy__sh_a46ec4f9.py` and its regression tests. The analyzer uses SQLite `mode=ro`, exact ingestion/hash/timestamp matching, per-signal timestamps, source-tier classification, freshness SLAs, and no-lookahead handling for post-dated market rows.
5. Verified the canonical DB SHA-256 was unchanged before and after analysis.
6. Built and ran `savehumanity/provenance_archive__sh_a46ec4f9.py`: exported 9,344 current retained input/tick rows into a 7.2 MB JSONL archive with per-row SHA-256 hashes and a manifest. The archive verifier passed; the source DB hash remained unchanged. The archive explicitly does not claim to recover overwritten history.

## Verified findings from the stored snapshot

- 193 stored signals: 104 sports-profile signals with 0 stored PROVENANCE passes; 89 market-slate signals with 89 stored PROVENANCE passes.
- The conservative Tier-B sports screen unlocked 0 additional candidates. All 104 sports signals remain blocked or unassessable; the sports games are synthetic and lack a complete eligible input set.
- 30 real ESPN Tier-B team-stat rows are present, but the fallback lacks the complete advanced-stat/player/injury input set required by the full sports profile.
- The market-slate ratings screen reproduced 44/89 signals from currently retained rows. The other 45 were not reconstructable because earlier ratings were overwritten or not retained; this is a durability limitation, not a claim that the stored gates were wrong.
- No ROI, calibration, settlement, or profitability claim is made: there is no verified final-score outcome dataset in this analysis.

## Files

- `savehumanity/provenance_policy__sh_a46ec4f9.py`
- `tests/test_provenance_policy__sh_a46ec4f9.py`
- `strategies/prereg_provenance_tierb_demo__sh_a46ec4f9.json`
- `data/provenance_policy__sh_a46ec4f9.json`
- `reports/PROVENANCE_POLICY__sh_a46ec4f9.md`
- `savehumanity/provenance_archive__sh_a46ec4f9.py`
- `tests/test_provenance_archive__sh_a46ec4f9.py`
- `data/provenance_input_archive__sh_a46ec4f9.jsonl`
- `data/provenance_input_archive_manifest__sh_a46ec4f9.json`
- `reports/PROVENANCE_ARCHIVE__sh_a46ec4f9.md`
- `scripts/gate_sweep_leaderboard__sh_a46ec4f9.py`
- `tests/test_gate_sweep__sh_a46ec4f9.py`
- `data/gate_sweep_leaderboard__sh_a46ec4f9.json`
- `reports/GATE_SWEEP_LEADERBOARD__sh_a46ec4f9.md`
- `MASTER_LINKS__sh_a46ec4f9.md`

## Verification

- `python3 savehumanity/provenance_policy__sh_a46ec4f9.py` — generated both provenance artifacts; DB hash unchanged.
- `.venv/bin/python -m pytest tests/test_provenance_policy__sh_a46ec4f9.py -q` — 8 passed.
- `.venv/bin/python -m pytest tests/test_gate_sweep__sh_a46ec4f9.py -q` — 4 passed.
- `.venv/bin/python -m pytest tests/test_provenance_archive__sh_a46ec4f9.py -q` — 3 passed.
- `python3 savehumanity/provenance_archive__sh_a46ec4f9.py --verify` — archive hash and all 9,344 row hashes verified.
- Full suite: **1,346 passed, 1 skipped, 3 xfailed, 4 xpassed** in 38.05s (exit code 0).

## Handoff / next highest-priority work

- Integration owner should merge the session index into `SUPREME_MASTER_RESEARCH_LINKS.md` and regenerate shared runtime registry entries after reviewing the isolated files, including the 7.2 MB durable archive if repository size policy permits.
- Complete verified official or equivalent hashed schedule/statistics/player/injury feeds before considering any emitting Tier-B version.
- Build an identical-event ESPN-vs-official finals comparison with at least 30 settled out-of-sample events before making a provenance-policy decision.
- Do not place demo orders from this research branch. Any future execution requires a new emitting preregistration, owner approval, read-only demo authentication, and duplicate-order reconciliation.
