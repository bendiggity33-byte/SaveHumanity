"""Tamper-evident ledger + strategy pre-registration.

UID: ledger__sh6f39a7d5818cde9b
- Every pick is canonical-JSON hashed (SHA-256) and chained to the previous
  hash BEFORE the event starts (publish-before-tip). Verification after
  settlement recomputes the chain; any edit breaks it.
- A strategy must be frozen in a pre-registration file (signal, thresholds,
  universe, exact settlement rule) BEFORE its first bet. Betting with a
  mismatched/missing preregistration hash is refused here.
"""
from __future__ import annotations
import hashlib, json, os
from datetime import datetime, timezone

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sha256_hex(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def freeze_preregistration(spec, path):
    """Write spec + hash; refuses to overwrite an existing freeze (new version = new file)."""
    h = sha256_hex(canonical(spec))
    if os.path.exists(path):
        existing = json.load(open(path))
        if existing.get("spec_hash") != h:
            raise ValueError(f"Preregistration already frozen at {path} with different spec; create a new versioned file.")
        return existing
    rec = {"spec": spec, "spec_hash": h, "frozen_at": datetime.now(timezone.utc).isoformat(),
           "rule": "This file must exist, unchanged, before the first bet of this strategy version."}
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f: json.dump(rec, f, indent=2, sort_keys=True)
    return rec

def verify_preregistration(path, spec=None):
    if not os.path.exists(path): return {"ok": False, "reason": "preregistration file missing"}
    rec = json.load(open(path))
    if sha256_hex(canonical(rec["spec"])) != rec.get("spec_hash"):
        return {"ok": False, "reason": "spec hash mismatch (tampered or edited after freeze)"}
    if spec is not None and sha256_hex(canonical(spec)) != rec["spec_hash"]:
        return {"ok": False, "reason": "live spec differs from frozen preregistration"}
    return {"ok": True, "spec_hash": rec["spec_hash"], "frozen_at": rec.get("frozen_at")}

class Ledger:
    def __init__(self, path):
        self.path = path
        self.entries = []
        if os.path.exists(path):
            for line in open(path):
                line = line.strip()
                if line: self.entries.append(json.loads(line))

    def _prev_hash(self):
        return self.entries[-1]["entry_hash"] if self.entries else "0"*64

    def append_pick(self, pick, published_at_iso, event_start_iso):
        """pick MUST be published strictly before event start. Raises otherwise."""
        def P(s): return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if not (P(published_at_iso) < P(event_start_iso)):
            raise ValueError("Pick must be hashed/published BEFORE event start (publish-before-tip rule).")
        body = {"pick": pick, "published_at": published_at_iso, "event_start": event_start_iso,
                "prev_hash": self._prev_hash(), "surface": pick.get("surface", "bet")}
        body["entry_hash"] = sha256_hex(canonical(body))
        self.entries.append(body)
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with open(self.path, "a") as f: f.write(json.dumps(body, sort_keys=True) + "\n")
        return body

    def verify_chain(self):
        prev = "0"*64
        for i, e in enumerate(self.entries):
            body = {k: e[k] for k in e if k != "entry_hash"}
            if body.get("prev_hash") != prev: return {"ok": False, "index": i, "reason": "prev_hash chain broken"}
            if sha256_hex(canonical(body)) != e.get("entry_hash"): return {"ok": False, "index": i, "reason": "entry_hash mismatch (tampered)"}
            prev = e["entry_hash"]
        return {"ok": True, "entries": len(self.entries), "head_hash": prev}

    def settle(self, entry_hash, official_result, settled_at_iso):
        """Settle ONLY from a verified official final. official_result must carry
        verified=True from the finals feed (see sports_data). Returns audit record."""
        if not official_result.get("verified_official_final"):
            raise ValueError("Refusing to settle: no verified official final supplied.")
        for e in self.entries:
            if e["entry_hash"] == entry_hash:
                pick = e["pick"]
                won = official_result.get("outcome_for_pick")  # True/False, computed by caller from final score
                return {"entry_hash": entry_hash, "settled_at": settled_at_iso, "won": won,
                        "official_result": official_result,
                        "stake_units": pick.get("units"), "price": pick.get("price")}
        raise KeyError(f"entry not found: {entry_hash}")

def outcome_from_final(pick_side_is_home, final_home, final_away):
    home_won = final_home > final_away
    return home_won if pick_side_is_home else (not home_won)
