"""Rename manifest (logical: rename_manifest.py).

Every substantive file carries prefix `sh8b3f2a9c_<hash8>_` where hash8 =
sha256(logical_path)[:8]. The project prefix makes collision with parallel
projects nearly impossible; the per-path hash makes same-named files in
different folders distinct. Windows-safe: [a-z0-9_], no reserved names,
lengths << 255. Documented exceptions (platform-required names):
README.md, SUPREME_MASTER_RESEARCH_LINKS.md, .gitignore, docs/index.html
(GitHub Pages entrypoint copy). Workflow files keep the hashed prefix —
GitHub Actions runs any *.yml in .github/workflows/.
Run: python3 thisfile  -> prints manifest + violations.
"""
from __future__ import annotations
import hashlib
from pathlib import Path

PROJECT_PREFIX = "sh8b3f2a9c"
EXCEPTIONS = {"README.md", "SUPREME_MASTER_RESEARCH_LINKS.md", ".gitignore", "docs/index.html"}
LOGICAL = [
    "system/config.py", "system/kalshi_client.py", "system/data_collectors.py",
    "system/estimators.py", "system/simulation.py", "system/validation.py",
    "system/strategies.py", "system/trading_engine.py", "system/reporting.py",
    "system/dashboard.py", "system/main.py", "system/ledger.py",
    "system/rename_manifest.py", "system/arena_coordinates.json",
    "system/bundled_snapshot.json", "tests/test_system.py",
    "docs/TRADE_ANALYSIS_STRATEGY_RESEARCH.md", "docs/LIMITATIONS_AND_REVIEW_LOG.md",
    "docs/HYPOTHESIS_AND_SCIENTIFIC_METHOD.md", "docs/SUGGESTIONS_AND_CHANGES.md",
    "docs/WEATHER_MARKET_RESEARCH.md", "docs/TIME_PRICE_RELATIONSHIP.md",
    "docs/DAILY_PARLAYS.md", "docs/RANKINGS.md", "docs/OPEN_QUESTIONS.md",
    "dashboard/index.html", "dashboard/data.json", "docs/DAILY_SLATE_REPORT.md",
    ".github/workflows/kalshi-auth-check.yml", ".github/workflows/daily-research.yml",
    ".github/workflows/live-tracker.yml", ".github/workflows/pages.yml",
    ".github/workflows/settle-and-report.yml", ".github/workflows/ci-tests.yml",
    "system/kalshi_ws.py",
    "data/trades.jsonl", "data/candidates.jsonl", "data/ledger_chain.jsonl",
    "data/time_price.jsonl", "data/results_history.jsonl", "data/tracker_state.json",
    "data/resolutions.jsonl", "data/portfolio_snapshots.jsonl",
    "data/weather_forecasts.jsonl", "data/weather_observations.jsonl",
]

def hashed_name(logical_path: str) -> str:
    h = hashlib.sha256(logical_path.encode()).hexdigest()[:8]
    d, _, f = logical_path.rpartition("/")
    name = f"{PROJECT_PREFIX}_{h}_{f}"
    return f"{d}/{name}" if d else name

def manifest(root: Path) -> dict:
    root = Path(root)
    entries = [{"logical": p, "actual": hashed_name(p),
                "exists": (root / hashed_name(p)).exists()} for p in LOGICAL]
    violations = []
    for f in root.rglob("*"):
        if f.is_file() and ".git" not in f.parts and "__pycache__" not in f.parts:
            rel = str(f.relative_to(root))
            if rel in EXCEPTIONS or rel.startswith("registry/"):
                continue
            if not f.name.startswith(PROJECT_PREFIX + "_"):
                violations.append(rel)
    return {"entries": entries, "naming_violations": violations,
            "exceptions": sorted(EXCEPTIONS)}

if __name__ == "__main__":
    import json, sys
    root = Path(__file__).resolve().parents[1]
    m = manifest(root)
    # registry files are generated with the same scheme (hash of logical filename)
    print(json.dumps(m, indent=2))
    sys.exit(1 if m["naming_violations"] else 0)
