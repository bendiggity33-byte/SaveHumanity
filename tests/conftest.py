"""Shared pytest isolation (session sh3b07645c).

Running the suite must never modify tracked files in-tree. Known writers
fixed in this session:
  * savehumanity.pipeline seed/collect runs -> pass artifact_root=<tmp>
    (see test_pipeline_seed.py, test_collect_scoreboard.py).
  * sh_arena8804f45e KalshiDemoClient appends to its connection log on
    construction/requests; its default path is cwd-relative, so any test
    instantiating it dirtied data/sh-arena8804f45e-connection-log.jsonl.
    The client now honours SH_CONNECTION_LOG; this fixture points it at tmp.
New tests that touch a client/pipeline with filesystem defaults must either
use these mechanisms or add an equivalent redirect here — verify with
`git status` after a full run.
"""
import pytest


@pytest.fixture(autouse=True)
def _isolate_connection_log(tmp_path, monkeypatch):
    monkeypatch.setenv("SH_CONNECTION_LOG", str(tmp_path / "connection-log.jsonl"))


_ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
_WATCHED_DIRS = ("reports", "data/roi", "docs")


def _artefact_digests() -> dict[str, str]:
    """sha256 of every published artefact (reports/, data/roi/, docs/).

    Content hashes, not `git status`: a file that was already dirty when the run
    started would hide a *new* overwrite, which is exactly how the fixture-data
    bug reached `main`.
    """
    import hashlib
    out = {}
    for d in _WATCHED_DIRS:
        base = _ROOT / d
        if not base.exists():
            continue
        for f in sorted(base.rglob("*")):
            if f.is_file():
                out[str(f.relative_to(_ROOT))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out


@pytest.fixture(scope="session", autouse=True)
def _suite_never_modifies_tracked_files():
    """Fail the run if any test rewrote a tracked file.

    The docstring above asks a human to eyeball `git status` after a full run.
    This makes it automatic — and it has already earned its keep: a test called
    `signal_roi.main()` with `--json/--md` redirected but not `--brief`, which
    overwrote the published reports/ROI_BOTTOM_LINE.md with one-signal fixture
    data and said "No stored signal has a verified outcome yet" on `main`.
    """
    before = _artefact_digests()
    yield
    after = _artefact_digests()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    if changed:
        raise AssertionError(
            "the test suite rewrote published artefacts: " + ", ".join(changed)
            + " — redirect those writes to tmp_path instead")
