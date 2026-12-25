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
