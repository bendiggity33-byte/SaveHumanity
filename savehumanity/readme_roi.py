"""Generate the ROI tables at the top of README.md from committed artifacts.

Nothing here computes ROI. It only reads the already-verified outputs:

  * data/roi_dataset/signals_snapshot.csv + snapshot_manifest.json   (model signals)
  * data/roi_dataset/ranking.csv + ranking_manifest.json            (signal groups)
  * data/roi/category_baseline_ranking.csv + category_baseline_manifest.json

and writes them between the markers

    <!-- ROI-TABLES:BEGIN -->  ...  <!-- ROI-TABLES:END -->

at the top of README.md, so the front page can never show numbers that differ
from the committed data.

    python -m savehumanity.readme_roi           # rewrite the block
    python -m savehumanity.readme_roi --check   # exit 1 if README is stale
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from .roi_rank import load_snapshot, summarize

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
BEGIN = "<!-- ROI-TABLES:BEGIN -->"
END = "<!-- ROI-TABLES:END -->"
TOP_N = 10
DIM_NAMES = {
    "strategy": "Strategy", "decision": "Model decision (BET / REJECT)", "league": "League",
    "price_band": "Entry price band", "edge_vs_market": "Model edge over market",
    "edge_rule": "Edge threshold", "ev_per_contract": "EV per contract",
    "ev_rule": "EV threshold", "combo_rule": "Gates + EV rule", "gates_passed": "Validation gates passed",
    "gate_count_rule": "Gate-count threshold", "disagreement": "Model vs market disagreement",
    "side": "Side", "market_kind": "Market kind", "strategy_x_league": "Strategy × league",
}


def _f(v):
    try:
        return float(v) if v not in ("", None) else None
    except ValueError:
        return None


def _pct(v, signed=True):
    if v is None:
        return "—"
    return f"{v * 100:+.1f}%" if signed else f"{v * 100:.1f}%"


def _p(v):
    return "—" if v is None else f"{v:.3f}"


def _usd(v):
    if v is None:
        return "—"
    return f"+${v:.2f}" if v >= 0 else f"−${abs(v):.2f}"


def _md(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def _book_section() -> list[str]:
    snap = ROOT / "data" / "roi_dataset" / "signals_snapshot.csv"
    man = json.loads((ROOT / "data" / "roi_dataset" / "snapshot_manifest.json").read_text())
    rows = load_snapshot(snap)
    s = summarize(rows)
    counts = man["settle_status_counts"]
    verdict = ("not significant" if (s["p"] is None or s["p"] >= 0.05)
               else ("significant gain" if s["roi"] > 0 else "significant loss"))
    sig = json.loads((ROOT / "data" / "roi" / "signal_roi_latest.json").read_text())["totals"]
    lines = ["### 1. The book — every settled model signal, one contract each",
             "",
             "The model's own signals, held to verified settlement at the price the model "
             "recorded, net of the assumed 7% × p × (1 − p) fee. "
             f"Independent cross-check (`signal_roi`, published rounded fee table): "
             f"**{_pct(sig['roi'])}** on ${sig['staked_usd']:.2f} staked, p = {sig['p_value']:.3f}. "
             "The two paths differ only in fee treatment.",
             ""]
    lines += _md(
        ["Settled signals", "Pending", "Excluded (synthetic)", "W / L", "Win rate",
         "Staked", "Net P&L", "**ROI**", "p-value", "Max drawdown", "Verdict"],
        [[s["n"], counts.get("unresolved_no_evidence", 0), counts.get("seed_excluded", 0),
          f"{s['wins']} / {s['n'] - s['wins']}", _pct(s["win_rate"], False),
          f"${s['cost']:.2f}", _usd(s["net"]), f"**{_pct(s['roi'])}**", _p(s["p"]),
          f"${s['max_dd']:.2f}", verdict]])
    lines.append("")
    return lines


def _strategy_section() -> list[str]:
    rows = list(csv.DictReader(open(ROOT / "data" / "roi_dataset" / "ranking.csv", encoding="utf-8")))
    strat = [r for r in rows if r["dimension"] == "strategy"]
    # rank WITHIN strategies (the global rank counts every group, so it reads oddly here)
    strat.sort(key=lambda r: (r["ranked"] != "yes", -(_f(r["roi"]) or -9e9), -int(r["n"] or 0)))
    within = {}
    for i, r in enumerate(x for x in strat if x["ranked"] == "yes"):
        within[id(r)] = i + 1
    lines = ["### 2. Strategies ranked by ROI",
             "",
             "Only groups with **n ≥ 10** settled signals are ranked. Anything smaller is "
             "`NO EVIDENCE`, and `p (Bonf.)` corrects for the number of groups tested.",
             ""]
    body = []
    for r in strat:
        body.append([
            within.get(id(r), "—"), f"`{r['group']}`", r["n"], _pct(_f(r["win_rate"]), False),
            _pct(_f(r["roi"])), _pct(_f(r["early_roi"])) + " → " + _pct(_f(r["late_roi"])),
            _p(_f(r["p"])), _p(_f(r["p_bonf"])),
            "RANKED" if r["ranked"] == "yes" else "NO EVIDENCE",
        ])
    lines += _md(["Rank", "Strategy", "n", "Win %", "**ROI**", "Early → late ROI", "p",
                  "p (Bonf.)", "Status"], body)
    lines.append("")
    return lines


def _signal_group_section() -> list[str]:
    rows = list(csv.DictReader(open(ROOT / "data" / "roi_dataset" / "ranking.csv", encoding="utf-8")))
    ranked = [r for r in rows if r["rank"]]
    ranked.sort(key=lambda r: int(r["rank"]))
    lines = [f"### 3. Top {TOP_N} signal groups by ROI (any dimension, n ≥ 10)",
             "",
             "Each group is a filter on the model's signals (price band, edge, EV, gates passed, "
             "league, decision). Groups overlap, so they are **not** independent bets.",
             ""]
    body = []
    for r in ranked[:TOP_N]:
        flags = r["flags"].replace(",", ", ") if r["flags"] else "—"
        body.append([
            r["rank"], DIM_NAMES.get(r["dimension"], r["dimension"]), f"`{r['group']}`", r["n"],
            _pct(_f(r["win_rate"]), False),
            _pct(_f(r["roi"])), _pct(_f(r["early_roi"])) + " → " + _pct(_f(r["late_roi"])),
            _p(_f(r["p_bonf"])), flags,
        ])
    lines += _md(["Rank", "Dimension", "Group", "n", "Win %", "**ROI**", "Early → late ROI",
                  "p (Bonf.)", "Flags"], body)
    lines.append("")
    return lines


def _category_section() -> list[str]:
    path = ROOT / "data" / "roi" / "category_baseline_ranking.csv"
    man = json.loads((ROOT / "data" / "roi_dataset" / "category_baseline_manifest.json").read_text())
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    ranked = [r for r in rows if r["rank"]]
    ranked.sort(key=lambda r: int(r["rank"]))
    f = man["export_funnel"]
    lines = ["### 4. Category baseline — market price, by Kalshi event category",
             "",
             "Not the model. For every settled Kalshi market with price history, one contract "
             "is bought at the market price one hour before close (`FAVORITE` = the side priced "
             "above 50¢, `LONGSHOT` = below, `YES_ALL` / `NO_ALL` = always one side). "
             f"Coverage: **{f['kept']}** of **{f['resolutions']}** settled markets had a usable "
             "entry quote. Weather, politics, mentions, culture and crypto have **no price "
             "history yet**, so they are not scored.",
             ""]
    body = []
    for r in ranked[:TOP_N]:
        body.append([r["rank"], f"`{r['strategy']}`", r["category"], r["n"],
                     _pct(_f(r["win_rate"]), False), f"{_f(r['avg_price']) * 100:.1f}¢",
                     _pct(_f(r["roi"])), _pct(_f(r["early_roi"])) + " → " + _pct(_f(r["late_roi"])),
                     _p(_f(r["p_bonf"])), r["verdict"]])
    lines += _md(["Rank", "Strategy", "Category", "n", "Win %", "Avg entry", "**ROI**",
                  "Early → late ROI", "p (Bonf.)", "Verdict"], body)
    lines.append("")
    return lines


def _repro_section() -> list[str]:
    rm = json.loads((ROOT / "data" / "roi_dataset" / "ranking_manifest.json").read_text())
    sm = json.loads((ROOT / "data" / "roi_dataset" / "snapshot_manifest.json").read_text())
    return [
        "### 5. Reproduce these tables",
        "",
        "Every table above is read from committed files. No database, network or API key is "
        "needed to check the numbers.",
        "",
        "```bash",
        "pip install -r requirements.txt",
        "bash scripts/reproduce_roi_tables.sh   # all of the below, exits non-zero on any drift",
        "```",
        "",
        "Or one at a time: `python -m savehumanity.roi_rank rank --check` (book + strategy/group "
        "ranking), `python -m savehumanity.category_roi rank --check` (category baseline), "
        "`python -m savehumanity.signal_roi --verify` (DB recompute, read-only), "
        "`python -m savehumanity.readme_roi --check` (this block matches the data).",
        "",
        f"Snapshot `{sm['snapshot_file']}` sha256 `{sm['snapshot_sha256'][:16]}…` "
        f"(exported {sm['generated_at_utc']} from DB `{sm['db_sha256'][:16]}…`). "
        f"Ranking family size {rm['family_size']}, min n {rm['min_n']}. "
        "Full method and every row: `reports/ROI_RANKING.md`, `reports/CATEGORY_ROI_BASELINE.md`, "
        "`reports/SIGNAL_ROI_RANKING.md`.",
        "",
    ]


def build_block() -> str:
    head = [
        "## ROI at a glance",
        "",
        "> Auto-generated from committed data by `python -m savehumanity.readme_roi`. "
        "Edit the generator, not this block.",
        "",
    ]
    body = _book_section() + _strategy_section() + _signal_group_section() \
        + _category_section() + _repro_section()
    return "\n".join(head + body).rstrip() + "\n"


def splice(readme_text: str, block: str) -> str:
    if BEGIN not in readme_text or END not in readme_text:
        raise ValueError("README is missing the ROI-TABLES markers")
    pre, rest = readme_text.split(BEGIN, 1)
    _, post = rest.split(END, 1)
    return f"{pre}{BEGIN}\n{block}{END}{post}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m savehumanity.readme_roi")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--readme", default=str(README))
    args = ap.parse_args(argv)
    path = Path(args.readme)
    current = path.read_text(encoding="utf-8")
    new = splice(current, build_block())
    if args.check:
        if new != current:
            print("README ROI tables are stale: run `python -m savehumanity.readme_roi`",
                  file=sys.stderr)
            return 1
        print("check OK: README ROI tables match the committed data")
        return 0
    if new != current:
        path.write_text(new, encoding="utf-8")
        print(f"updated {path}")
    else:
        print("README already up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
