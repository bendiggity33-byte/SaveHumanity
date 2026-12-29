"""Read-only Kalshi DEMO authentication check. Never places an order.

Exit codes: 0 = authenticated (or secrets absent → skipped), 1 = auth error.
"""
from __future__ import annotations
import json, sys


def main() -> int:
    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient

    strict = "--strict" in sys.argv
    s = Settings.from_env()
    if not s.has_credentials:
        print(json.dumps({"status": "skipped",
                          "detail": "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not configured",
                          "demo_only": True}, indent=2))
        if strict:
            print("::error::demo credentials are not configured as repository secrets",
                  file=sys.stderr)
            return 2
        return 0
    # separate log file: the full pipeline owns data/connection-log.jsonl, and
    # two writers to one append-only log caused rebase conflicts in CI.
    c = KalshiDemoClient(s, log_path="data/sh-arena8804f45e-auth-check-log.jsonl")
    r = c.auth_check()                      # GET /portfolio/balance only
    out = {"status": r.status, "endpoint": r.endpoint, "detail": r.detail,
           "base": s.demo_base_url, "read_base": getattr(c, "read_base", None),
           "demo_only": True,
           "key_id_fingerprint": (s.kalshi_key_id[:4] + "…" +
                                  str(len(s.kalshi_key_id)) + " chars")
           if s.kalshi_key_id else "absent"}
    print(json.dumps(out, indent=2))
    # publish a sanitized result so CI failures are diagnosable without logs
    from pathlib import Path
    p = Path("data/sh-arena8804f45e-auth-check-result.json")
    p.parent.mkdir(parents=True, exist_ok=True)
    import datetime as _dt
    out["checked_at"] = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()
    p.write_text(json.dumps(out, indent=2))
    if r.status == "ok":
        print("AUTH OK — demo exchange reachable and signature accepted (read-only).")
        return 0
    if r.status == "unavailable":
        print("AUTH UNAVAILABLE — network blocked from this runner; logged, continuing.",
              file=sys.stderr)
        return 0
    print("AUTH ERROR — check key id, key type (Ed25519) and clock skew.",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
