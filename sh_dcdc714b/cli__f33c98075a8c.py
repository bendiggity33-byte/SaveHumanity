"""cli — command interface for the persistent WS tracker pack."""
from __future__ import annotations

import argparse
import asyncio
import glob
import json
import os
import sys

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_DIR_DEFAULT = os.path.join(PKG_DIR, "data", "ws-state")
DATA_DIR = os.path.join(PKG_DIR, "data")


def _resolve_tickers(args) -> list[str]:
    tickers: list[str] = []
    if args.tickers:
        tickers = [t.strip() for t in args.tickers.split(",") if t.strip()]
    elif args.tickers_file:
        for pattern in ([args.tickers_file]
                        if "*" in args.tickers_file
                        else [args.tickers_file]):
            for path in sorted(glob.glob(pattern)):
                with open(path, encoding="utf-8") as fh:
                    tickers += [ln.strip() for ln in fh
                                if ln.strip() and not ln.startswith("#")]
    elif os.environ.get("KALSHI_TRACK_TICKERS"):
        tickers = [t.strip() for t in
                   os.environ["KALSHI_TRACK_TICKERS"].split(",")
                   if t.strip()]
    return tickers


def _demo_headers() -> dict | None:
    from . import ws_client
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    if key_id and pem:
        try:
            headers = ws_client.build_headers(key_id, pem, strict=True)
        except Exception as exc:
            # Never turn a bad supplied credential into an unauthenticated
            # request.  Do not include the exception text: PEM parsers can
            # include fragments of the supplied secret in some versions.
            raise RuntimeError(
                f"demo credential signing failed ({type(exc).__name__}); "
                "unauthenticated fallback disabled") from exc
        if headers:
            return headers
        raise RuntimeError("demo credential signing returned no headers")
    print(json.dumps({"warning": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY "
                                 "absent — attempting unauthenticated "
                                 "WS handshake (may be rejected; "
                                 "failures will be recorded)"}))
    return None


def _cmd_run(args) -> int:
    from . import daemon, state_store, ws_client
    tickers = _resolve_tickers(args)
    headers = None
    try:
        if args.url is None or "kalshi" in (args.url or ""):
            headers = _demo_headers()
    except RuntimeError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2
    store = state_store.TickStore(args.state_dir,
                                  keep_days=args.keep_days)
    budget = args.budget_minutes * 60

    async def _go():
        return await daemon.run_tracker(
            args.url, tickers, budget, store, headers=headers,
            max_failures=args.max_failures,
            log=lambda m: print(m, file=sys.stderr))

    totals = asyncio.run(_go())
    record = daemon.write_limitation_record(args.state_dir, totals)
    day = store.day_summary()
    print(json.dumps({
        "run_record": record,
        "segments": totals["attempts"],
        "connects": totals["connects"],
        "events": totals["events"],
        "new_rows": totals["new_rows"],
        "deduped": totals.get("deduped", 0),
        "elapsed_s": totals["elapsed_s"],
        "stopped_early": totals.get("stopped_early"),
        "day_summary": day,
    }, indent=1))
    return 0


def _cmd_serve_mock(args) -> int:
    from . import mock_ws_server
    tickers = _resolve_tickers(args) or ["KXDMOCK-A", "KXDMOCK-B"]

    async def _go():
        ex, url, task, server = await mock_ws_server.serve_mock(
            tickers, port=args.port,
            interval=args.interval,
            flaky_after=args.flaky_after)
        print(json.dumps({"listening": url, "tickers": tickers}))
        try:
            await asyncio.sleep(args.minutes * 60)
        finally:
            ex.stop()
            task.cancel()
            server.close()
        return 0

    return asyncio.run(_go())


