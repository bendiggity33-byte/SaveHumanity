"""Workflow git-sync safety (arena/5094e14e).

* No workflow may resolve a merge conflict in favour of one side (-X ours/theirs).
* scripts/safe_sync.sh must merge clean histories, and on a real conflict must
  abort, leave no conflict markers, and exit non-zero. Exercised with real git
  against a bare remote; nothing touches the network.
"""
import os
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"
SCRIPT = ROOT / "scripts" / "safe_sync.sh"


def test_no_workflow_resolves_conflicts_by_side():
    bad = []
    for f in sorted(WF.glob("*.yml")):
        text = f.read_text()
        for needle in ("-X ours", "-X theirs", "checkout --ours", "checkout --theirs",
                       "merge -s ours", "--strategy-option"):
            if needle in text:
                bad.append(f"{f.name}: {needle}")
    assert bad == []


def test_sync_script_is_used_by_every_formerly_unsafe_workflow():
    names = [f.name for f in WF.glob("*.yml") if "safe_sync.sh" in f.read_text()]
    assert len(names) >= 16


def test_sync_script_has_no_silent_failure_masks():
    code = [ln for ln in SCRIPT.read_text().splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    merge_lines = [ln for ln in code if "git merge" in ln and "--abort" not in ln]
    assert merge_lines, "script must perform a merge"
    assert all("|| true" not in ln for ln in merge_lines)
    assert not any(("-X ours" in ln or "-X theirs" in ln) for ln in code)
    assert "exit 1" in code[-1] or any(ln.strip() == "exit 1" for ln in code)


def _git(cwd, *args):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    return subprocess.run(["git", "-c", "init.defaultBranch=main", *args], cwd=cwd, env=env,
                          capture_output=True, text=True, check=True)


@pytest.fixture
def remote_pair(tmp_path):
    if shutil.which("git") is None:
        pytest.skip("git not available")
    bare = tmp_path / "remote.git"
    _git(tmp_path, "init", "--bare", "-b", "main", str(bare))
    a = tmp_path / "a"
    _git(tmp_path, "clone", str(bare), str(a))
    (a / "x.txt").write_text("base\n")
    _git(a, "add", "x.txt")
    _git(a, "commit", "-m", "base")
    _git(a, "push", "origin", "main")
    b = tmp_path / "b"
    _git(tmp_path, "clone", str(bare), str(b))
    return a, b


def _run_sync(cwd):
    # Workflows configure a committer identity before syncing; mirror that here.
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    return subprocess.run(["bash", str(SCRIPT), "main"], cwd=cwd, capture_output=True, text=True, env=env)


def test_sync_merges_clean_remote_changes(remote_pair):
    a, b = remote_pair
    (b / "other.txt").write_text("remote\n")
    _git(b, "add", "other.txt")
    _git(b, "commit", "-m", "remote change")
    _git(b, "push", "origin", "main")
    (a / "local.txt").write_text("local\n")
    _git(a, "add", "local.txt")
    _git(a, "commit", "-m", "local change")
    res = _run_sync(a)
    assert res.returncode == 0, res.stderr
    assert (a / "other.txt").exists() and (a / "local.txt").exists()


def test_sync_refuses_to_resolve_a_conflict(remote_pair):
    a, b = remote_pair
    (b / "x.txt").write_text("remote edit\n")
    _git(b, "commit", "-am", "remote edit")
    _git(b, "push", "origin", "main")
    (a / "x.txt").write_text("local edit\n")
    _git(a, "commit", "-am", "local edit")
    res = _run_sync(a)
    assert res.returncode != 0
    assert "conflicted in: x.txt" in res.stderr
    assert "refusing to auto-resolve" in res.stderr
    # nothing was silently resolved: the local content is untouched, no markers, no merge in progress
    assert (a / "x.txt").read_text() == "local edit\n"
    assert "<<<<<<<" not in (a / "x.txt").read_text()
    assert not (a / ".git" / "MERGE_HEAD").exists()


def test_sync_noop_when_already_up_to_date(remote_pair):
    a, _ = remote_pair
    res = _run_sync(a)
    assert res.returncode == 0
    assert "already contains" in res.stdout


def test_publishing_workflows_do_not_mask_pytest_failures():
    """A workflow that commits/pushes data must not let a failing pytest step pass.

    Parses the YAML (skipped if PyYAML is unavailable) and checks every step that
    runs pytest: no ``continue-on-error`` on it, and any pipeline that pipes pytest
    output must set ``pipefail`` so the exit code of pytest is not discarded.
    """
    yaml = pytest.importorskip("yaml")
    offenders = []
    for f in sorted(WF.glob("*.yml")):
        text = f.read_text()
        if "git push" not in text:
            continue
        doc = yaml.safe_load(text)
        for job_name, job in (doc.get("jobs") or {}).items():
            for step in job.get("steps") or []:
                run = str(step.get("run") or "")
                if "pytest" not in run:
                    continue
                if step.get("continue-on-error") in (True, "true"):
                    offenders.append(f"{f.name}:{job_name}:{step.get('name')} continue-on-error")
                if "|" in run and "pipefail" not in run:
                    offenders.append(f"{f.name}:{job_name}:{step.get('name')} piped pytest without pipefail")
    assert offenders == [], offenders
