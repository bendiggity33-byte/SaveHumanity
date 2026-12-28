"""Regression (arena/77dabd0c): ws-track exits before writing status on some
Actions runs (1-35 s failures with no committed status). The command must now
always record the outcome, including unexpected exceptions, and the exit code
must be 0 only when the stream connected."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _cli(monkeypatch, tmp_path):
    import sh8c4f2a9e1b7d6c.cli as cli
    monkeypatch.setattr(cli, "PRICE_PATH", tmp_path / "price-series.jsonl")
    return cli


def test_unexpected_exception_is_recorded_and_exits_2(monkeypatch, tmp_path, capsys):
    cli = _cli(monkeypatch, tmp_path)
    import sh8c4f2a9e1b7d6c.wsfeed as wsfeed

    def boom(*a, **k):
        raise RuntimeError("simulated pre-stream failure")
    monkeypatch.setattr(wsfeed, "run_ws_loop", boom)
    rc = cli.cmd_ws_track(SimpleNamespace(seconds=5, tickers="AAA-1"))
    assert rc == 2
    status = json.loads((tmp_path / "ws-track-last-run.json").read_text())
    assert status["ok"] is False
    assert "simulated pre-stream failure" in status["error"]
    assert "RuntimeError" in status["traceback_tail"]
    lines = (tmp_path / "ws-track-runs.jsonl").read_text().splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["ok"] is False


def test_success_exits_0_and_appends_history(monkeypatch, tmp_path):
    cli = _cli(monkeypatch, tmp_path)
    import sh8c4f2a9e1b7d6c.wsfeed as wsfeed
    monkeypatch.setattr(wsfeed, "run_ws_loop",
                        lambda wl, s, p, client=None: {"ok": True, "rows": 2, "ended": "time_budget"})
    assert cli.cmd_ws_track(SimpleNamespace(seconds=5, tickers="AAA-1")) == 0
    assert json.loads((tmp_path / "ws-track-last-run.json").read_text())["rows"] == 2
