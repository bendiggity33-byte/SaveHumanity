"""Unit tests for sh_6ba32357 dual-surface HTML dashboard."""
from __future__ import annotations

from scripts.sh_6ba32357__build_dashboard import OUT_HTML


def test_dashboard_surfaces_present_and_split() -> None:
    assert OUT_HTML.exists()
    content = OUT_HTML.read_text(encoding="utf-8")
    assert 'id="projection-surface"' in content
    assert 'id="bet-surface"' in content
    assert "0 broken links" in content
    assert "Flagged for Review" in content
    assert "Single-Gate Ablation" in content
    assert "Every Demo Trade Reasoning Table" in content
