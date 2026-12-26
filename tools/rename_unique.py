"""Rename project files to content-addressed unique identifiers.

Every file gets a name of the form ``<stem>__<22-char-id>.<ext>`` where the id
is derived from SHA-256 over the file content plus a project scope tag. This
makes collisions with parallel projects "nearly impossible" while keeping the
filename fully Windows-safe (Crockford base32: 0-9 A-H J-K M-N P-T V-Z) and
downloadable/accessible on Windows.

The tool is idempotent: files already carrying an id in their stem are skipped,
so re-running is safe. A manifest of the mapping is written for auditability.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.unique_names import slug_for_file, unique_name, content_id, safe_stem  # noqa: E402

# Deliverable / research files get content-addressed unique names.
# Operational state (data/db, data/cache) is path-keyed by the code
# (ledger/DB by fixed path, cache by content hash) and therefore keeps stable
# names so the pipeline stays functional; it is not a collision risk because
# it is regenerated and not shared as a deliverable.
TARGET_DIRS = [
    "reports",
    "data/raw",
]

# files excluded from renaming (must stay at a known path for the pipeline)
# raw snapshots that code reads by fixed path (renaming would break them)
PATH_KEYED = {
    "data/raw/kalshi_kxhighny_26dec25.json",
    "data/raw/nws_okx_34_45_forecast.json",
    "data/raw/noaa_central_park_dec_max_normals.json",
    "data/raw/knyc_observations_2026-12-25.json",
    "data/raw/kalshi_kxhighny_26dec25_settled.json",
    "data/raw/nws_cli_clinyc_2026-12-25.json",
    "data/raw/kalshi_kxhighny_26dec26_quotes.json",
    "data/raw/nws_okx_34_45_forecast_2026-12-26.json",
    "data/raw/knyc_observations_2026-12-26.json",
}

EXCLUDE = {
    "README.md",
    "src/pipeline.py",
    "src/dashboard.py",
    "src/reporting.py",
    "src/ledger.py",
    "src/collectors.py",
    "src/strategy.py",
    "src/simulator.py",
    "src/estimators.py",
    "src/gates.py",
    "src/executor.py",
    "src/kalshi_client.py",
    "src/fetch_transport.py",
    "src/sources.py",
    "src/unique_names.py",
    "tools/seed_cache.py",
    "tools/rename_unique.py",
    ".github/workflows/research-pipeline.yml",
    "data/rename_manifest.json",
}


def is_already_unique(stem: str) -> bool:
    return "__" in stem


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", default="savehumanity")
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args()
    root = Path(args.root)
    manifest: dict[str, str] = {}
    prev = root / "data" / "rename_manifest.json"
    if prev.exists():
        try:
            manifest = dict(json.loads(prev.read_text(encoding="utf-8")))  # merge history
        except ValueError:
            manifest = {}

    for rel in TARGET_DIRS:
        d = root / rel
        if not d.exists():
            continue
        for p in sorted(d.rglob("*")):
            if not p.is_file():
                continue
            relpath = p.relative_to(root).as_posix()
            if relpath in EXCLUDE or relpath in PATH_KEYED:
                continue
            if is_already_unique(p.stem):
                continue
            new = slug_for_file(p, scope=args.scope)
            manifest[relpath] = new.name
            print(f"{relpath}  ->  {new.name}")

    out = root / "data" / "rename_manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nrenamed {len(manifest)} files; manifest -> {out}")


if __name__ == "__main__":
    main()
