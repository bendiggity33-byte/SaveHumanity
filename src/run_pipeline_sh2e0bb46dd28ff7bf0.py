"""CLI entry point.

  python3 src/run_pipeline_sh2....py                 # full cycle (demo-safe)
  python3 src/run_pipeline_sh2....py --dry-run        # never places orders
  python3 src/run_pipeline_sh2....py --auth-check-only  # read-only Kalshi demo auth check
  python3 src/run_pipeline_sh2....py --ws-collect 20  # 20s demo WebSocket ticker capture

Exit codes: 0 = cycle completed (individual feed failures are logged, not
fatal); 2 = auth-check requested but credentials/signature failed.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import core_config_sh2f3f3f38fcdcc938f as C
import core_engine_sh2869bdc8f33819f97 as ENG
import core_kalshi_client_sh23ae7446bbc5be1f4 as KAL


def auth_check() -> int:
    print("Kalshi DEMO read-only authentication check")
    print(f"key_id present: {bool(C.kalshi_key_id())} | private key present: {bool(C.kalshi_private_key_pem())}")
    if not C.kalshi_key_id() or not C.kalshi_private_key_pem():
        print("RESULT: BLOCKED - set GitHub Actions secrets KALSHI_KEY_ID and KALSHI_PRIVATE_KEY "
              "(demo account, Ed25519). Logged as a limitation; other work continues.")
        return 2
    last_err = None
    for base in C.KALSHI_DEMO_BASES:
        candidate = None
        try:
            candidate = KAL.KalshiDemoClient(base)
            res = candidate.auth_check()
            # ``base`` is only the legacy write anchor used to construct the
            # client; GET authentication actually uses ``candidate.read_base``.
            print(f"RESULT: AUTHENTICATED via {candidate.read_base} "
                  f"(mutation host {candidate.base}): {json.dumps(res, default=str)[:800]}")
            return 0
        except Exception as ex:
            last_err = ex
            destination = getattr(candidate, "read_base", base)
            print(f"  {destination}: FAILED {ex}")
    print(f"RESULT: FAILED on all demo bases: {last_err}")
    return 2


def main(argv) -> int:
    if "--auth-check-only" in argv:
        return auth_check()
    if "--ws-collect" in argv:
        idx = argv.index("--ws-collect")
        secs = int(argv[idx + 1]) if len(argv) > idx + 1 else 20
        client = KAL.KalshiDemoClient()
        markets = client.list_markets(status="open", limit=5).get("markets", [])
        tickers = [m["ticker"] for m in markets[:5]]
        print(f"collecting demo WS ticks for {tickers} for {secs}s ...")
        ticks = KAL.ws_collect_price(C.KALSHI_WS_DEMO[0], tickers, seconds=secs)
        print(f"received {len(ticks)} messages")
        return 0
    dry = "--dry-run" in argv
    engine = ENG.Engine(dry_run=dry)
    state = engine.run()
    print(f"run {state['run_id']}: projections={len(state['projections'])} "
          f"placed={sum(1 for t in state['trades'] if t.get('status')=='placed')} "
          f"rejected/blocked={state['rejections']} report={state.get('report_file')} "
          f"ledger_verified={state.get('ledger_verified')}")
    for n in state.get("provenance", {}).get("notes", []):
        print(" note:", n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
