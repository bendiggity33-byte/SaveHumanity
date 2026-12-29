"""Render the ROI tables that sit at the top of README.md.

Single source of truth: ``data/roi/signal_roi_latest.json`` (written by
``python3 -m savehumanity.signal_roi``). This module does no statistics of its
own; it only formats numbers that the signal ROI payload already computed, so the
README can never say something the payload does not.

Usage
-----
    python3 -m savehumanity.roi_tables            # rewrite README block + reports/ROI_TABLES.md
    python3 -m savehumanity.roi_tables --check    # exit 1 if README/ROI_TABLES.md are stale

The README block is delimited by::

    <!-- ROI-TABLES:START -->
    <!-- ROI-TABLES:END -->

Everything between the markers is generated; edit this module, not the README.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ROOT / "data" / "roi" / "signal_roi_latest.json"
README = ROOT / "README.md"
OUT_MD = ROOT / "reports" / "ROI_TABLES.md"

START = "<!-- ROI-TABLES:START -->"
END = "<!-- ROI-TABLES:END -->"

TOP_N = 10
BOTTOM_N = 5


# ---------------------------------------------------------------------------
# formatting helpers (pure)
# ---------------------------------------------------------------------------

def _cell(text) -> str:
    """Make a value safe inside a markdown table cell."""
    return str(text).replace("|", "\\|").replace("\n", " ")


def pct(x, digits: int = 1, signed: bool = True) -> str:
    if x is None:
        return "—"
    fmt = f"{{:{'+' if signed else ''}.{digits}f}}%"
    return fmt.format(x * 100)


def usd(x, signed: bool = True) -> str:
    if x is None:
        return "—"
    if signed:
        sign = "+" if x >= 0 else "-"
        return f"{sign}${abs(x):.2f}"
    return f"${x:.2f}"


def pval(x) -> str:
    return "—" if x is None else f"{x:.3f}"


def ci(pair) -> str:
    if not pair:
        return "—"
    lo, hi = pair
    return f"{lo * 100:.0f}–{hi * 100:.0f}%"


def price(x) -> str:
    return "—" if x is None else f"${x:.2f}"


def strip_strategy(sid: str) -> str:
    """'SH-STRAT-005-market-slate-neutral-fullgame-v1' -> 'v1'."""
    return sid.rsplit("-", 1)[-1] if sid else "—"


def md_table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(_cell(c) for c in r) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# section builders (pure functions of the payload)
# ---------------------------------------------------------------------------

def _by_roi(rows: list[dict]) -> list[dict]:
    """Rankable groups first (by ROI desc), unrankable after, both by ROI desc."""
    return sorted(rows, key=lambda r: (not r.get("rankable", False),
                                       -(r.get("roi") if r.get("roi") is not None else -9e9),
                                       str(r.get("group"))))


def section_headline(p: dict) -> str:
    t = p["totals"]
    rows = [[
        t["resolved"], t["pending"], t["excluded_synthetic"] + t["excluded_lookahead"]
        + t["excluded_bad_data"], usd(t["pnl_usd"]), usd(t["staked_usd"], signed=False),
        pct(t["roi"]), pval(t["p_value"]), t["verdict"],
    ]]
    cal = t["calibration"]
    table = md_table(
        ["Resolved", "Pending", "Excluded", "Net P&L", "Staked", "ROI", "p-value", "Verdict"],
        rows)
    cal_rows = [[
        cal["n"], pct(cal["mean_model_prob"], signed=False),
        pct(cal["mean_market_prob"], signed=False), pct(cal["realized_win_rate"], signed=False),
        f"{cal['brier_model']:.4f} vs {cal['brier_market']:.4f}",
        "YES" if cal["model_beat_market"] else "NO",
    ]]
    cal_table = md_table(
        ["Resolved n", "Model prob (mean)", "Market prob (mean)", "Realized win rate",
         "Brier model vs market", "Model beat market?"],
        cal_rows)
    return (f"### 1. Bottom line\n\n{table}\n\n"
            f"_One contract at the recorded price, held to verified settlement, net of the "
            f"published taker fee. Universe: {t['signals_total']} stored signals → "
            f"{t['resolved']} resolved, {t['pending']} pending, "
            f"{t['excluded_synthetic']} excluded as synthetic fixtures._\n\n"
            f"**Did the model beat the market price?**\n\n{cal_table}")


def section_strategies(p: dict) -> str:
    rows = []
    for r in _by_roi(p["rankings"]["strategies"]):
        rows.append([r["rank"] if r.get("rankable") else "—",
                     f"`{r['group']}`", r["n"], f"{r['wins']}/{r['losses']}",
                     pct(r["win_rate"], signed=False), usd(r["pnl_usd"]), pct(r["roi"]),
                     pval(r["p_value"]), r["verdict"]])
    return ("### 2. Strategies ranked by ROI\n\n"
            + md_table(["Rank", "Strategy", "Signals", "W/L", "Win rate", "Net P&L",
                        "ROI", "p", "Verdict"], rows))


def section_gates(p: dict) -> str:
    rows = []
    for g in sorted(p["gate_diagnostics"],
                    key=lambda g: -(g["passed"]["roi"] if g.get("passed") else -9e9)):
        pa, fa = g.get("passed") or {}, g.get("failed") or {}
        edge = g.get("roi_edge_when_passed")
        rows.append([
            f"`{g['gate']}`", g["n_passed"], pct(pa.get("roi")) if pa else "—",
            g["n_failed"], pct(fa.get("roi")) if fa else "—",
            pct(edge) if edge is not None else "—", g.get("note", ""),
        ])
    return ("### 4. Validation gates: does passing each one predict ROI?\n\n"
            "_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate with a "
            "near-zero edge is adding no information._\n\n"
            + md_table(["Gate", "Passed n", "ROI when passed", "Failed n",
                        "ROI when failed", "ROI edge", "What the sample says"], rows))


def section_gate_count(p: dict) -> str:
    rows = []
    for r in _by_roi(p["rankings"]["by_gate_count"]):
        rows.append([r["group"], r["n"], pct(r["roi"]), usd(r["pnl_usd"]),
                     pct(r["win_rate"], signed=False), r["verdict"]])
    return ("### 3. ROI by validation-gate count (gates passed out of 10)\n\n"
            + md_table(["Gates passed", "Signals", "ROI", "Net P&L", "Win rate", "Verdict"],
                       rows))


def section_decision(p: dict) -> str:
    rows = []
    for r in _by_roi(p["rankings"]["by_decision"]):
        rows.append([f"`{r['group']}`", r["n"], pct(r["roi"]), usd(r["pnl_usd"]),
                     pct(r["win_rate"], signed=False), pval(r["p_value"]), r["verdict"]])
    return ("### 5. Trade vs. no-trade filter\n\n"
            "_`BET` = signals the system acted on; `REJECT` = signals it declined. If the "
            "filter works, `BET` should beat `REJECT`._\n\n"
            + md_table(["Decision", "Signals", "ROI", "Net P&L", "Win rate", "p", "Verdict"],
                       rows))


def section_price(p: dict) -> str:
    rows = []
    for r in sorted(p["rankings"]["by_price_band"], key=lambda r: r["group"]):
        rows.append([r["group"].split(". ", 1)[-1], r["n"], pct(r["win_rate"], signed=False),
                     pct(r["roi"]), usd(r["pnl_usd"]), r["verdict"]])
    return ("### 6. Where the edge lives: ROI by entry price\n\n"
            "_Cheap contracts pay big when they win and lose the whole stake when they lose. "
            "Read ROI together with the sample size._\n\n"
            + md_table(["Entry price", "Signals", "Win rate", "ROI", "Net P&L", "Verdict"], rows))


def section_category(p: dict) -> str:
    rows = []
    for r in _by_roi(p["rankings"]["by_category"]):
        rows.append([r["group"], r["n"], pct(r["roi"]), usd(r["pnl_usd"]),
                     pct(r["win_rate"], signed=False), r["verdict"]])
    cov = [c for c in p["category_coverage"] if c["signals"] or c["settled_markets_in_db"]]
    cov_rows = [[c["category"], c["settled_markets_in_db"], c["signals"], c["resolved"],
                 c["pending"], c["excluded"], c["coverage_gap"]] for c in cov]
    return ("### 7. By category\n\n"
            + md_table(["Category", "Signals", "ROI", "Net P&L", "Win rate", "Verdict"], rows)
            + "\n\n_Coverage: where signals and settled markets exist (categories with no "
              "signals yet are the research frontier)._\n\n"
            + md_table(["Category", "Settled markets in DB", "Signals", "Resolved", "Pending",
                        "Excluded", "State"], cov_rows))


def _signal_rows(sigs: list[dict]) -> list[list]:
    out = []
    for s in sigs:
        out.append([f"#{s['signal_id']}", f"`{s['ticker']}`", strip_strategy(s["strategy_id"]),
                    f"{s['gates_passed']}/{s['gates_total']}", s["decision"],
                    price(s["price_usd"]), "WIN" if s["won"] else "LOSS",
                    usd(s["pnl_usd"]), pct(s["roi"])])
    return out


def section_signals(p: dict) -> str:
    allsig = p["rankings"]["signals_all"]
    tickers = {s["ticker"] for s in allsig}
    games = {s["ticker"].rsplit("-", 1)[0] for s in allsig}
    top = sorted(allsig, key=lambda s: (-s["roi"], -s["pnl_usd"], s["signal_id"]))[:TOP_N]
    bottom = sorted(allsig, key=lambda s: (s["roi"], s["pnl_usd"], s["signal_id"]))[:BOTTOM_N]
    headers = ["Signal", "Ticker", "Strategy", "Gates", "Decision", "Entry", "Result",
               "Net P&L", "ROI"]
    return ("### 8. Individual signals ranked by ROI\n\n"
            f"> **Read with care:** the {len(allsig)} resolved signals come from only "
            f"**{len(tickers)} distinct tickers** across **{len(games)} games**. Several rows "
            "are the same market, so they are not independent wins. Single-signal ROI is "
            "dominated by cheap winning entries. Rank is by ROI for transparency, not as a "
            "trading recommendation.\n\n"
            f"**Top {TOP_N} by ROI**\n\n"
            + md_table(headers, _signal_rows(top))
            + f"\n\n**Bottom {BOTTOM_N} by ROI**\n\n"
            + md_table(headers, _signal_rows(bottom)))


def section_pending(p: dict) -> str:
    q = p["pending_queue"]
    rows = [[r["group"], r["n"], r["next_close_time"]] for r in q]
    return ("### 9. Waiting for settlement\n\n"
            "_Pending signals are a queue, not a zero. They enter the ranking automatically "
            "once the event settles._\n\n"
            + md_table(["Category", "Pending signals", "Next close (UTC)"], rows))


def section_reproduce(p: dict) -> str:
    rp = p["reproduce"]
    db = p["db"]
    return ("### 10. Reproduce these exact numbers\n\n"
            "```bash\n"
            "pip install -r requirements.txt\n"
            "python3 -m savehumanity.signal_roi --verify     # recompute from the DB; prints REPRODUCTION MATCH\n"
            "python3 -m savehumanity.signal_roi --explain 106  # trace one signal end to end\n"
            "python3 -m savehumanity.roi_tables --check       # README tables match the payload\n"
            "```\n\n"
            + md_table(["Item", "Value"], [
                ["Rule", p["method"]["metric"]],
                ["Result fingerprint", f"`{rp['result_fingerprint'][:16]}…`"],
                ["Input fingerprint (rows consumed)", f"`{rp['input_fingerprint'][:16]}…`"],
                ["Source DB (SHA-256, informational)", f"`{db['sha256'][:16]}…` (read-only, mode=ro)"],
                ["Generated", p["generated_at"]],
                ["Full report", "[`reports/SIGNAL_ROI_RANKING.md`](reports/SIGNAL_ROI_RANKING.md)"],
                ["Full table of every signal", "[`data/roi/signal_roi_latest.csv`](data/roi/signal_roi_latest.csv)"],
            ]))


def render(p: dict) -> str:
    """Full generated block (without the START/END markers)."""
    head = (
        "## ROI at a glance\n\n"
        "_Generated from [`data/roi/signal_roi_latest.json`](data/roi/signal_roi_latest.json) "
        "by `python3 -m savehumanity.roi_tables`. Do not edit by hand._\n\n"
        "**The short answer:** "
        f"{p['headline']}\n"
    )
    parts = [head,
             section_headline(p), section_strategies(p), section_gate_count(p),
             section_gates(p), section_decision(p), section_price(p),
             section_category(p), section_signals(p), section_pending(p),
             section_reproduce(p)]
    return "\n\n".join(parts).rstrip() + "\n"


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------

def load_payload(path: Path = PAYLOAD) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def splice(readme_text: str, block: str) -> str:
    """Replace the text between the markers. Markers must exist exactly once."""
    if readme_text.count(START) != 1 or readme_text.count(END) != 1:
        raise ValueError(f"README must contain exactly one {START} and one {END} marker")
    before, rest = readme_text.split(START, 1)
    _, after = rest.split(END, 1)
    return f"{before}{START}\n{block}{END}{after}"


def write_all(payload: dict, readme: Path = README, out_md: Path = OUT_MD) -> None:
    block = render(payload)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(block, encoding="utf-8")
    readme.write_text(splice(readme.read_text(encoding="utf-8"), block), encoding="utf-8")


def check(payload: dict, readme: Path = README, out_md: Path = OUT_MD) -> list[str]:
    problems: list[str] = []
    block = render(payload)
    if not out_md.exists() or out_md.read_text(encoding="utf-8") != block:
        problems.append(f"{out_md.relative_to(ROOT)} is stale")
    try:
        if readme.read_text(encoding="utf-8") != splice(readme.read_text(encoding="utf-8"), block):
            problems.append(f"{readme.relative_to(ROOT)} ROI block is stale")
    except ValueError as exc:
        problems.append(str(exc))
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render the README ROI tables from the signal ROI payload.")
    ap.add_argument("--payload", type=Path, default=PAYLOAD)
    ap.add_argument("--check", action="store_true", help="fail if README/ROI_TABLES.md are stale")
    args = ap.parse_args(argv)
    payload = load_payload(args.payload)
    if args.check:
        problems = check(payload)
        if problems:
            print("ROI TABLES STALE:")
            for pr in problems:
                print(f"  - {pr}")
            print("Regenerate with `python3 -m savehumanity.roi_tables` and commit.")
            return 1
        print("ROI TABLES OK: README and reports/ROI_TABLES.md match the payload.")
        return 0
    write_all(payload)
    print(f"wrote {OUT_MD.relative_to(ROOT)} and updated README.md ROI block")
    return 0


if __name__ == "__main__":
    sys.exit(main())
