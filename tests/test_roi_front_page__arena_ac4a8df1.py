"""Tests for savehumanity/roi_front_page.py (session arena/ac4a8df1-savehumanity).

The front page must be a faithful, deterministic view of the verified ROI payload:

* rendering is a pure function (two runs are byte-identical);
* every headline number on the page equals the payload value it claims to show;
* the ranking never lets a small, lucky group outrank a sample-backed group;
* the README splice is idempotent and puts the tables directly under the title;
* the committed pages are not stale (``--check`` passes).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from savehumanity import roi_front_page as fp

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ROOT / "data" / "roi" / "signal_roi_latest.json"


@pytest.fixture(scope="module")
def payload() -> dict:
    return json.loads(PAYLOAD.read_text(encoding="utf-8"))


def test_build_is_deterministic(payload):
    assert fp.build(payload) == fp.build(json.loads(PAYLOAD.read_text(encoding="utf-8")))


def test_headline_numbers_match_payload(payload):
    page = fp.build(payload)
    t = payload["totals"]
    assert f"**{t['resolved']} settled signals**" in page
    assert f"ROI **{fp._pct(t['roi'])}**" in page
    assert f"net P&L **{fp._usd(t['pnl_usd'])}**" in page
    assert f"**{t['pending']}** signals" in page
    assert f"**{t['excluded_synthetic']}**" in page
    assert f"{t['signals_total']}** stored signals" in page


def test_strategy_rows_match_payload(payload):
    page = fp.build(payload)
    for s in payload["rankings"]["strategies"]:
        row = f"| {s['rank']} | `{s['group']}` | {s['n']} | {s['wins']}/{s['losses']} |"
        assert row in page, s["group"]
        assert fp._pct(s["roi"]) in page


def test_top_signal_matches_payload(payload):
    top = payload["rankings"]["signals"][0]
    page = fp.build(payload)
    assert f"| 1 | #{top['signal_id']} | `{top['ticker']}`" in page
    assert fp._pct(top["roi"]) in page


def test_front_page_has_no_timestamp_drift(payload):
    # the page must not embed "now" — only the payload's own generated_at
    page = fp.build(payload)
    assert payload["generated_at"] in page
    assert "generated `" + payload["generated_at"] + "`" in page


def test_tier_ordering_small_lucky_group_cannot_outrank():
    rows = [
        {"group": "big-negative", "n": 40, "roi": -0.05, "wins": 0, "losses": 0},
        {"group": "tiny-lucky", "n": 3, "roi": 9.0, "wins": 0, "losses": 0},
        {"group": "mid", "n": 12, "roi": 0.10, "wins": 0, "losses": 0},
    ]
    order = fp._roi_order(rows)
    assert order["big-negative"] == 1          # sample-backed beats lucky tiny group
    assert order["mid"] == 2                   # directional tier next
    assert order["tiny-lucky"] == 3            # no-evidence tier last


def test_tier_boundaries():
    assert fp._tier(30) == 0 and fp._tier(29) == 1
    assert fp._tier(10) == 1 and fp._tier(9) == 2


def test_readme_splice_is_idempotent_and_under_title():
    readme = "# Title\n\nold body\n"
    block = fp.readme_block("# T\n\n## 1. Bottom line\n\nx\n")
    once = fp.splice_readme(readme, block)
    twice = fp.splice_readme(once, block)
    assert once == twice
    lines = once.splitlines()
    assert lines[0] == "# Title"
    assert fp.START in once and fp.END in once
    assert once.index(fp.START) < once.index("old body")
    assert "# T" not in once.splitlines()[2:]  # page H1 dropped inside the block


def test_readme_splice_replaces_existing_block():
    block_a = fp.readme_block("# A\n\n## one\n")
    block_b = fp.readme_block("# B\n\n## two\n")
    base = "# Title\n\nbody\n"
    out = fp.splice_readme(fp.splice_readme(base, block_a), block_b)
    assert "## two" in out and "## one" not in out
    assert out.count(fp.START) == 1


def test_committed_pages_are_current():
    # Guards against hand-edits and against a payload refresh that forgot to regenerate the pages.
    assert fp.main(["--check"]) == 0


def test_no_credentials_or_order_paths_in_page(payload):
    page = fp.build(payload).lower()
    for bad in ("private_key", "api_key", "kalshi_key_id", "place_order", "-----begin"):
        assert bad not in page
