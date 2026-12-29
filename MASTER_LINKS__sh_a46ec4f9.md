# SUPREME MASTER RESEARCH LINKS — session `sh_a46ec4f9`

Isolated index for integration review. This file does not replace the central
`SUPREME_MASTER_RESEARCH_LINKS.md`; the integration owner should merge it after
review because shared master documents are owned by the integration step.

## Claim and checkpoints

- [GitHub claim issue #311](https://github.com/bendiggity33-byte/SaveHumanity/issues/311)
- [Session log](SESSION_LOG__sh_a46ec4f9.md) — branch, scope, findings, verification, and handoff.
- [Provenance policy report](reports/PROVENANCE_POLICY__sh_a46ec4f9.md)
- [Provenance policy JSON payload](data/provenance_policy__sh_a46ec4f9.json)
- [Frozen non-emitting Tier-B proposal](strategies/prereg_provenance_tierb_demo__sh_a46ec4f9.json)
- [Provenance policy analyzer](savehumanity/provenance_policy__sh_a46ec4f9.py)
- [Provenance policy tests](tests/test_provenance_policy__sh_a46ec4f9.py)

## Gate sweep and permanent leaderboard inputs

- [Gate sweep / trade-analysis report](reports/GATE_SWEEP_LEADERBOARD__sh_a46ec4f9.md)
- [Gate sweep JSON payload](data/gate_sweep_leaderboard__sh_a46ec4f9.json)
- [Gate sweep analyzer](scripts/gate_sweep_leaderboard__sh_a46ec4f9.py)
- [Gate sweep tests](tests/test_gate_sweep__sh_a46ec4f9.py)

## Durable provenance input archive

- [Archive report](reports/PROVENANCE_ARCHIVE__sh_a46ec4f9.md)
- [Archive manifest](data/provenance_input_archive_manifest__sh_a46ec4f9.json)
- [Hashed JSONL archive](data/provenance_input_archive__sh_a46ec4f9.jsonl) (9,344 current retained rows; 7.2 MB)
- [Archive exporter](savehumanity/provenance_archive__sh_a46ec4f9.py)
- [Archive tests](tests/test_provenance_archive__sh_a46ec4f9.py)

## Source data and safety boundaries

- [Canonical read-only database](data/savehumanity.db) — source for both offline analyses; opened with SQLite `mode=ro`.
- [Project board](PROJECT_BOARD.md) and [agent coordination protocol](AGENT_COORDINATION.md).
- [Limitations and flagged review](LIMITATIONS_AND_FLAGGED_REVIEW.md).

## Verification commands

```bash
python3 savehumanity/provenance_policy__sh_a46ec4f9.py
.venv/bin/python -m pytest tests/test_provenance_policy__sh_a46ec4f9.py -q
python3 scripts/gate_sweep_leaderboard__sh_a46ec4f9.py
.venv/bin/python -m pytest tests/test_gate_sweep__sh_a46ec4f9.py -q
python3 savehumanity/provenance_archive__sh_a46ec4f9.py --verify
.venv/bin/python -m pytest tests/test_provenance_archive__sh_a46ec4f9.py -q
```

No credentials are stored in these links or artifacts. No Kalshi orders were
placed, no real-money path was used, and no live performance claim is made.
