"""Tests for the README front-page ROI tables (savehumanity.roi_front_page)."""
import json
from pathlib import Path

from savehumanity import roi_front_page as fp

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ROOT / "data" / "roi_rankings__sh6cae3694.json"


def _payload():
    return json.loads(PAYLOAD.read_text(encoding="utf-8"))


def test_block_has_all_sections_and_no_unescaped_pipe_in_config_cells():
    block = fp.render_block(_payload())
    for heading in ("### 1. Which ROI?", "### 2. Best strategies",
                    "### 3. Validation gates", "### 4. Performance by category",
                    "### 5. Top 10 individual signals"):
        assert heading in block
    for line in block.splitlines():
        if line.startswith("| 1 | `k"):
            assert "\\|" in line


def test_splice_inserts_once_and_is_idempotent():
    readme = "# Title\n\nbody text\n"
    once = fp.splice(readme, "BLOCK")
    assert once.count(fp.START) == 1 and once.count(fp.END) == 1
    assert once.startswith("# Title")
    twice = fp.splice(once, "BLOCK")
    assert twice == once


def test_splice_replaces_existing_block():
    readme = f"# T\n{fp.START}\nold\n{fp.END}\nrest\n"
    out = fp.splice(readme, "NEW")
    assert "old" not in out and "NEW" in out and out.endswith("rest\n")


def test_committed_readme_matches_payload():
    # Drift gate: README tables must equal a fresh render of the committed payload.
    _, unchanged = fp.build(PAYLOAD, ROOT / "README.md", write=False)
    assert unchanged, "README ROI tables stale: run python3 -m savehumanity.roi_front_page"
