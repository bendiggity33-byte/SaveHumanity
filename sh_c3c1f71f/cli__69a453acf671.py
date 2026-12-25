"""cli — command entry for the sh_c3c1f71f pack.

  python -m sh_c3c1f71f <command>
    auth-check     read-only Kalshi demo authentication check (live) or mock
    seed-fixtures  generate the deterministic sandbox fixture universe
    cycle          full research/trade cycle (backend mock|live)
    advance        move the mock exchange clock forward (sandbox only)
    track          one price x time sweep (jump detection included)
    settle         settle sealed picks from verified results + regenerate
    report         regenerate report + dashboard from current state
    backtest       run the walk-forward OOS backtest only
    selfimprove    run the self-improvement loop only
    verify         uid tree + ledger chain + preregistration integrity
    master-links   regenerate the master research-links document
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List


def main(argv: List[str] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="sh_c3c1f71f")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("auth-check")
    p.add_argument("--backend", default="live", choices=["live", "mock"])

    sub.add_parser("seed-fixtures")

    p = sub.add_parser("cycle")
    p.add_argument("--backend", default="mock", choices=["mock", "live"])
    p.add_argument("--run-id", default=None)

    p = sub.add_parser("advance")
    p.add_argument("--hours", type=int, default=6)

    sub.add_parser("track")
    p = sub.add_parser("settle")
    p.add_argument("--backend", default="mock", choices=["mock", "live"])

    p = sub.add_parser("report")
    p.add_argument("--backend", default="mock", choices=["mock", "live"])

    sub.add_parser("backtest")
    sub.add_parser("selfimprove")
    sub.add_parser("verify")
    sub.add_parser("master-links")

    args = ap.parse_args(argv)

    from . import audit, pipeline, sportsdata, uids
    from .kalshi_api import KalshiClient

    if args.cmd == "auth-check":
        client = KalshiClient(backend=args.backend)
        out = client.auth_check()
        audit.record("auth-check", "read-only", result=out)
        print(json.dumps(out, indent=2, sort_keys=True, default=str))
        if args.backend == "live" and not out.get("authenticated"):
            print("\nNOTE: live auth failed or secrets missing. Add repo secrets "
                  "KALSHI_KEY_ID and KALSHI_PRIVATE_KEY (Ed25519 PEM) to run the "
                  "read-only check against the demo API from GitHub Actions.")
        return 0 if (args.backend == "mock" or out.get("authenticated")) else 1

    if args.cmd == "seed-fixtures":
        out = sportsdata.seed_fixtures()
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0

    if args.cmd == "cycle":
        out = pipeline.run_cycle(backend=args.backend, run_id=args.run_id)
        print(json.dumps({"run_id": out["run_id"], "trades": out["trades"],
                          "rejections": out["rejections"],
                          "report": os.path.relpath(out["report_path"], os.getcwd()),
                          "manifest": os.path.relpath(out["manifest"]["manifest_path"],
                                                      os.getcwd())},
                         indent=2, sort_keys=True))
        return 0

    if args.cmd == "advance":
        client = KalshiClient(backend="mock")
        out = client.mock.advance_time(int(args.hours) * 3600)
        # record a tracker sweep at the new clock time (like the 15-min
        # live-tracker workflow would)
        from . import tracker
        tracker.record_snapshot(client, now_s=client.mock.now_s)
        jumps = tracker.detect_jumps()
        out["swept_markets"] = tracker.market_report()["n_markets"]
        out["n_jumps_total"] = len(jumps)
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0

    if args.cmd == "track":
        from . import tracker
        client = KalshiClient(backend="mock")
        out = tracker.record_snapshot(client)
        jumps = tracker.detect_jumps()
        print(json.dumps({"swept": out.get("n"), "jumps": len(jumps)}, indent=2))
        return 0

    if args.cmd == "settle":
        out = pipeline.settle_cycle(backend=args.backend)
        print(json.dumps({"settled": len(out.get("settled", [])),
                          "chain_ok": out.get("chain", {}).get("chain_ok"),
                          "report": os.path.relpath(out["report_path"], os.getcwd())},
                         indent=2, sort_keys=True))
        return 0

    if args.cmd == "report":
        out = pipeline.regenerate_outputs(backend=getattr(args, "backend", "mock"))
        print(json.dumps({"report": os.path.relpath(out["report_path"], os.getcwd())},
                         indent=2))
        return 0

    if args.cmd == "backtest":
        from . import backtest, gates as gates_mod, sportsdata
        from .pipeline import CONFIG_DIR, _to_game_results
        results = _to_game_results((sportsdata.load_fixture("results-history") or {})
                                   .get("games", []))
        teams = (sportsdata.load_fixture("teams") or {}).get("teams", {})
        bt = backtest.walk_forward(results, teams,
                                   gate_config=gates_mod.load_gate_config(
                                       CONFIG_DIR, "sports-fullgame"))
        print(json.dumps({k: v for k, v in bt.items() if k != "trades"},
                         indent=2, sort_keys=True))
        return 0

    if args.cmd == "selfimprove":
        from . import backtest, gates as gates_mod, selfimprove as si, sportsdata
        from .pipeline import CONFIG_DIR, _to_game_results
        results = _to_game_results((sportsdata.load_fixture("results-history") or {})
                                   .get("games", []))
        teams = (sportsdata.load_fixture("teams") or {}).get("teams", {})
        bt = backtest.walk_forward(results, teams,
                                   gate_config=gates_mod.load_gate_config(
                                       CONFIG_DIR, "sports-fullgame"))
        out = si.test_and_apply(si.propose(bt, [], si.load_overrides()), bt,
                                si.load_overrides())
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0

    if args.cmd == "verify":
        pkg_dir = os.path.dirname(os.path.abspath(__file__))
        repo_dir = os.path.abspath(os.path.join(pkg_dir, ".."))
        ok_tree, tree = uids.verify_tree(repo_dir)
        ok_tree2, tree2 = uids.verify_tree(pkg_dir)
        from .ledger import Ledger
        from . import strategy as strategy_mod
        chain = Ledger().verify_chain()
        prereg = strategy_mod.verify_preregistrations()
        out = {"uid_tree_repo": {"ok": ok_tree, **{k: v for k, v in tree.items()
                                                   if k != "violations"},
                                 "violations": tree["violations"][:10]},
               "uid_tree_pack": {"ok": ok_tree2, **{k: v for k, v in tree2.items()
                                                    if k != "violations"}},
               "ledger_chain": {"ok": chain["chain_ok"], "tamper_free":
                                chain["tamper_free"], "records": chain["records"]},
               "preregistrations": prereg}
        print(json.dumps(out, indent=2, sort_keys=True))
        all_ok = (ok_tree2 and chain["chain_ok"]
                  and prereg["ok"] == prereg["checked"])
        return 0 if all_ok else 1

    if args.cmd == "master-links":
        path = write_master_links()
        print(json.dumps({"path": path}, indent=2))
        return 0
    return _err(f"unknown command {args.cmd}")


def _err(msg: str) -> int:
    print(f"ERROR: {msg}", file=sys.stderr)
    return 2


def write_master_links() -> str:
    """Regenerate the branch-local master research-links document."""
    import datetime as dt
    import subprocess
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    repo_dir = os.path.abspath(os.path.join(pkg_dir, ".."))
    branch = "arena/c3c1f71f-savehumanity"
    base = f"https://github.com/bendiggity33-byte/SaveHumanity/blob/{branch}"
    raw = f"https://raw.githubusercontent.com/bendiggity33-byte/SaveHumanity/{branch}"
    try:
        branch_now = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"],
                                    capture_output=True, text=True, cwd=repo_dir)
        if branch_now.returncode == 0 and branch_now.stdout.strip():
            branch = branch_now.stdout.strip()
            base = f"https://github.com/bendiggity33-byte/SaveHumanity/blob/{branch}"
            raw = f"https://raw.githubusercontent.com/bendiggity33-byte/SaveHumanity/{branch}"
    except Exception:  # noqa: BLE001
        pass
    L = []
    L.append("# SUPREME MASTER RESEARCH LINKS (arena-c3c1f71f branch-local index)")
    L.append("")
    L.append(f"Session: arena-c3c1f71f-savehumanity | coordination issue: "
             f"https://github.com/bendiggity33-byte/SaveHumanity/issues/35 | "
             f"branch: {branch}")
    L.append(f"Auto-generated {dt.datetime.now(dt.timezone.utc).isoformat()}. "
             "The integration agent (issue #5) folds verified branch-local indexes "
             "into the shared root master document after review.")
    L.append("")
    L.append("> Every file below is uniquely named with a Windows-safe "
             "`<slug>__<sha256-12>` suffix (salt: session id), so it cannot collide "
             "with any parallel project file.")
    L.append("")
    sections = [
        ("Pack entry points", [
            ("sh_c3c1f71f/__init__.py", "package + hash-name module loader"),
            ("sh_c3c1f71f/__main__.py", "CLI entry (python -m sh_c3c1f71f)"),
            ("sh_c3c1f71f/requirements__fa593c2eb43a.txt", "python dependencies"),
        ]),
        ("Core modules (sh_c3c1f71f/)", [
            ("uids", "unique Windows-safe file naming"), ("model_core", "dataclasses"),
            ("audit", "run/failure/limitation logs"), ("kalshi_api", "Ed25519 demo REST client"),
            ("kalshi_ws", "demo WebSocket v2 client"), ("mock_market", "offline mock exchange"),
            ("sportsdata", "official collectors + fixtures"), ("injuries", "report diffing"),
            ("estimators", "dual estimators + pinned HCA"), ("simulation", "Monte Carlo"),
            ("gates", "10-gate validation engine"), ("sizing", "1-unit value betting"),
            ("strategy", "pre-registration freezer"), ("ledger", "tamper-evident chain"),
            ("portfolio", "PnL/ROI/duplicate guard"), ("tracker", "price x time + jumps"),
            ("timeprice", "time-price analytics"), ("weather", "forecast-revision research"),
            ("parlays", "9-of-10 + rho pricing"), ("backtest", "walk-forward OOS"),
            ("selfimprove", "improvement loop + changelog"), ("reports", "trade analysis report"),
            ("dashboard_data", "dual-surface JSON + manifest"), ("pipeline", "orchestration"),
            ("cli", "commands"),
        ]),
        ("Config", ["config/gates-sports-fullgame", "config/gates-player-props",
                    "config/gates-weather", "config/gates-generic", "config/strategies",
                    "config/limits"]),
        ("Research documents", ["research/hypothesis-scientific-method",
                                "research/methodology", "research/official-sources",
                                "research/limitations-manual-review",
                                "readme-scope"]),
        ("Dashboard (dual-surface)", ["site/projection", "site/bets", "site/app",
                                      "site/style"]),
        ("Data", ["data/arena-coordinates"]),
        ("Tests", ["tests/test_uids", "tests/test_kalshi_api", "tests/test_gates",
                   "tests/test_sizing", "tests/test_ledger",
                   "tests/test_estimators_simulation", "tests/test_tracker_timeprice",
                   "tests/test_parlays_weather", "tests/test_reports_e2e",
                   "tests/test_backtest_selfimprove"]),
        ("GitHub Actions workflows", [
            ("sh-c3c1f71f-auth-check", "read-only demo auth check (secrets)"),
            ("sh-c3c1f71f-ci", "tests + uid verification on push/PR"),
            ("sh-c3c1f71f-data-refresh", "scheduled official data refresh w/ gates"),
            ("sh-c3c1f71f-research-cycle", "scheduled full cycle (live demo)"),
            ("sh-c3c1f71f-live-tracker", "15-min price tracking + settlement"),
            ("sh-c3c1f71f-backtest-selfimprove", "weekly OOS + improvement loop"),
            ("sh-c3c1f71f-pages", "GitHub Pages deploy of the dashboard"),
        ]),
    ]
    import glob
    for title, items in sections:
        L.append(f"## {title}")
        L.append("")
        descriptions = {}
        norm = []
        for item in items:
            if isinstance(item, tuple):
                slug, desc = item[0], item[1]
                descriptions[slug] = desc
            else:
                slug = item
            norm.append(slug)
        if title.startswith("Core") or title.startswith("Config") or \
                title.startswith("Research") or title.startswith("Dashboard") or \
                title.startswith("Data") or title.startswith("Tests"):
            for slug in norm:
                matches = []
                for ext in (".py", ".json", ".md", ".txt", ".csv", ".html", ".js", ".css"):
                    matches += glob.glob(os.path.join(pkg_dir, f"{slug}__*{ext}"))
                for m in matches:
                    rel = os.path.relpath(m, repo_dir).replace(os.sep, "/")
                    desc = descriptions.get(slug, "")
                    suffix = f" — {desc}" if desc else ""
                    L.append(f"- [{rel}]({base}/{rel}) — view · "
                             f"[raw]({raw}/{rel}){suffix}")
        else:
            for slug in norm:
                desc = descriptions.get(slug, "")
                if slug.startswith("sh_c3c1f71f/"):
                    rel = slug
                    L.append(f"- [{rel}]({base}/{rel}) — {desc}")
                    continue
                matches = sorted(glob.glob(
                    os.path.join(repo_dir, ".github/workflows", f"{slug}__*.yml")))
                for mpath in matches:
                    rel = os.path.relpath(mpath, repo_dir).replace(os.sep, "/")
                    L.append(f"- [{rel}]({base}/{rel}) — {desc} · "
                             f"[raw]({raw}/{rel})")
        L.append("")
    L.append("## Live coordination")
    L.append("")
    L.append("- Claim issue: https://github.com/bendiggity33-byte/SaveHumanity/issues/35")
    L.append("- Repository: https://github.com/bendiggity33-byte/SaveHumanity")
    L.append("- Pull requests from this branch are opened against main and left for the "
             "integration agent (issue #5) to merge after verification.")
    L.append("")
    L.append("## Latest generated artifacts (auto-updated by each cycle)")
    L.append("")
    L.append("Dynamic outputs carry deterministic names (overwritten = latest) or are "
             "indexed by the dashboard manifest:")
    gen = os.path.join(pkg_dir, "data", "generated")
    for pat, desc in (
            ("bundle-latest__*.json", "latest full analysis bundle"),
            ("site/dashboard-manifest__*.json", "dashboard manifest (indexes all site JSON)"),
            ("ledger/trade-ledger__*.jsonl", "tamper-evident sealed trade ledger"),
            ("tracking/price-time-series__*.jsonl", "price x time series"),
            ("tracking/jump-events__*.jsonl", "jumps >= $0.10 with news links"),
            ("selfimprove/changelog__*.jsonl", "hash-changed improvement changelog"),
            ("config-overrides__*.json", "self-improvement parameter overrides"),
            ("preregistrations/prereg-*.json", "frozen strategy pre-registrations")):
        matches = sorted(glob.glob(os.path.join(gen, pat)))
        for m in matches:
            rel = os.path.relpath(m, repo_dir).replace(os.sep, "/")
            L.append(f"- [{rel}]({base}/{rel}) — {desc} · [raw]({raw}/{rel})")
    reports_dir = os.path.join(pkg_dir, "reports")
    if os.path.isdir(reports_dir):
        reps = sorted(os.listdir(reports_dir))
        for fn in reps[-5:]:
            rel = f"sh_c3c1f71f/reports/{fn}"
            L.append(f"- [{rel}]({base}/{rel}) — TRADE ANALYSIS & STRATEGY RESEARCH "
                     f"(recent) · [raw]({raw}/{rel})")
    L.append("")
    L.append("")
    path = os.path.join(repo_dir, "SUPREME_MASTER_RESEARCH_LINKS_c3c1f71f.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return path
