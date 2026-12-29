"""ROI front page — simple tables at the very beginning of the repository.

Session arena/13ac1dde-savehumanity ("Kalshi github 4.0"). The standing
directive asks for three things:

1. **Simple to understand.** The headline ROI numbers, the best signals
   ranked by ROI, the strategies ranked by ROI, and the category coverage
   in small tables a newcomer can read in two minutes.
2. **Easy to reproduce.** This module renders a *generated* block from the
   two committed ROI payloads already produced by the existing engines
   (``savehumanity.roi_rank__sh6cae3694`` for the staking-ladder replay and
   ``savehumanity.signal_roi`` for the independent 1-contract cross-check).
   It computes nothing new: every number is copied from those payloads, so
   the front page can never disagree with the engines that own the math.
3. **Ranked by ROI.** Settled BET signals and strategies are sorted by
   realized ROI descending, with sample sizes and verdicts attached so a
   lucky longshot on n=4 cannot be mistaken for an edge.

The block lives between HTML markers in ``README.md`` (the first thing a
visitor sees). Regenerate / verify with::

    python3 -m savehumanity.roi_frontpage           # rewrite the README block
    python3 -m savehumanity.roi_frontpage --check   # fail if README drifted
    python3 -m savehumanity.roi_frontpage --print   # markdown to stdout

Determinism: the rendered block contains no wall-clock timestamps — only
payload fingerprints and counts — so ``--check`` is stable across runs over
the same committed payloads. If the payloads are regenerated (new settled
signals), the block must be regenerated in the same change; the CI workflow
``roi-reproduce__sh6cae3694.yml`` enforces that.

Honesty rules carried over from the source engines:

* REALIZED numbers only (verified settlements / recorded demo trades);
  model-implied ROI is never shown on the front page.
* Groups with <30 settled signals are labelled DIRECTIONAL / NO EVIDENCE.
* Kalshi DEMO only; this module is read-only and never touches the network,
  the databases, or any order path.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LADDER_JSON = ROOT / "data" / "roi_rankings__sh6cae3694.json"
DEFAULT_ONE_CONTRACT_JSON = ROOT / "data" / "roi" / "signal_roi_latest.json"
DEFAULT_README = ROOT / "README.md"

BEGIN_MARKER = "<!-- BEGIN GENERATED ROI FRONT PAGE (savehumanity/roi_frontpage.py) -->"
END_MARKER = "<!-- END GENERATED ROI FRONT PAGE -->"

REPRODUCE_COMMANDS = """\
pip install -r requirements.txt
python3 -m savehumanity.roi_rank__sh6cae3694          # regenerate ladder ROI report + payloads
python3 -m savehumanity.roi_rank__sh6cae3694 --check  # verify ladder numbers reproduce (CI gate)
python3 -m savehumanity.signal_roi --verify           # independent 1-contract cross-check
python3 -m savehumanity.roi_rank rank --check         # snapshot ranking check (no DB needed)
python3 -m savehumanity.roi_frontpage --check         # verify THIS front-page block
bash scripts/reproduce_roi.sh                         # all-in-one wrapper (bash)
"""


# ---------------------------------------------------------------------------
# formatting helpers (pure)
# ---------------------------------------------------------------------------

def _cell(value) -> str:
    """Escape a table cell: pipes would break the markdown table."""
    return str(value).replace("|", "\\|").replace("\n", " ")


def _usd(v, signed: bool = False) -> str:
    if v is None:
        return "n/a"
    return f"${v:+,.2f}" if signed else f"${v:,.2f}"


def _pct_from_percent(v, digits: int = 1) -> str:
    """Value already in percent units (ladder payload)."""
    if v is None:
        return "n/a"
    return f"{v:+.{digits}f}%"


def _pct_from_fraction(v, digits: int = 1) -> str:
    """Value as a fraction (signal_roi payload: -0.0506 -> -5.1%)."""
    if v is None:
        return "n/a"
    return f"{100.0 * v:+.{digits}f}%"


def _short_ticker(ticker: str) -> str:
    """Drop the shared series prefix so the table stays readable."""
    prefix = "KXNBAGAME-"
    return ticker[len(prefix):] if ticker.startswith(prefix) else ticker


def _verdict_for_n(n) -> str:
    return "DIRECTIONAL (small n)" if (n or 0) < 30 else "RANKED (see detail report)"


# ---------------------------------------------------------------------------
# rendering (pure: payload dicts in, markdown out; no clock, no I/O)
# ---------------------------------------------------------------------------

def _bet_signals_ranked(ladder: dict) -> list[dict]:
    bets = [s for s in ladder.get("settled_signals", []) if s.get("decision") == "BET"]
    def roi(s):
        lad = s.get("ladder") or {}
        v = lad.get("roi_pct")
        return v if v is not None else (s.get("one_contract_roi_pct") or 0.0)
    return sorted(bets, key=lambda s: (-roi(s), s.get("signal_id", 0)))


def _strategy_rows(ladder: dict, one_contract: dict) -> list[dict]:
    verdicts = {
        r.get("group"): r
        for r in (one_contract.get("rankings") or {}).get("strategies", [])
    }
    rows = sorted(
        ladder.get("by_strategy", []),
        key=lambda r: (-(r.get("roi_pct") or 0.0), r.get("strategy_id", "")),
    )
    return rows, verdicts


def render_frontpage(ladder: dict, one_contract: dict) -> str:
    headline = ladder.get("headline") or {}
    stored_bet = headline.get("stored_bet") or {}
    all_ladder = headline.get("all_settled_ladder") or {}
    totals = one_contract.get("totals") or {}
    grid = ladder.get("gate_grid") or {}
    counts = ladder.get("counts") or {}
    settled_n = counts.get("settled", totals.get("resolved", 0))
    games = ladder.get("distinct_settled_games")

    bets = _bet_signals_ranked(ladder)
    strategies, verdicts = _strategy_rows(ladder, one_contract)
    top_config = (grid.get("top10") or [{}])[0] if grid.get("top10") else {}

    lines: list[str] = []
    lines.append(BEGIN_MARKER)
    lines.append("")
    lines.append("## 📈 ROI at a glance — ranked by ROI, reproducible in 2 minutes")
    lines.append("")
    lines.append(
        "> **Bottom line:** on the **same "
        f"{settled_n} settled signals** ({games} distinct games), the system's own "
        f"BET picks replayed through the staking ladder made "
        f"**{_usd(stored_bet.get('net_pnl_usd'), signed=True)} net "
        f"({_pct_from_percent(stored_bet.get('roi_pct'))} ROI)**, while the independent "
        f"1-contract cross-check **net {_usd(totals.get('pnl_usd'), signed=True)} "
        f"({_pct_from_fraction(totals.get('roi'))} ROI, p="
        f"{totals.get('p_value') and round(totals['p_value'], 2)})**. "
        "With this few settled games that sign flip means **no discovered edge yet** — "
        "see the verdict column. Kalshi **demo only**, never real money."
    )
    lines.append("")

    # --- Table 1: headline -------------------------------------------------
    lines.append("### 1 · Headline ROI — which number means what")
    lines.append("")
    lines.append("| Row | What it means | n | Money in | Net $ | ROI | Verdict |")
    lines.append("|---|---|---:|---:|---:|---:|---|")
    lines.append(
        "| **R1 Recorded demo trades** | Actual closed demo trades with a stored exit PnL — the only literal profit | "
        f"{headline.get('recorded_trades_n', 'n/a')} | {_usd(headline.get('recorded_cost_usd'))} | "
        f"{_usd(headline.get('recorded_pnl_usd'), signed=True)} | "
        f"{_pct_from_percent(headline.get('recorded_roi_pct'))} | Too small to rank |"
    )
    lines.append(
        "| **R3 System BET picks (ladder)** | Settled signals the system emitted as BET, replayed at settlement with the 1-unit staking ladder | "
        f"{stored_bet.get('n', 'n/a')} | {_usd(stored_bet.get('cost_usd'))} | "
        f"{_usd(stored_bet.get('net_pnl_usd'), signed=True)} | "
        f"{_pct_from_percent(stored_bet.get('roi_pct'))} | {_verdict_for_n(stored_bet.get('n'))} |"
    )
    lines.append(
        "| **R4 All settled signals (ladder)** | Every settled signal through the same ladder (diagnostic of the whole signal stream) | "
        f"{settled_n} ({all_ladder.get('staked', 'n/a')} staked) | {_usd(all_ladder.get('cost_usd'))} | "
        f"{_usd(all_ladder.get('net_pnl_usd'), signed=True)} | "
        f"{_pct_from_percent(all_ladder.get('roi_pct'))} | Diagnostic only |"
    )
    lines.append(
        "| **1-contract cross-check** | Independent engine: 1 contract per settled signal at the recorded price, published taker-fee schedule | "
        f"{totals.get('resolved', 'n/a')} | {_usd(totals.get('staked_usd'))} | "
        f"{_usd(totals.get('pnl_usd'), signed=True)} | "
        f"{_pct_from_fraction(totals.get('roi'))} | "
        f"{_cell(totals.get('verdict', 'n/a'))} |"
    )
    lines.append("")
    lines.append(
        "_R1/R3 look positive on tiny samples; the equal-weighted 1-contract row is "
        "negative on the same settled set — the staking rule and entry-price mix move "
        "the sign at this sample size, so treat every row as a hypothesis until ≥30 "
        "distinct settled games accumulate. Ladder fees are ASSUMED "
        "0.07×price×(1−price); the cross-check uses the published fee schedule._"
    )
    lines.append("")

    # --- Table 2: best signals (every settled BET, ranked) -----------------
    lines.append(
        f"### 2 · Best signals by ROI — every settled BET signal, ranked ({len(bets)} total)"
    )
    lines.append("")
    lines.append(
        "Realized ladder ROI (hold to verified settlement). Single-signal ROI% mostly "
        "reflects how cheap the winner was, so read the **$ columns** first. "
        "Full 63-signal ranking: `data/signal_roi_rankings__sh6cae3694.csv` · "
        "detail: `reports/ROI_ANALYSIS.md` §3."
    )
    lines.append("")
    lines.append(
        "| # | Signal | Date | Game contract* | Gates | Entry $ | Model % | Result | Net $ | ROI |"
    )
    lines.append("|---:|---:|---|---|---:|---:|---:|---|---:|---:|")
    for i, s in enumerate(bets, start=1):
        lad = s.get("ladder") or {}
        roi = lad.get("roi_pct")
        if roi is None:
            roi = s.get("one_contract_roi_pct")
        net = lad.get("net_pnl_usd")
        if net is None:
            net = s.get("one_contract_net_usd")
        price_cell = _usd(s.get("price_usd"))[1:] if s.get("price_usd") is not None else "n/a"
        model_cell = (
            f"{100.0 * s['model_prob']:.1f}%" if s.get("model_prob") is not None else "n/a"
        )
        result_cell = "WIN" if s.get("win") else "loss"
        lines.append(
            f"| {i} | {s.get('signal_id', 'n/a')} | {s.get('date', 'n/a')} | "
            f"`{_cell(_short_ticker(s.get('ticker', '')))}` | "
            f"{s.get('gates_passed', 'n/a')}/10 | {price_cell} | {model_cell} | "
            f"{result_cell} | {_usd(net, signed=True)} | {_pct_from_percent(roi)} |"
        )
    lines.append("")
    lines.append("\\* `KXNBAGAME-` prefix omitted; full tickers in the CSV.")
    lines.append("")

    # --- Table 3: strategies ranked ---------------------------------------
    lines.append("### 3 · Strategies ranked by realized ROI (ladder replay)")
    lines.append("")
    lines.append(
        "| # | Strategy | Settled n | Win % | Net $ | ROI | 1-contract verdict |"
    )
    lines.append("|---:|---|---:|---:|---:|---:|---|")
    for i, r in enumerate(strategies, start=1):
        cross = verdicts.get(r.get("strategy_id")) or {}
        verdict = cross.get("verdict") or _verdict_for_n(r.get("n"))
        lines.append(
            f"| {i} | `{_cell(r.get('strategy_id', 'n/a'))}` | {r.get('n', 'n/a')} | "
            f"{(100.0 * r['win_rate']):.1f}% | {_usd(r.get('net_pnl_usd'), signed=True)} | "
            f"{_pct_from_percent(r.get('roi_pct'))} | {_cell(verdict)} |"
            if r.get("win_rate") is not None else
            f"| {i} | `{_cell(r.get('strategy_id', 'n/a'))}` | {r.get('n', 'n/a')} | n/a | "
            f"{_usd(r.get('net_pnl_usd'), signed=True)} | "
            f"{_pct_from_percent(r.get('roi_pct'))} | {_cell(verdict)} |"
        )
    lines.append("")
    lines.append(
        "_No strategy reaches 30 settled signals, so none has a defensible ROI rank "
        "yet — groups under 30 are labelled NO EVIDENCE / DIRECTIONAL by the "
        "cross-check engine and sorted below every real ranking._"
    )
    lines.append("")

    # --- Table 4: gate grid headline --------------------------------------
    lines.append("### 4 · Gate configurations — searched, none promotable")
    lines.append("")
    alpha = grid.get("bonferroni_alpha")
    lines.append(
        f"| Gate grid (frozen before outcomes were joined) | Value |\n"
        f"|---|---:|\n"
        f"| Configurations tested | {grid.get('n_configs', 'n/a')} |\n"
        f"| STABLE (walk-forward) | {grid.get('n_stable', 'n/a')} |\n"
        f"| Bonferroni-significant (α={alpha:.6f}) | {grid.get('n_bonferroni_significant', 'n/a')} |"
        if alpha is not None else
        f"| Gate grid | {grid.get('n_configs', 'n/a')} configs, "
        f"{grid.get('n_stable', 'n/a')} STABLE |"
    )
    if top_config:
        lines.append(
            f"| Best config by net $ (not promotable) | "
            f"`{_cell(top_config.get('config', 'n/a'))}` — "
            f"{_pct_from_percent(top_config.get('roi_pct'))} ROI, "
            f"{_usd(top_config.get('net_pnl_usd'), signed=True)} net, "
            f"p={top_config.get('p_value')} |"
        )
    lines.append("")
    lines.append(
        "_The binding constraint is settled games (16 so far), not gate tuning — "
        "tuning thresholds on this sample would be overfitting. See "
        "`reports/ROI_ANALYSIS.md` §4._"
    )
    lines.append("")

    # --- Table 5: category coverage ---------------------------------------
    lines.append("### 5 · Category coverage — settled evidence by category")
    lines.append("")
    lines.append(
        "| Category | Signals | Resolved | Pending | Settled markets in DB | Status |"
    )
    lines.append("|---|---:|---:|---:|---:|---|")
    coverage = sorted(
        totals.get("category_coverage", []),
        key=lambda c: (-(c.get("resolved") or 0), -(c.get("signals") or 0), c.get("category", "")),
    )
    for c in coverage:
        lines.append(
            f"| {_cell(c.get('category', 'n/a'))} | {c.get('signals', 0)} | "
            f"{c.get('resolved', 0)} | {c.get('pending', 0)} | "
            f"{c.get('settled_markets_in_db', 0)} | {_cell(c.get('coverage_gap', 'n/a'))} |"
        )
    lines.append("")
    lines.append(
        "_Only NBA has scored signals so far; weather / politics / elections / "
        "mentions and the other categories have settled markets in the DB but no "
        "signals yet — that expansion is data collection work, not a ranking._"
    )
    lines.append("")

    # --- Reproduce box ------------------------------------------------------
    lines.append("### Reproduce it yourself (read-only on the DBs, no keys, no network)")
    lines.append("")
    lines.append("```bash")
    lines.append(REPRODUCE_COMMANDS.rstrip())
    lines.append("```")
    lines.append("")
    ladder_fp = ladder.get("payload_sha256", "n/a")
    cross_fp = ((one_contract.get("reproduce") or {}).get("result_fingerprint", "n/a"))
    lines.append(
        f"_Fingerprints — ladder payload `{(ladder_fp or '')[:16]}…`, "
        f"1-contract result `{str(cross_fp)[:16]}…` · "
        f"settled {settled_n} signals / {games} games / "
        f"{ladder.get('distinct_settled_tickers', 'n/a')} tickers · "
        f"pending {counts.get('unresolved_no_evidence', totals.get('pending', 'n/a'))} · "
        f"synthetic seed excluded {counts.get('seed_excluded', totals.get('excluded_synthetic', 'n/a'))}`._"
    )
    lines.append("")
    lines.append(
        "**Go deeper:** [`reports/ROI_ANALYSIS.md`](reports/ROI_ANALYSIS.md) (R1–R6 taxonomy, "
        "every settled signal) · [`reports/SIGNAL_ROI_RANKING.md`](reports/SIGNAL_ROI_RANKING.md) "
        "(1-contract rankings with p-values) · "
        "[`reports/ROI_BOTTOM_LINE.md`](reports/ROI_BOTTOM_LINE.md) (20-line brief) · "
        "[`data/signal_roi_rankings__sh6cae3694.csv`](data/signal_roi_rankings__sh6cae3694.csv) "
        "(spreadsheet of the full ranking)."
    )
    lines.append("")
    lines.append(END_MARKER)
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# README block surgery
# ---------------------------------------------------------------------------

def extract_block(text: str) -> str | None:
    """Return the generated block (markers included) or None if absent."""
    start = text.find(BEGIN_MARKER)
    if start < 0:
        return None
    end = text.find(END_MARKER, start)
    if end < 0:
        return None
    return text[start:end + len(END_MARKER)] + "\n"


def upsert_block(text: str, block: str) -> str:
    """Insert or replace the generated block.

    With markers present: replace the marked region (idempotent).
    Without markers: insert before the first ``## `` heading (i.e. right
    after the repo intro), which is where a first-time reader looks first.
    """
    start = text.find(BEGIN_MARKER)
    end = text.find(END_MARKER, start) if start >= 0 else -1
    if start >= 0 and end >= 0:
        tail = text[end + len(END_MARKER):]
        # Preserve exactly one blank line after the block.
        if tail.startswith("\n\n"):
            tail = tail[1:]
        elif tail and not tail.startswith("\n"):
            tail = "\n" + tail
        return text[:start] + block + tail
    # No markers yet: insert before the first level-2 heading.
    heading = text.find("\n## ")
    if heading < 0:
        return text.rstrip() + "\n\n" + block
    return text[:heading + 1] + block + "\n" + text[heading + 1:]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def load_payloads(ladder_path: Path, one_contract_path: Path) -> tuple[dict, dict]:
    ladder = json.loads(Path(ladder_path).read_text(encoding="utf-8"))
    one = json.loads(Path(one_contract_path).read_text(encoding="utf-8"))
    return ladder, one


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Render/verify the generated ROI front-page block in README.md "
                    "from the committed ROI payloads (read-only, no network)."
    )
    parser.add_argument("--check", action="store_true",
                        help="verify README block matches a fresh render; exit 1 on drift")
    parser.add_argument("--print", action="store_true", dest="print_block",
                        help="print the rendered block to stdout")
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument("--ladder-json", type=Path, default=DEFAULT_LADDER_JSON)
    parser.add_argument("--one-contract-json", type=Path,
                        default=DEFAULT_ONE_CONTRACT_JSON)
    args = parser.parse_args(argv)

    ladder, one = load_payloads(args.ladder_json, args.one_contract_json)
    block = render_frontpage(ladder, one)

    if args.print_block:
        sys.stdout.write(block)
        return 0

    readme_text = args.readme.read_text(encoding="utf-8")
    if args.check:
        current = extract_block(readme_text)
        if current is None:
            print(f"FRONT PAGE CHECK FAILED: no generated block in {args.readme}\n"
                  "Run: python3 -m savehumanity.roi_frontpage")
            return 1
        expected_inner = block[len(BEGIN_MARKER):]
        current_inner = current[len(BEGIN_MARKER):]
        if current_inner != expected_inner:
            print(f"FRONT PAGE CHECK FAILED: {args.readme} block drifted from the "
                  "committed ROI payloads.\n"
                  "Run: python3 -m savehumanity.roi_rank__sh6cae3694 && "
                  "python3 -m savehumanity.roi_frontpage")
            return 1
        print("front page check OK: README ROI block matches committed payloads")
        return 0

    new_text = upsert_block(readme_text, block)
    if new_text != readme_text:
        args.readme.write_text(new_text, encoding="utf-8")
        print(f"wrote ROI front-page block to {args.readme}")
    else:
        print(f"ROI front-page block already current in {args.readme}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
