"""Blocking guard for GitHub Actions writers (directive P3, 2026-12-30).

Overlapping workflow runs that commit the binary SQLite DB cause lost updates:
the later push overwrites rows another run just wrote. These tests pin the
invariants that the 2026-12-30 audit established and make regressions fail CI.

Invariants (hard, must pass):
  1. every workflow with `contents: write` declares a `concurrency` group;
  2. every workflow that stages the tracked DB is in the shared `savehumanity-write`
     group;
  3. no workflow uses `cancel-in-progress: true` on `savehumanity-write` (a run must
     never be killed mid-commit);
  4. no workflow force-pushes.

Frozen hazard list (known, owner decision pending; see reports/WORKFLOW_SAFETY_AUDIT.md):
  the workflows that resolve conflicts with `-X ours`/`-X theirs` and `|| true`, and the
  ones that `git reset --hard`. The test FAILS if a new file adds either pattern, so
  the list can only shrink deliberately. Shrinking it is the recommended next step.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"
SHARED = "savehumanity-write"

# Frozen (2026-12-30): conflict-resolution that can keep only one side of a merge.
KNOWN_OURS_THEIRS = {
    "cycle.yml", "daily-settle-and-pages.yml", "daily-slate-refresh.yml",
    "h4f5a488e23a__daily_pipeline.yml", "h7a644a53057__live_tracker_workflow.yml",
    "h9d1a4e7c260__source_probe.yml", "hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634.yml",
    "hb7e2c9f4d18__execution_canary.yml", "market-price-collector.yml", "settle-and-report.yml",
    "sh-14e309be-reverify__840e4c428cb8.yml", "sh-c3c1f71f-backtest-selfimprove__7abf74e26a00.yml",
    "sh-c3c1f71f-data-refresh__23e30eed5ed2.yml", "sh-c3c1f71f-live-tracker__58b2ce96a21c.yml",
    "sh-c3c1f71f-research-cycle__fb27b0c3240b.yml", "sh_c57367ad_daily_cycle.yml",
}
# Frozen: workflows that discard local state with `git reset --hard origin/<branch>`.
KNOWN_RESET_HARD = {
    "4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml",
    "category-expansion__sh2f20767d.yml", "h2f9a7c3d15__roi_ranking.yml",
}
OURS_THEIRS_RE = re.compile(r"-X\s*(ours|theirs)|checkout\s+--(ours|theirs)")
DB_STAGE_RE = re.compile(r"git add[^\n]*(savehumanity\.db|-A\b|\s\.(\s|$))")


def _workflows():
    for p in sorted(WF.glob("*.y*ml")):
        yield p, p.read_text(encoding="utf-8")


def _writers():
    for p, text in _workflows():
        if "contents: write" in text:
            yield p, text, yaml.safe_load(text)


def _group(doc):
    conc = (doc or {}).get("concurrency")
    if isinstance(conc, dict):
        return conc.get("group"), conc.get("cancel-in-progress")
    if isinstance(conc, str):
        return conc, None
    return None, None


def test_every_contents_write_workflow_declares_a_concurrency_group():
    missing = [p.name for p, _t, doc in _writers() if not _group(doc)[0]]
    assert not missing, f"writers without a concurrency group (overlapping writes): {missing}"


def test_every_db_stager_is_serialized_in_the_shared_group():
    bad = []
    for p, text, doc in _writers():
        if "savehumanity.db" in text and DB_STAGE_RE.search(text):
            if _group(doc)[0] != SHARED:
                bad.append((p.name, _group(doc)[0]))
    assert not bad, f"DB writers outside '{SHARED}' (lost-update risk): {bad}"


def test_shared_group_never_cancels_in_progress():
    bad = [p.name for p, _t, doc in _writers()
           if _group(doc)[0] == SHARED and _group(doc)[1] is True]
    assert not bad, f"'{SHARED}' must queue, not cancel mid-write: {bad}"


def test_no_workflow_force_pushes():
    bad = [p.name for p, text in _workflows() if re.search(r"git push[^\n]*(--force\b|-f\b|--force-with-lease)", text)]
    assert not bad, f"force push found: {bad}"


def test_conflict_resolution_hazards_do_not_grow():
    found = {p.name for p, text in _workflows() if OURS_THEIRS_RE.search(text)}
    new = sorted(found - KNOWN_OURS_THEIRS)
    assert not new, (f"new workflow(s) resolve Git conflicts by keeping one side (-X ours/theirs): {new}. "
                     "This can silently drop research data; fail loudly instead.")


def test_hard_reset_hazards_do_not_grow():
    found = {p.name for p, text in _workflows() if "git reset --hard" in text}
    new = sorted(found - KNOWN_RESET_HARD)
    assert not new, f"new workflow(s) use 'git reset --hard' on a shared branch: {new}"