def _cmd_self_test(args) -> int:
    """End-to-end daemon test against the in-process mock exchange."""
    from . import daemon, mock_ws_server, state_store
    import tempfile

    async def _go():
        ex, url, task, server = await mock_ws_server.serve_mock(
            ["KXDTEST-AAA", "KXDTEST-BBB"], interval=0.05,
            flaky_after=args.flaky_after)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                store = state_store.TickStore(tmp, today="20261225")
                totals = await daemon.run_tracker(
                    url, ["KXDTEST-AAA", "KXDTEST-BBB"],
                    args.budget_seconds, store,
                    max_failures=6, min_backoff=0.05, max_backoff=0.4,
                    heartbeat_timeout=1.0, log=lambda m: None)
                summary = store.day_summary()
                rows_on_disk = summary["rows"]
                ticks_path = store.ticks_path()
                raw_rows = 0
                if os.path.exists(store.raw_path()):
                    with open(store.raw_path(), encoding="utf-8") as fh:
                        raw_rows = sum(1 for _ in fh)
                return totals, summary, rows_on_disk, raw_rows, ex, tmp, ticks_path
        finally:
            ex.stop()
            task.cancel()
            server.close()

    totals, summary, rows_on_disk, raw_rows, ex, tmp, ticks_path = \
        asyncio.run(_go())
    ok = (totals["new_rows"] >= 5
          and rows_on_disk == totals["new_rows"]
          and totals["elapsed_s"] >= args.budget_seconds - 1.5
          and totals["attempts"] >= 1)
    if args.flaky_after:
        ok = ok and totals["attempts"] >= 2 and ex.disconnects >= 1
    print(json.dumps({
        "self_test": "PASS" if ok else "FAIL",
        "attempts": totals["attempts"],
        "connects": totals["connects"],
        "new_rows": totals["new_rows"],
        "rows_on_disk": rows_on_disk,
        "raw_sample_rows": raw_rows,
        "deduped": totals.get("deduped", 0),
        "elapsed_s": totals["elapsed_s"],
        "mock_disconnects": ex.disconnects,
        "day_summary": summary,
        "state_dir_kept": tmp if ok else None,
        "ticks_file": ticks_path,
    }, indent=1))
    return 0 if ok else 1


def _cmd_stats(args) -> int:
    from . import state_store
    store = state_store.TickStore(args.state_dir, dedup=False)
    days = sorted(set(glob.glob(os.path.join(
        args.state_dir, "ticks-*.jsonl"))))
    out = {"state_dir": args.state_dir, "days": []}
    for path in days:
        day = os.path.basename(path).split("__")[0].removeprefix("ticks-")
        store.today = day
        out["days"].append(store.day_summary(day))
    out["totals"] = {d["day"]: d["rows"] for d in out["days"]}
    print(json.dumps(out, indent=1))
    return 0


def _cmd_runbook(args) -> int:
    from . import evaluate_persistence
    md, js = evaluate_persistence.write_runbook(args.out_dir)
    print(json.dumps({"runbook_md": md, "runbook_json": js}))
    return 0


def _cmd_verify(args) -> int:
    from . import uids
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    repo_dir = os.path.abspath(os.path.join(pkg_dir, ".."))
    ok, tree = uids.verify_tree(pkg_dir)
    root_doc = os.path.join(repo_dir,
                            "SUPREME_MASTER_RESEARCH_LINKS_dcdc714b.md")
    print(json.dumps({
        "uid_tree_pack": tree,
        "root_master_links_doc": os.path.exists(root_doc),
    }, indent=1))
    return 0 if ok and os.path.exists(root_doc) else 1


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(
        prog="sh_dcdc714b",
        description="persistent WebSocket tracker (Kalshi demo, 24/7 design)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser("run", help="run the tracker daemon")
    pr.add_argument("--url", default=None,
                    help="WS url (default: rotate Kalshi demo endpoints)")
    pr.add_argument("--tickers", default=None,
                    help="comma-separated market tickers")
    pr.add_argument("--tickers-file", default=None,
                    help="file/glob with tickers, one per line")
    pr.add_argument("--budget-minutes", type=float, default=350.0,
                    help="wall-clock budget (Actions: keep <= 355)")
    pr.add_argument("--state-dir", default=STATE_DIR_DEFAULT)
    pr.add_argument("--keep-days", type=int, default=7)
    pr.add_argument("--max-failures", type=int, default=8)
    pr.set_defaults(fn=_cmd_run)

    pm = sub.add_parser("serve-mock", help="serve a mock exchange (testing)")
    pm.add_argument("--port", type=int, default=8765)
    pm.add_argument("--tickers", default=None)
    pm.add_argument("--interval", type=float, default=0.2)
    pm.add_argument("--flaky-after", type=int, default=None)
    pm.add_argument("--minutes", type=float, default=10.0)
    pm.set_defaults(fn=_cmd_serve_mock)

    ps = sub.add_parser("self-test",
                        help="E2E daemon test against in-process mock")
    ps.add_argument("--budget-seconds", type=float, default=3.0)
    ps.add_argument("--flaky-after", type=int, default=None)
    ps.set_defaults(fn=_cmd_self_test)

    pst = sub.add_parser("stats", help="summarize recorded state")
    pst.add_argument("--state-dir", default=STATE_DIR_DEFAULT)
    pst.set_defaults(fn=_cmd_stats)

    pb = sub.add_parser("runbook",
                        help="write the persistence evaluation runbook")
    pb.add_argument("--out-dir", default=DATA_DIR)
    pb.set_defaults(fn=_cmd_runbook)

    pv = sub.add_parser("verify", help="verify uid naming tree")
    pv.set_defaults(fn=_cmd_verify)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
