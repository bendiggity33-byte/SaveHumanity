import os

from sh_dcdc714b import evaluate_persistence, uids


def test_duty_cycle_report_numbers():
    r = evaluate_persistence.duty_cycle_report()
    assert r["baseline"]["duty_cycle"] == 0.4167
    assert r["recommended"]["duty_cycle"] == 0.9722
    assert r["recommended"]["window_min"] == 350
    assert len(r["options"]) >= 4
    verdicts = " ".join(o["verdict"] for o in r["options"])
    assert "recommended for hosted Actions" in verdicts
    assert "not recommended" in verdicts  # keepalive hacks rejected


def test_runbook_markdown_covers_issue_39():
    md = evaluate_persistence.runbook_markdown()
    assert "# Persistent WebSocket tracker" in md
    assert "97.2%" in md or "97%" in md
    assert "42%" in md or "41.7%" in md
    assert "6 hours" in md
    assert "integration agent" in md.lower()


def test_write_runbook(tmp_path):
    md, js = evaluate_persistence.write_runbook(str(tmp_path))
    assert os.path.exists(md) and os.path.exists(js)
    assert uids.is_hashed_name(os.path.basename(md))
    assert uids.is_hashed_name(os.path.basename(js))
