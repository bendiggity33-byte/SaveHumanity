"""Front-page ROI tables for README.md, generated from the committed ROI payload.

The tables at the top of README.md are NEVER typed by hand. They are rendered
from ``data/roi_rankings__sh6cae3694.json`` (produced by
``savehumanity.roi_rank__sh6cae3694``) between two marker comments:

    <!-- ROI-FRONT:START --> ... <!-- ROI-FRONT:END -->

Commands (run from the repository root):

    python3 -m savehumanity.roi_front_page           # write the block into README.md
    python3 -m savehumanity.roi_front_page --check   # exit 1 if README is stale
    python3 -m savehumanity.roi_front_page --print   # print the block only

Everything is read-only with respect to the databases. Realized numbers and
model-implied numbers are never mixed in one table.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PAYLOAD = ROOT / "data" / "roi_rankings__sh6cae3694.json"
DEFAULT_README = ROOT / "README.md"
START = "<!-- ROI-FRONT:START -->"
END = "<!-- ROI-FRONT:END -->"
MIN_N_FOR_RANKING = 10  # below this, a row is shown but flagged "too few"


def _pct(v) -> str:
    return "—" if v is None else f"{v:+.1f}%"


def _usd(v) -> str:
    return "—" if v is None else f"{'+' if v >= 0 else '-'}${abs(v):.2f}"


def _rate(v) -> str:
    return "—" if v is None else f"{v * 100:.1f}%"


def _flag(n: int) -> str:
    return "ok" if n >= MIN_N_FOR_RANKING else f"too few (n<{MIN_N_FOR_RANKING})"


def _table(headers: list[str], rows: list[list[str]]) -> list[str]:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---:" if i and h.endswith(":") else ("---" if i else ":---")
                          for i, h in enumerate(headers)) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return out


def render_block(payload: dict, top: int = 10) -> str:
    h = payload["headline"]
    t_counts = payload.get("counts", {})
    lines: list[str] = []
    A = lines.append

    A("## ROI at a glance (start here)")
    A("")
    A("Kalshi **demo** only — no real money. Every table below is generated from one "
      "reproducible run over the committed databases "
      f"(`payload {payload['payload_sha256'][:12]}…`, generated {payload['ran_at_iso']}). "
      "Reproduce it yourself with **one command**:")
    A("")
    A("```bash")
    A("python3 -m savehumanity.roi_rank__sh6cae3694          # recompute + write all ROI artifacts")
    A("python3 -m savehumanity.roi_rank__sh6cae3694 --check  # exit 0 = committed numbers match")
    A("python3 -m savehumanity.roi_front_page                # refresh the tables in this README")
    A("```")
    A("")
    A(f"> **Bottom line:** no signal, strategy, gate count or category is statistically "
      f"significant yet. The sample is {payload['distinct_settled_games']} settled games. "
      "ROI below is *what would have happened*, not a forecast. Read the `n` column first.")
    A("")

    A("### 1. Which ROI? (four numbers, never mixed)")
    A("")
    rows = [
        ["Recorded demo trades (closed, PnL stored)", str(h["recorded_trades_n"]),
         f"${h['recorded_cost_usd']:.2f}", _usd(h["recorded_pnl_usd"]), _pct(h["recorded_roi_pct"])],
        ["Hold-to-settlement of those trades (counterfactual)", str(h["hold_to_settlement_n"]),
         "—", _usd(h["hold_to_settlement_net_usd"]), "see note"],
        ["Signals the system BET, replayed at settlement (1-unit ladder)",
         str(h["stored_bet"]["staked"]), f"${h['stored_bet']['cost_usd']:.2f}",
         _usd(h["stored_bet"]["net_pnl_usd"]), _pct(h["stored_bet"]["roi_pct"])],
        ["All settled signals, same ladder", str(h["all_settled_ladder"]["staked"]),
         f"${h['all_settled_ladder']['cost_usd']:.2f}", _usd(h["all_settled_ladder"]["net_pnl_usd"]),
         _pct(h["all_settled_ladder"]["roi_pct"])],
        ["Baseline: 1 contract per settled signal", str(t_counts.get("settled", "—")), "—",
         _usd(h["one_contract_net_total_usd"]), "n/a"],
    ]
    lines += _table(["Measure", "n", "Cost", "Net P&L", "ROI"], rows)
    A("")
    A("_Fee is ASSUMED at 7% × price × (1 − price) per contract. "
      "Model-implied (hypothesis) numbers live in `reports/STRATEGY_LEADERBOARD__sh4b843912.md` and are not profit._")
    A("")

    A("### 2. Best strategies by ROI")
    A("")
    strat = sorted(payload["by_strategy"],
                   key=lambda s: (-(s["roi_pct"] if s["roi_pct"] is not None else -1e9), s["strategy_id"]))
    rows = []
    for i, s in enumerate(strat, 1):
        rows.append([str(i), f"`{s['strategy_id']}`", str(s["n"]), str(s["staked"]),
                     _rate(s["win_rate"]), _usd(s["net_pnl_usd"]), _pct(s["roi_pct"]),
                     _flag(s["n"])])
    lines += _table(["#", "Strategy", "n", "Bets", "Win%", "Net P&L", "ROI", "Sample"], rows)
    A("")

    A("### 3. Validation gates passed — performance by gate count")
    A("")
    gates = sorted(payload["by_gates_passed"],
                   key=lambda g: (-(g["roi_pct"] if g["roi_pct"] is not None else -1e9), g["gates"]))
    rows = [[str(i), g["gates"], str(g["n"]), str(g["staked"]), _rate(g["win_rate"]),
             _usd(g["net_pnl_usd"]), _pct(g["roi_pct"]), _flag(g["n"])]
            for i, g in enumerate(gates, 1)]
    lines += _table(["#", "Gates passed", "n", "Bets", "Win%", "Net P&L", "ROI", "Sample"], rows)
    A("")
    grid = payload["gate_grid"]
    A(f"Configuration grid: **{grid['n_configs']} frozen configs**, "
      f"{grid['n_with_bets']} with bets, **{grid['n_stable']} STABLE**, "
      f"**{grid['n_bonferroni_significant']} Bonferroni-significant** "
      f"(α={grid['bonferroni_alpha']:.6f}). Top configs by net P&L:")
    A("")
    rows = [[str(i), "`" + g["config"].replace("|", "\\|") + "`", str(g["n_bets"]), _rate(g["win_rate"]),
             _usd(g["net_pnl_usd"]), _pct(g["roi_pct"]),
             "—" if g["p_value"] is None else f"{g['p_value']:.3f}",
             "yes" if g["stable"] else "no"]
            for i, g in enumerate(grid["top10"][:top], 1)]
    lines += _table(["#", "Config", "Bets", "Win%", "Net P&L", "ROI", "p", "Stable"], rows)
    A("")

    A("### 4. Performance by category (sport / market)")
    A("")
    rows = [[str(i), c["category"], str(c["n"]), str(c["staked"]), _rate(c["win_rate"]),
             _usd(c["net_pnl_usd"]), _pct(c["roi_pct"]), _flag(c["n"])]
            for i, c in enumerate(payload["by_category"], 1)]
    lines += _table(["#", "Category", "n", "Bets", "Win%", "Net P&L", "ROI", "Sample"], rows)
    A("")
    A("_Only NBA moneylines have settled so far. NFL, NCAA football, NCAA basketball, "
      "weather, crypto, economics, politics and mentions are collected but not yet settled — "
      "see `reports/ROI_ANALYSIS.md` and FLAGGED FOR REVIEW._")
    A("")

    A(f"### 5. Top {top} individual signals by ROI (BET decisions)")
    A("")
    bets = [s for s in payload["settled_signals"] if s.get("ladder") and s["decision"] == "BET"]
    bets.sort(key=lambda s: s["rank"])  # rank = global ladder-ROI rank (CSV); table shows BET-only order
    rows = []
    for pos, s in enumerate(bets[:top], 1):
        L = s["ladder"]
        rows.append([str(pos), str(s["signal_id"]), s["date"], f"`{s['ticker']}`",
                     s["side"], f"{s['gates_passed']}/10", f"${s['price_usd']:.2f}",
                     str(L["contracts"]), f"${L['cost_usd']:.2f}", _usd(L["net_pnl_usd"]),
                     _pct(L["roi_pct"]), "WIN" if s["win"] else "loss"])
    lines += _table(["Rank", "Signal", "Date", "Ticker", "Side", "Gates", "Price", "Contracts",
                     "Cost", "Net P&L", "ROI", "Result"], rows)
    A("")
    A("Ranked by ladder ROI (net ÷ cost, hold-to-settlement, verified outcomes). "
      "Rows with tiny cost show extreme ROI% — read Cost before trusting a line. "
      "Full list with REJECT rows: `data/signal_roi_rankings__sh6cae3694.csv`.")
    A("")
    A("### 6. Where everything lives")
    A("")
    A("| What | File |")
    A("|---|---|")
    A("| Plain-English ROI report (this data, longer) | `reports/ROI_ANALYSIS.md` |")
    A("| Every signal ranked, machine-readable | `data/signal_roi_rankings__sh6cae3694.csv` |")
    A("| Full payload with fingerprints | `data/roi_rankings__sh6cae3694.json` |")
    A("| Reproduction gate (CI) | `.github/workflows/roi-reproduce__sh6cae3694.yml` |")
    A("| Strategy comparison & research log | `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` |")
    A("| Improvements & suggestions | `SUGGESTIONS_AND_CHANGES.md` |")
    A("| Open issues, unverified claims | `LIMITATIONS_AND_FLAGGED_REVIEW.md` |")
    A("")
    return "\n".join(lines)


def splice(readme_text: str, block: str) -> str:
    """Insert or replace the managed block directly under the H1 title."""
    wrapped = f"{START}\n{block}\n{END}"
    if START in readme_text and END in readme_text:
        head, rest = readme_text.split(START, 1)
        _, tail = rest.split(END, 1)
        return head + wrapped + tail
    lines = readme_text.split("\n")
    # place right after the first H1 line (and its following blank line)
    idx = next((i for i, ln in enumerate(lines) if ln.startswith("# ")), -1) + 1
    return "\n".join(lines[:idx]) + "\n\n" + wrapped + "\n\n" + "\n".join(lines[idx:]).lstrip("\n")


def build(payload_path: Path = DEFAULT_PAYLOAD, readme: Path = DEFAULT_README,
          write: bool = True) -> tuple[str, bool]:
    payload = json.loads(Path(payload_path).read_text(encoding="utf-8"))
    block = render_block(payload)
    current = Path(readme).read_text(encoding="utf-8")
    updated = splice(current, block)
    if write and updated != current:
        Path(readme).write_text(updated, encoding="utf-8", newline="\n")
    return updated, updated == current


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render ROI front-page tables into README.md")
    ap.add_argument("--payload", type=Path, default=DEFAULT_PAYLOAD)
    ap.add_argument("--readme", type=Path, default=DEFAULT_README)
    ap.add_argument("--check", action="store_true", help="exit 1 if README tables are stale")
    ap.add_argument("--print", dest="print_only", action="store_true")
    args = ap.parse_args(argv)
    if args.print_only:
        payload = json.loads(args.payload.read_text(encoding="utf-8"))
        print(render_block(payload))
        return 0
    _, unchanged = build(args.payload, args.readme, write=not args.check)
    if args.check:
        if not unchanged:
            print("README ROI tables are stale: run `python3 -m savehumanity.roi_front_page`",
                  file=sys.stderr)
            return 1
        print("README ROI tables match the payload")
        return 0
    print("README ROI tables " + ("unchanged" if unchanged else "updated"))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
