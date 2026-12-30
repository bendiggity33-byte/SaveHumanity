"""GitHub Actions workflow hygiene audit (stdlib only, read-only).

2026-12-30 (arena/0b42067a, Priority 7). The repo carries ~88 workflows;
~60 hold ``contents: write`` because scheduled cycles commit refreshed
DB/report state back (by design — see REPO_MAP). The failure mode is
concurrent writers racing on the binary SQLite DB plus unsafe conflict
shortcuts (``git pull -X ours`` silently discarding remote updates).

This audit reports, without modifying anything:

* total workflows, scheduled count, ``contents: write`` count;
* write workflows NOT serialized under the canonical
  ``savehumanity-write`` concurrency group (they can race the canonical
  cycle's DB commit);
* files containing the ours-strategy pull shortcut;
* per-workflow schedule presence, so consolidation candidates (a
  scheduled legacy writer superseded by the canonical cycle) are
  enumerable rather than anecdotal.

Consolidation beyond serialization is deliberately incremental: the
canonical cycle already superseded six legacy workflows (their schedules
were removed when it landed). Deleting the remaining per-session cycles
in one sweep would break their owners' data flows; this audit is the
inventory that makes cycle-by-cycle consolidation auditable.
"""
from __future__ import annotations

import re
from pathlib import Path

CANONICAL_WRITE_GROUP = "savehumanity-write"
_OURS_PULL = re.compile(r"git\s+pull[^#\n]*-X\s+ours")
_GROUP = re.compile(r"^\s+group:\s*(\S+)\s*$", re.M)


def audit_workflows(root: str | Path) -> dict:
    """Audit ``<root>/.github/workflows/*.yml`` (root = repo root)."""
    wf_dir = Path(root) / ".github" / "workflows"
    files = sorted(wf_dir.glob("*.yml")) if wf_dir.exists() else []
    write_no_canonical_group = []
    ours_shortcut_files = []
    scheduled_write = []
    n_write = n_sched = 0
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        writes = "contents: write" in text
        sched = bool(re.search(r"^\s+schedule:\s*$", text, re.M))
        if writes:
            n_write += 1
            m = _GROUP.search(text)
            group = m.group(1).strip('"\'') if m else None
            if group != CANONICAL_WRITE_GROUP:
                write_no_canonical_group.append(
                    {"file": p.name, "concurrency_group": group})
            if sched:
                scheduled_write.append(p.name)
        if sched:
            n_sched += 1
        if _OURS_PULL.search(text):
            ours_shortcut_files.append(p.name)
    return {
        "total_workflows": len(files),
        "scheduled": n_sched,
        "contents_write": n_write,
        "canonical_write_group": CANONICAL_WRITE_GROUP,
        "write_workflows_without_canonical_group": write_no_canonical_group,
        "ours_shortcut_files": ours_shortcut_files,
        "scheduled_write_workflows": scheduled_write,
        "ok": not write_no_canonical_group and not ours_shortcut_files,
    }
