# SH-UID:unique_id('sh8c4f2a9e1b7d6c/cli.py')
"""Command-line entry point.

  python -m sh8c4f2a9e1b7d6c.cli auth-check
  python -m sh8c4f2a9e1b7d6c.cli run-cycle [--live-demo]
  python -m sh8c4f2a9e1b7d6c.cli settle
  python -m sh8c4f2a9e1b7d6c.cli manifest

run-cycle: live-ingest attempt (logged, non-fatal) -> sample-slate load
when live feeds are unreachable -> estimators -> gates -> ledger picks
-> Kalshi DEMO orders ONLY with --live-demo after a passing read-only
auth check -> price-time tracker seeding -> weather analysis -> injury
diff -> settlement from official results -> report + dashboard + manifest.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import dashboard as dash
from .config import SystemConfig
from .engine import load_official_results, load_sample_slate, run_cycle, settle_from_official_results
from .ingest import attempt_live_refresh, diff_injury_reports, parse_injury_text
from .kalshi import KalshiDemoClient
from .ledger import Ledger, calibration_weights
from .reports import build_report, gate_ablation_markdown
from .schedule import load_arena_coordinates
from .tracker import append_price_row, detect_jumps, evaluate_exit_review, load_series, summarize_series, time_price_relationship
from .uid import unique_id
from .weather import analyze_weather_series, revision_lag_backtest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STATE = ROOT / "state"
LEDGER_PATH = STATE / "hash-ledger__sh-09207668e4014150.jsonl"
TRADES_PATH = STATE / "trades__sh-171d7d74b2e9da57.jsonl"
PRICE_PATH = STATE / "price-series__sh-98fac96a54f6fae7.jsonl"
REPORT_PATH = ROOT / "reports" / "trade-analysis__sh-fdbf453c83e9351d.md"
GITHUB_REPO = "https://github.com/bendiggity33-byte/SaveHumanity"
BRANCH = "arena/dc1ff319-savehumanity"


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def build_manifest(root: Path = ROOT) -> dict:
    files = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts:
            rel = p.relative_to(root).as_posix()
            files.append({
                "path": rel,
                "sh_uid": unique_id(rel),
                "github_url": f"{GITHUB_REPO}/blob/{BRANCH}/{rel}",
            })
    manifest = {"repo": GITHUB_REPO, "branch": BRANCH, "scheme": "sh8c4f2a9e1b7d6c/uid.py",
                "generated_note": "regenerate: python -m sh8c4f2a9e1b7d6c.cli manifest", "files": files}
    (root / "manifest__sh-59c41c167c0283d3.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def cmd_auth_check(_args) -> int:
    client = KalshiDemoClient()
    result = client.auth_check()
    print(json.dumps(result, indent=2, default=str))
    print(client.ws_subscribe_hint())
    return 0 if result.get("ok") else 2


def cmd_run_cycle(args) -> int:
    cfg = SystemConfig()
    ingest_log: list[dict] = []
    ingest = None
    if not args.offline:
        ingest = attempt_live_refresh(ingest_log)  # never raises; logged
    games, raw = load_sample_slate(DATA / "sample_slate__sh-1a84ae9b292b1d13.json")
    arenas = load_arena_coordinates(DATA / "arena_coordinates__sh-f861e7a081d9186c.csv")
    ledger = Ledger(LEDGER_PATH)
    client = KalshiDemoClient()
    auth = client.auth_check()  # READ-ONLY first, per runbook
    place = bool(args.live_demo and auth.get("ok") and client.configured)
    if place:
        client.dry_run = False
    cycle = run_cycle(games, arenas, ledger, cfg, client=client,
                      trade_log_path=TRADES_PATH, place_demo_orders=place,
                      exec_mode="live" if place else "paper")
    # persist candidate evaluations (rejection log) for ablation research
    evals_path = STATE / "evals__sh-d5ea40513a4d99b7.jsonl"
    evals_path.parent.mkdir(parents=True, exist_ok=True)
    with open(evals_path, "a", encoding="utf-8") as fh:
        for e in cycle.game_evals:
            fh.write(json.dumps({**e, "run_ts": cycle.generated_at}) + "\n")
    cycle.sample_label = ("SAMPLE bundled snapshot — live official feeds + Kalshi demo prices "
                          "replace this in GitHub Actions; see limitations log."
                          if not (ingest and ingest.get("any_live")) else
                          "Live ingest partially succeeded — see §10 ingest log; un-fetched inputs remain sample-labelled.")
    cycle.ingest_log = ingest_log
    cycle.auth = auth

    # --- price-time tracking: seed from bundled sample once, then summarise/jumps
    sample_prices = json.loads((DATA / "sample_price_series__sh-c8bd5283ae20219b.json").read_text(encoding="utf-8"))
    existing = load_series(PRICE_PATH)
    if not existing:
        from datetime import datetime, timezone
        for r in sample_prices["rows"]:
            append_price_row(PRICE_PATH, r["ticker"], r["price_cents"], "sample",
                             datetime.fromtimestamp(r["epoch_seconds"], timezone.utc))
    series = load_series(PRICE_PATH)
    jumps = detect_jumps(series, cfg.jump_threshold_cents)
    series_summary = summarize_series(series)
    resolutions = sample_prices.get("resolutions_sample", [])

    # --- weather analysis
    wraw = json.loads((DATA / "sample_weather__sh-4cf25156022750dd.json").read_text(encoding="utf-8"))
    weather = analyze_weather_series(wraw["series"])
    weather["lag_backtest"] = revision_lag_backtest(wraw["series"])

    # --- injury diff (consecutive reports)
    inj_dir = DATA / "sample_injuries"
    rep_a = parse_injury_text((inj_dir / "report_2026-12-25_a__sh-79dde6395c6e62ae.txt").read_text(encoding="utf-8"))
    rep_b = parse_injury_text((inj_dir / "report_2026-12-25_b__sh-85e7c25bc933810f.txt").read_text(encoding="utf-8"))
    inj_changes = diff_injury_reports(rep_a, rep_b)

    # --- settlement from official results feed (verified rows only)
    all_trades = _read_jsonl(TRADES_PATH)
    results = load_official_results(DATA / "results_feed__sh-5897bb1cfd5ea92c.csv")
    settlements = settle_from_official_results(all_trades, results, ledger)
    if settlements:  # persist outcomes back into the trade log
        by_hash = {s["pick_hash"]: s for s in settlements}
        merged = [{**t, "outcome": by_hash[t["pick_hash"]]["outcome"],
                   "pnl_demo_usd": by_hash[t["pick_hash"]]["pnl_demo_usd"],
                   "clv_cents": by_hash[t["pick_hash"]].get("clv_cents"),
                   "settled_at": by_hash[t["pick_hash"]]["settled_at"]} if t["pick_hash"] in by_hash else t
                  for t in all_trades]
        TRADES_PATH.write_text("".join(json.dumps(t) + "\n" for t in merged), encoding="utf-8")
    cycle.settlements = settlements
    # refresh in-memory trades with settled outcomes for the report
    settled_hashes = {s["pick_hash"]: s for s in settlements}
    for t in cycle.trades:
        if t["pick_hash"] in settled_hashes:
            s = settled_hashes[t["pick_hash"]]
            t.update({"outcome": s["outcome"], "pnl_demo_usd": s["pnl_demo_usd"], "clv_cents": s.get("clv_cents")})

    # calibration state: measured log-loss weights once settled picks exist
    settled_for_cal = []
    for t in _read_jsonl(TRADES_PATH):
        if t.get("outcome") is not None and t.get("est_a_p_home") is not None:
            y_home = t["outcome"] if t.get("side", "yes") == "yes" else 1 - t["outcome"]
            settled_for_cal.append((t["est_a_p_home"], t["est_b_p_home"], y_home))
    cal = calibration_weights(settled_for_cal)
    cal_path = STATE / "calibration__sh-e9926bc3ec5d092e.json"
    cal_path.parent.mkdir(parents=True, exist_ok=True)
    cal_path.write_text(json.dumps(cal, indent=2, default=str), encoding="utf-8")
    exit_reviews = evaluate_exit_review(_read_jsonl(TRADES_PATH), series)
    ok, chain_msg = ledger.verify_chain()
    report = build_report(cycle, ledger_ok=chain_msg, weather=weather, jumps=jumps, exit_reviews=exit_reviews, time_price=time_price_relationship(series),
                          series_summary=series_summary,
                          resolutions=[f"{r['ticker']}: resolved {r['result']} at {r['resolved_at']} — {r['source']}" for r in resolutions],
                          auth=auth, ingest=ingest)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report, encoding="utf-8")

    injury_banner = (f"sample injury reports: revision A 2026-12-25T09:00Z -> B 2026-12-25T11:30Z "
                     f"(retrieved 2026-12-25T13:00Z in bundled snapshot); changes A->B: {inj_changes}. "
                     f"Live runs store consecutive official PDFs with retrieval timestamps and diff them.")
    weather_note = (f"Sample weather series: mean model-minus-price gap {weather['mean_model_minus_price_gap']}, "
                    f"corr(revision, price move) {weather['corr_forecast_revision_vs_price_move']}. See report §6.")
    dash.write_dashboard(ROOT / "dashboard", cycle, injury_banner=injury_banner, jumps=jumps,
                         series_summary=series_summary, weather_note=weather_note)
    build_manifest()
    print(f"cycle complete: {len(cycle.game_evals)} games, {len(cycle.trades)} demo trades, "
          f"{len(settlements)} settlements, ledger {'OK' if ok else 'BROKEN'}: {chain_msg}")
    print(f"auth_check: {auth}")
    print(f"report: {REPORT_PATH}")
    return 0


def cmd_portfolio(_args) -> int:
    """READ-ONLY demo portfolio: exchange balance/positions (signed) +
    local ledger performance. Fails soft: local performance always prints."""
    client = KalshiDemoClient()
    print("auth/balance:", json.dumps(client.auth_check(), default=str)[:500])
    try:
        print("positions:", json.dumps(client.get_positions(), default=str)[:1500])
    except Exception as exc:
        print(f"positions unavailable: {type(exc).__name__}: {exc} (logged; continuing)")
    trades = _read_jsonl(TRADES_PATH)
    settled = [t for t in trades if t.get("outcome") is not None]
    pnl = sum(t.get("pnl_demo_usd") or 0 for t in settled)
    print(f"local ledger: {len(trades)} trades, {len(settled)} settled, demo P&L ${pnl:.2f}")
    ok, msg = Ledger(LEDGER_PATH).verify_chain()
    print("ledger:", ok, msg)
    return 0


def cmd_ablate(_args) -> int:
    evals = _read_jsonl(STATE / "evals__sh-d5ea40513a4d99b7.jsonl")
    trades = _read_jsonl(TRADES_PATH)
    md = gate_ablation_markdown(evals, trades)
    out = ROOT / "reports" / "gate-ablation__sh-f3b4ae53b822ebb1.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(md[:1200])
    print(f"written: {out}")
    return 0


def _vol24(m: dict) -> float:
    for key in ("volume_24h_fp", "volume_24h"):
        try:
            if m.get(key) not in (None, ""):
                return float(m[key])
        except (TypeError, ValueError):
            continue
    return 0.0


def select_active_tickers(n: int = 50, client=None) -> list:
    """Top open, non-combo demo markets by 24h volume (public endpoint).
    Source: https://docs.kalshi.com/api-reference/market/get-markets
    Falls back to an empty list (caller logs it) if the REST call fails."""
    try:
        from .kalshi import KalshiDemoClient
        client = client or KalshiDemoClient()
        data = client._request("GET", "/markets?limit=1000&status=open&mve_filter=exclude", signed=False)
    except Exception:
        return []
    ranked = sorted((m for m in data.get("markets", []) if m.get("ticker")), key=_vol24, reverse=True)
    return [m["ticker"] for m in ranked[:n]]


def cmd_ws_track(args) -> int:
    """Stream Kalshi DEMO ticker messages for --seconds, appending price-time rows.

    Every outcome, including unexpected exceptions raised before streaming
    starts, is written to state/ws-track-last-run.json and appended to
    state/ws-track-runs.jsonl, so a failed Actions run is diagnosable from the
    repo. Exit 0 only when the stream connected (ok=true)."""
    import traceback
    from datetime import datetime, timezone
    started = datetime.now(timezone.utc)
    watchlist: list = []
    try:
        from .wsfeed import run_ws_loop
        watchlist = [w.strip() for w in args.tickers.split(",") if w.strip()]
        if not watchlist:
            # Hard-coded tickers expire (the old default was 2025-12-25 games -> 0 rows).
            watchlist = select_active_tickers()
        result = run_ws_loop(watchlist, args.seconds, PRICE_PATH)
    except Exception as exc:  # never leave the status file stale
        result = {"ok": False, "rows": 0, "error": f"{type(exc).__name__}: {exc}"[:300],
                  "traceback_tail": traceback.format_exc()[-900:]}
    status = {**result, "ts_utc": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "seconds_requested": args.seconds, "watchlist_size": len(watchlist)}
    try:
        status_path = PRICE_PATH.parent / "ws-track-last-run.json"
        status_path.parent.mkdir(parents=True, exist_ok=True)
        status_path.write_text(json.dumps(status, indent=2, default=str) + "\n")
        with (PRICE_PATH.parent / "ws-track-runs.jsonl").open("a") as fh:
            fh.write(json.dumps({k: status.get(k) for k in
                                 ("ts_utc", "ok", "rows", "error", "ended", "transport",
                                  "seconds_requested", "watchlist_size")}, default=str) + "\n")
    except OSError:
        pass
    print(json.dumps(status, default=str))
    return 0 if result.get("ok") else 2


def cmd_settle(_args) -> int:
    ledger = Ledger(LEDGER_PATH)
    trades = _read_jsonl(TRADES_PATH)
    results = load_official_results(DATA / "results_feed__sh-5897bb1cfd5ea92c.csv")
    settlements = settle_from_official_results(trades, results, ledger)
    for s in settlements:
        print(f"settled {s['ticker']} outcome_yes={s['outcome']} pnl=${s['pnl_demo_usd']} at {s['settled_at']}")
    print(f"{len(settlements)} settlement(s); chain: {ledger.verify_chain()}")
    return 0


def cmd_manifest(_args) -> int:
    m = build_manifest()
    print(f"manifest written: {len(m['files'])} files -> manifest__sh-59c41c167c0283d3.json")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="sh8c4f2a9e1b7d6c.cli")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth-check").set_defaults(fn=cmd_auth_check)
    p = sub.add_parser("run-cycle"); p.set_defaults(fn=cmd_run_cycle)
    p.add_argument("--live-demo", action="store_true",
                   help="place DEMO orders only if read-only auth-check passes (never real money)")
    p.add_argument("--offline", action="store_true", help="skip live ingest attempts")
    sub.add_parser("settle").set_defaults(fn=cmd_settle)
    sub.add_parser("portfolio").set_defaults(fn=cmd_portfolio)
    sub.add_parser("ablate").set_defaults(fn=cmd_ablate)
    p = sub.add_parser("ws-track"); p.set_defaults(fn=cmd_ws_track)
    p.add_argument("--seconds", type=int, default=120)
    p.add_argument("--tickers", default="")  # empty = auto-select most active open markets
    sub.add_parser("manifest").set_defaults(fn=cmd_manifest)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
