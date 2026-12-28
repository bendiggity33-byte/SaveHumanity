"""Time-price JSONL bounding (issue #232, session arena/144e4a93).

GitHub hard-rejects pushes of blobs over 100 MiB; the live tracker appends
to data/sh8b3f2a9c_8753329b_time_price.jsonl every ~15 minutes (~3 MB/h).
These tests pin the bounding logic that keeps the file under the limit:
trim only when over cap, keep the most recent complete lines, never end up
empty, never raise on IO problems.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "system"))

spec = importlib.util.spec_from_file_location(
    "sh8b3f2a9c_main_bound", ROOT / "system" / "sh8b3f2a9c_e08a1218_main.py")
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)


def _write(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
        encoding="utf-8")


def _rows(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def test_no_trim_when_under_cap(tmp_path):
    p = tmp_path / "tp.jsonl"
    _write(p, [{"i": i} for i in range(5)])
    assert mod.bound_timeseries(p, cap=1000, trim_to=500) is False
    assert len(_rows(p)) == 5


def test_trims_to_recent_complete_lines(tmp_path):
    p = tmp_path / "tp.jsonl"
    rows = [{"i": i, "pad": "x" * 40} for i in range(50)]  # ~2.1KB total
    _write(p, rows)
    assert mod.bound_timeseries(p, cap=1000, trim_to=500) is True
    kept = _rows(p)
    assert 0 < len(kept) < 50
    # the MOST RECENT lines are kept, in order
    assert kept == rows[-len(kept):]
    # every kept line is complete JSON and the file is within trim budget
    assert p.stat().st_size <= 500 + 100


def test_single_oversized_line_is_always_kept(tmp_path):
    p = tmp_path / "tp.jsonl"
    _write(p, [{"pad": "y" * 2000}])
    assert mod.bound_timeseries(p, cap=100, trim_to=50) is True
    assert len(_rows(p)) == 1  # never empty


def test_missing_file_is_a_noop(tmp_path):
    assert mod.bound_timeseries(tmp_path / "nope.jsonl", cap=10, trim_to=5) is False


def test_trimming_is_idempotent_until_growth_re_exceeds_cap(tmp_path):
    p = tmp_path / "tp.jsonl"
    rows = [{"i": i, "pad": "z" * 30} for i in range(100)]
    _write(p, rows)
    assert mod.bound_timeseries(p, cap=1000, trim_to=400) is True
    first = _rows(p)
    assert mod.bound_timeseries(p, cap=1000, trim_to=400) is False
    assert _rows(p) == first


def test_default_cap_is_well_under_the_github_limit():
    # 100 MiB = 104,857,600 bytes is the hard push-reject; the cap must
    # leave comfortable headroom for growth between trims.
    assert mod.TIMESERIES_CAP_BYTES < 100 * 1024 * 1024
    assert mod.TIMESERIES_TRIM_TO_BYTES < mod.TIMESERIES_CAP_BYTES
