#!/usr/bin/env python3
"""Generate SH-05E83428 Markdown reports, JSON research bundle, and split HTML dashboard."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sh_05e83428.dashboard import generate_markdown_reports, generate_split_dashboard  # noqa: E402
from sh_05e83428.deep_analytics import build_research_bundle  # noqa: E402


def main() -> int:
    bundle = build_research_bundle(ROOT)
    bundle_out = ROOT / "data" / "sh_05e83428" / "research_bundle_20261228.json"
    bundle_out.parent.mkdir(parents=True, exist_ok=True)
    bundle_out.write_text(json.dumps(bundle, indent=2, default=str), encoding="utf-8")

    md_paths = generate_markdown_reports(bundle, ROOT / "reports")
    html_paths = generate_split_dashboard(bundle, ROOT / "docs" / "sh_05e83428")
    print(json.dumps({
        "has_live_snapshot": bundle["has_live_snapshot"],
        "bundle_json": str(bundle_out.relative_to(ROOT)),
        "markdown_reports": [str(p.relative_to(ROOT)) for p in md_paths],
        "html_pages": [str(p.relative_to(ROOT)) for p in html_paths],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
