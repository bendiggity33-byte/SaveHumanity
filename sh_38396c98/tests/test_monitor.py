"""Tests for the sh_38396c98 Tier-B rolling-window policy monitor.

All offline: synthetic history records exercising the same shapes the
sh_9ff923da loop writes (run_id, date, espn/br status blocks, agreement
dicts with the compare_sources field names).
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from monitor import (HISTORY_GLOB, POLICY, dedupe_by_date, evaluate,  # noqa: E402
                     hashed_name, load_history, main, render_report)

NOW = datetime(2026, 12, 26, 23, 0, 0, tzinfo=timezone.utc)


def _rec(date, games=5, finals_mism=0, winner_mism=0, only_espn=0,
         only_br=0, run_id=None, agreement=True):
    run_id = run_id or (date + "T13:33:00Z")
    a = None
    if agreement:
        finals = games * 2
        a = {
            "games_matched": games,
            "games_espn": games + only_espn,
            "games_br": games + only_br,
            "finals_compared": finals,
            "finals_mismatches": [{"game": [date, "X", "Y"], "side": "away",
                                   "espn_pts": 1, "br_pts": 2}] * finals_mism,
            "winner_compared": games,
            "winner_mismatches": [{"game": [date, "X", "Y"]}] * winner_mism,
            "games_only_in_espn": [[date, "A", "B"]] * only_espn,
            "games_only_in_br": [[date, "C", "D"]] * only_br,
        }
    return {"run_id": run_id, "date": date, "espn": {"http_status": 200},
            "br": {"http_status": 200}, "agreement": a}


# ------------------------------------------------------------------ dedupe

def test_dedupe_keeps_last_success_per_date_and_logs_skipped():
    history = [
        _rec("2026-12-25", agreement=False, run_id="2026-12-25T21:35:00Z"),
        _rec("2026-12-25", games=5, run_id="2026-12-25T21:37:00Z"),
        _rec("2026-12-25", games=5, run_id="2026-12-25T21:40:00Z"),
        _rec("2026-12-24", agreement=False),
    ]
    by_date = dedupe_by_date(history)
    assert by_date["2026-12-25"]["run_id"] == "2026-12-25T21:40:00Z"
    assert by_date["2026-12-24"] is None


def test_dedupe_empty_and_malformed():
    assert dedupe_by_date([]) == {}
    assert dedupe_by_date([{"no_date": 1}]) == {}


# ---------------------------------------------------------------- evaluate

def test_empty_history_fails_closed():
    s = evaluate({}, now=NOW)
    assert s["state"] == "TIER-C"
    assert "no successful comparisons" in s["reason"]
    assert s["window"]["games_matched"] == 0
    assert s["window"]["finals_agreement_rate"] is None


def test_small_sample_fails_closed_even_if_perfect():
    history = [_rec("2026-12-2%d" % i) for i in range(3)]  # 15 games
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["state"] == "TIER-C"
    assert "insufficient sample: 15/40" in s["reason"]
    assert s["window"]["finals_agreement_rate"] == 1.0
    assert s["window"]["coverage_rate"] == 1.0


def test_meeting_all_thresholds_passes_measurement():
    dates = ["2026-12-%02d" % d for d in range(1, 10)]  # 9 days x 5 games
    history = [_rec(d) for d in dates]
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["window"]["games_matched"] == 45
    assert s["state"] == "MEASUREMENT-PASS"
    assert "DRAFT" in s["reason"] and "NOT ACTIVATED" not in s["policy"]["policy_status"]
    assert s["policy"]["policy_status"] == "DRAFT-NOT-ACTIVATED"


def test_finals_mismatch_degrades():
    dates = ["2026-12-%02d" % d for d in range(1, 10)]
    history = [_rec(d) for d in dates]
    history[0] = _rec(dates[0], finals_mism=2)  # 88/90 = 0.9778 < 0.995
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["state"] == "TIER-C"
    assert "finals_agreement" in s["reason"]
    assert s["window"]["finals_agreement_rate"] == pytest.approx(88 / 90)


def test_coverage_gap_degrades():
    dates = ["2026-12-%02d" % d for d in range(1, 10)]
    history = [_rec(d, only_espn=1) for d in dates]  # 45/54 = 0.833
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["state"] == "TIER-C"
    assert "coverage" in s["reason"]
    assert s["window"]["coverage_rate"] == pytest.approx(45 / 54)


def test_boundary_rates_pass():
    # 0.995 exactly at 200/201... use 199/200 = 0.995 exactly -> >= passes.
    # Build 40 games with 1 finals mismatch over 80 finals: 79/80 = 0.9875 fails.
    # Boundary pass: 8 days x 5 games = 40 games, 1 mismatch day with 1 final
    # wrong = 79/80 = 0.9875 -> FAIL; two clean days compensate nothing.
    dates = ["2026-12-%02d" % d for d in range(1, 9)]
    history = [_rec(d) for d in dates]
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["checks"]["finals_agreement"] is True
    assert s["checks"]["sample"] is True
    # one mismatch: 79/80 = 0.98750 < 0.995 -> fail
    history[0] = _rec(dates[0], finals_mism=1)
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["checks"]["finals_agreement"] is False


def test_stats_expiry_after_90_days():
    old = (NOW - timedelta(days=91)).strftime("%Y-%m-%dT13:33:00Z")
    history = [_rec("2026-09-01", run_id=old)]
    history += [_rec(d) for d in ["2026-12-%02d" % d for d in range(1, 10)]]
    # The recent days dominate; expiry uses the NEWEST success, so not expired.
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["window"]["stats_expired"] is False
    # Only old evidence -> expired.
    s2 = evaluate(dedupe_by_date([_rec("2026-09-01", run_id=old)]), now=NOW)
    assert s2["window"]["stats_expired"] is True
    assert s2["state"] == "TIER-C"
    assert "expired" in s2["reason"]


def test_skipped_dates_excluded_not_counted():
    history = [_rec("2026-12-2%d" % i, agreement=False) for i in range(5)]
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["window"]["skipped_dates"] == ["2026-12-2%d" % i for i in range(5)]
    assert s["window"]["games_matched"] == 0
    assert s["state"] == "TIER-C"


# ------------------------------------------------------------------ report

def test_render_report_mentions_not_activated_and_fail_closed():
    s = evaluate({}, now=NOW)
    r = render_report(s, None)
    assert "NOT ACTIVATED" in r
    assert "TIER-C" in r
    assert "issue #97" in r


def test_hashed_name_stable_and_windows_safe():
    n1 = hashed_name("tier-b-rolling-monitor", "md", "abc")
    n2 = hashed_name("tier-b-rolling-monitor", "md", "abc")
    n3 = hashed_name("tier-b-rolling-monitor", "md", "abd")
    assert n1 == n2 != n3
    assert n1 == "tier-b-rolling-monitor__%s.md" % (
        __import__("hashlib").sha256(b"abc").hexdigest()[:12])
    for ch in '<>:"/\\|?*':
        assert ch not in n1


# ------------------------------------------------------- end-to-end + IO

def test_load_history_reads_real_evidence(tmp_path):
    root = tmp_path
    hist_dir = root / "sh_9ff923da" / "data" / "agreement"
    hist_dir.mkdir(parents=True)
    doc = {"kind": "live-agreement", "history": [
        _rec("2026-12-25", agreement=False, run_id="2026-12-26T21:35:02Z"),
        _rec("2026-12-25", run_id="2026-12-26T21:40:00Z"),
    ], "last_run": "2026-12-26T21:40:00Z"}
    (hist_dir / "live-agreement__aa11bb52f905.json").write_text(
        __import__("json").dumps(doc))
    history = load_history(root)
    assert len(history) == 2
    s = evaluate(dedupe_by_date(history), now=NOW)
    assert s["window"]["games_matched"] == 5


def test_load_history_missing_file_returns_empty(tmp_path):
    assert load_history(tmp_path) == []


def test_main_writes_and_cleans_snapshots(tmp_path):
    root = tmp_path / "repo"
    (root / "sh_9ff923da" / "data" / "agreement").mkdir(parents=True)
    doc = {"history": [_rec("2026-12-25", run_id="2026-12-26T21:40:00Z")]}
    (root / "sh_9ff923da" / "data" / "agreement"
         / "live-agreement__aa11bb52f905.json").write_text(
             __import__("json").dumps(doc))
    assert main(root) == 0
    reports = list((root / "sh_38396c98" / "report").glob("tier-b-rolling-monitor__*.md"))
    statuses = list((root / "sh_38396c98" / "data" / "monitor").glob("rolling-status__*.json"))
    assert len(reports) == 1 and len(statuses) == 1
    # second run with identical evidence -> same hashed names, no stale copies
    assert main(root) == 0
    assert len(list((root / "sh_38396c98" / "report").glob("tier-b-rolling-monitor__*.md"))) == 1
    # changed evidence -> new snapshot replaces the old (stale removed)
    doc["history"].append(_rec("2026-12-26", run_id="2026-12-27T13:40:00Z"))
    (root / "sh_9ff923da" / "data" / "agreement"
         / "live-agreement__aa11bb52f905.json").write_text(
             __import__("json").dumps(doc))
    assert main(root) == 0
    assert len(list((root / "sh_38396c98" / "report").glob("tier-b-rolling-monitor__*.md"))) == 1


def test_policy_constants_match_prereg_draft():
    assert POLICY["min_finals_agreement"] == 0.995
    assert POLICY["min_winner_agreement"] == 0.99
    assert POLICY["min_coverage"] == 0.95
    assert POLICY["min_sample_games"] == 40
    assert POLICY["stats_expiry_days"] == 90
    assert POLICY["reactivation_streak_days"] == 7


# ------------------------------------------------- determinism (defect #183)

def test_outputs_are_deterministic_for_identical_evidence():
    history = [_rec(d) for d in ["2026-12-%02d" % d for d in range(1, 6)]]
    by_date = dedupe_by_date(history)
    s1 = evaluate(by_date, now=NOW)
    r1 = render_report(s1, HISTORY_GLOB)
    s2 = evaluate(by_date, now=NOW)
    r2 = render_report(s2, HISTORY_GLOB)
    assert r1 == r2
    assert s1 == s2
    assert "generated_at" not in r1
    assert "As of newest evidence" in r1
    # hashed filenames derive from content: identical content -> same name
    assert hashed_name("tier-b-rolling-monitor", "md", r1) == \
        hashed_name("tier-b-rolling-monitor", "md", r2)
