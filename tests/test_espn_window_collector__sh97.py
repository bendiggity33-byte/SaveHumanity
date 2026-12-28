"""Offline tests for the sh97 ESPN window helper (no network)."""
import pytest

from savehumanity import collectors


def _fake_factory(fail_days=(), dup_id=None):
    calls = []

    def fake(sport, day):
        calls.append((sport, day))
        prov = {"source_url": f"https://site.api.espn.com/x?dates={day}", "error": None}
        if day in fail_days:
            prov["error"] = "HTTPError: 400"
            return None, prov
        events = [{"id": f"{day}01", "date": day}]
        if dup_id:
            events.append({"id": dup_id})
        return {"events": events}, prov

    return fake, calls


def test_range_is_expanded_to_single_day_requests(monkeypatch):
    fake, calls = _fake_factory()
    monkeypatch.setattr(collectors, "espn_scoreboard", fake)
    out = collectors.espn_scoreboard_window("NBA", "20261218", "20261220")
    assert [c[1] for c in calls] == ["20261218", "20261219", "20261220"]
    assert all("-" not in c[1] for c in calls)  # never the rejected range form
    assert out["requested_days"] == 3 and out["truncated"] is False
    assert len(out["events"]) == 3 and out["errors"] == []


def test_one_failing_day_does_not_discard_the_others(monkeypatch):
    fake, _ = _fake_factory(fail_days={"20261219"})
    monkeypatch.setattr(collectors, "espn_scoreboard", fake)
    out = collectors.espn_scoreboard_window("NFL", "20261218", "20261220")
    ok_days = [d["date"] for d in out["days"] if d["ok"]]
    assert ok_days == ["20261218", "20261220"]
    assert len(out["errors"]) == 1 and out["errors"][0].startswith("20261219")
    failed = [d for d in out["days"] if not d["ok"]][0]
    assert failed["provenance"]["error"] == "HTTPError: 400" and failed["data"] is None


def test_events_are_deduplicated_by_id(monkeypatch):
    fake, _ = _fake_factory(dup_id="SHARED")
    monkeypatch.setattr(collectors, "espn_scoreboard", fake)
    out = collectors.espn_scoreboard_window("NBA", "20261218", "20261219")
    ids = [e["id"] for e in out["events"]]
    assert ids.count("SHARED") == 1 and len(ids) == 3


def test_window_is_capped_and_flagged(monkeypatch):
    fake, calls = _fake_factory()
    monkeypatch.setattr(collectors, "espn_scoreboard", fake)
    out = collectors.espn_scoreboard_window("NBA", "20260101", "20261231", max_days=5)
    assert len(calls) == 5 and out["truncated"] is True and out["requested_days"] == 5


def test_reversed_window_is_rejected():
    with pytest.raises(ValueError):
        collectors.espn_scoreboard_window("NBA", "20261220", "20261218")


def test_probe_sources_script_no_longer_uses_range_form():
    from pathlib import Path
    text = (Path(collectors.__file__).resolve().parents[1] / "scripts"
            / "hcd93882162b__probe_sources.py").read_text()
    assert "20261218-20261225" not in text
