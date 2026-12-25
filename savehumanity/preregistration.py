# file-uid: 251652596d346c54 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Strategy pre-registration: freeze signal, thresholds, universe and the exact
settlement rule BEFORE the first bet. Files are immutable — changing a frozen
pre-registration is refused; a changed strategy needs a new versioned file.
"""
from __future__ import annotations

import json
from pathlib import Path

from .utils import canonical_json, now_iso, sha256_hex, uid_for_content

REQUIRED_FIELDS = ("strategy_id", "version", "hypothesis", "signal", "thresholds",
                   "universe", "settlement_rule", "validation_gates", "sizing_rule")


def freeze(strategy: dict, directory: str | Path, frozen_at: str | None = None) -> Path:
    missing = [f for f in REQUIRED_FIELDS if f not in strategy]
    if missing:
        raise ValueError(f"Pre-registration missing required fields: {missing}")
    # Idempotent: if this exact strategy version is already frozen, return the
    # existing file (preserving its original frozen_at) instead of minting a
    # duplicate. Changed content under the same version is refused.
    want_hash = sha256_hex(canonical_json({k: strategy[k] for k in REQUIRED_FIELDS}))
    directory = Path(directory)
    if directory.exists():
        for existing in sorted(directory.glob(f"{strategy['strategy_id']}.v{strategy['version']}.*.json")):
            try:
                rec = json.loads(existing.read_text(encoding="utf-8"))
            except Exception:
                continue
            if rec.get("pre_registration_hash") == want_hash:
                return existing
            raise RuntimeError(
                f"Strategy {strategy['strategy_id']} v{strategy['version']} content changed after "
                f"freezing ({existing}). Bump the version for any change; frozen files are immutable.")
    record = dict(strategy)
    record["frozen_at"] = frozen_at or now_iso()
    record["pre_registration_hash"] = sha256_hex(canonical_json(
        {k: record[k] for k in REQUIRED_FIELDS}))
    content = json.dumps(record, indent=2, sort_keys=True) + "\n"
    uid = uid_for_content(content)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    name = f"{record['strategy_id']}.v{record['version']}.{uid}.json"
    path = directory / name
    if path.exists() and path.read_text(encoding="utf-8") != content:
        raise RuntimeError(f"Refusing to overwrite frozen pre-registration: {path}")
    if not path.exists():
        path.write_text(content, encoding="utf-8")
    return path


def load_registered(directory: str | Path) -> list[dict]:
    out = []
    for p in sorted(Path(directory).glob("*.json")):
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
            expect = sha256_hex(canonical_json({k: rec[k] for k in REQUIRED_FIELDS}))
            rec["_file"] = str(p)
            rec["_hash_valid"] = expect == rec.get("pre_registration_hash")
            out.append(rec)
        except Exception as e:  # keep going; surface in report
            out.append({"strategy_id": p.name, "_hash_valid": False, "_error": str(e)})
    return out
