"""ROI front door — one page, clear tables, one reproduce command.

Session ``arena/bd8d5c86-savehumanity`` (``Kalshi github 4.0``).

**Why this module exists.** By 2026-12-29 the repository had *three* solid,
independent ROI implementations (``signal_roi.py``,
``roi_rank__sh6cae3694.py`` and ``roi_rank.py``) but no single place a reader
could land and understand them: the README opened with session chronology, and
the three systems had quietly drifted apart in their *committed artifacts*
(one report missing entirely, one snapshot two months stale, one ``--check``
failing on database file hashes even though every ROI number was unchanged).

This module is deliberately only a *reader*: it recomputes nothing from the
databases itself. It loads the three systems' published payloads, verifies
that they agree with each other (same universe, same one-contract net, same
flat-stake ROI within the documented fee-definition gap), adds one extra
honest statistic (first-signal-per-ticker de-duplication), and renders:

* ``reports/ROI_SIMPLE.md`` — the standalone one-page answer, and
* the generated block between ``ROI-SIMPLE:BEGIN/END`` markers at the top of
  ``README.md`` — so the tables are literally the first thing in the repo.

Reproducibility contract:

* ``python3 -m savehumanity.roi_simple__shbd8d5c86`` regenerates the page,
  the README block and ``data/roi_simple__shbd8d5c86.json``.
* ``python3 -m savehumanity.roi_simple__shbd8d5c86 --check`` additionally
  re-runs the three underlying verifications (``signal_roi --verify``,
  ``roi_rank__sh6cae3694 --check``, ``roi_rank rank --check``) and fails
  non-zero if anything — payload, page, README block, or any underlying
  system — has drifted. ``--skip-subchecks`` limits the check to the
  payload/page/README level (what the unit tests exercise).

The payload fingerprint covers the *numbers* only: wall-clock fields and
input file paths/hashes are excluded, for the same reason ``signal_roi.py``
gates on row fingerprints instead of the whole DB file hash (the DB gains
price ticks many times a day; that must not look like ROI drift).

Demo only: this module reads committed JSON payloads. It never touches the
network, the databases, or any order path.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

A_JSON = ROOT / "data" / "roi" / "signal_roi_latest.json"
C_JSON = ROOT / "data" / "roi_rankings__sh6cae3694.json"
B_JSON = ROOT / "data" / "roi_dataset" / "ranking.json"
B_SNAPSHOT_MANIFEST = ROOT / "data" / "roi_dataset" / "snapshot_manifest.json"
B_RANKING_MANIFEST = ROOT / "data" / "roi_dataset" / "ranking_manifest.json"

OUT_MD = ROOT / "reports" / "ROI_SIMPLE.md"
OUT_JSON = ROOT / "data" / "roi_simple__shbd8d5c86.json"
README = ROOT / "README.md"

MODULE_ID = "roi-simple-shbd8d5c86-v1"
BEGIN_MARKER = "<!-- BEGIN GENERATED ROI FRONT DOOR (roi_simple__shbd8d5c86) -->"
END_MARKER = "<!-- END GENERATED ROI FRONT DOOR -->"

# Fields excluded from the numbers fingerprint (wall-clock / provenance only).
VOLATILE_KEYS = ("generated_at", "payload_sha256")

REPRODUCE_COMMANDS = [
    "python3 -m savehumanity.roi_simple__shbd8d5c86 --check",
    "python3 -m savehumanity.signal_roi --verify",
    "python3 -m savehumanity.roi_rank__sh6cae3694 --check",
    "python3 -m savehumanity.roi_rank rank --check",
]


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def _usd(x, signed: bool = True) -> str:
    if x is None:
        return "—"
    if not signed:
        return f"${abs(float(x)):,.2f}"
    return f"${x:+,.2f}" if x != 0 else "$0.00"


def _pct(x) -> str:
    """Fraction -> signed percent string, e.g. -0.0506 -> '-5.1%'."""
    if x is None:
        return "—"
    return f"{100.0 * float(x):+.1f}%"


def _num(x, ndigits: int = 3) -> str:
    if x is None:
        return "—"
    return f"{float(x):.{ndigits}f}"


def _cell(x) -> str:
    """Escape a markdown table cell."""
    return str(x).replace("|", "\\|").replace("\n", " ")


def fingerprint(payload: dict) -> str:
    """SHA-256 over the payload numbers (volatile fields excluded)."""
    scrubbed = {k: v for k, v in payload.items() if k not in VOLATILE_KEYS}
    blob = json.dumps(scrubbed, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def dedup_first_per_ticker(signals: list[dict]) -> dict:
    """ROI keeping only the first (lowest signal id) signal per ticker.

    Signals arrive in ticker pairs (both legs of the same game are stored),
    so signal ``n`` overstates independent evidence. First-per-ticker is the
    unbiased de-duplication sibling of ``roi_rank.py``'s ``dedup`` columns;
    the optimistic best-per-ticker variant is *not* used here.
    """
    first: dict[str, dict] = {}
    for s in sorted(signals, key=lambda r: r.get("signal_id") or 0):
        first.setdefault(s.get("ticker", ""), s)
    rows = list(first.values())
    net = sum(float(r.get("pnl_usd") or 0.0) for r in rows)
    staked = sum(float(r.get("stake_usd") or 0.0) for r in rows)
    wins = sum(1 for r in rows if r.get("won"))
    return {
        "n_tickers": len(rows),
        "n_signals": len(signals),
        "wins": wins,
        "net_usd": round(net, 4),
        "staked_usd": round(staked, 4),
        "roi": round(net / staked, 4) if staked > 0 else None,
    }


def _b_league_row(b: dict) -> dict:
    for row in b.get("table", []):
        if row.get("dimension") == "league" and row.get("group") == "NBA":
            return row
    return {}


def build_payload(a: dict, c: dict, b: dict, b_snapshot: dict,
                  b_ranking_manifest: dict | None = None) -> dict:
    """Assemble the front-door payload from the three systems' payloads."""
    totals = a.get("totals", {})
    rankings = a.get("rankings", {})
    c_head = c.get("headline", {})
    b_nba = _b_league_row(b)

    # --- cross-checks: the three implementations must tell the same story ---
    checks = []
    a_net = totals.get("pnl_usd")
    c_net = c_head.get("one_contract_net_total_usd")
    checks.append({
        "check": "Settled-signal universe (A vs C vs B snapshot)",
        "values": {
            "signal_roi": totals.get("n"),
            "ladder_replay": (c.get("counts") or {}).get("settled"),
            "flat_stake_snapshot": (b_snapshot.get("settle_status_counts") or {}).get("settled"),
        },
        "agree": len({totals.get("n"), (c.get("counts") or {}).get("settled"),
                     (b_snapshot.get("settle_status_counts") or {}).get("settled")}) == 1,
        "note": "All three must count the same resolved signals.",
    })
    if a_net is not None and c_net is not None:
        checks.append({
            "check": "One-contract net P&L (A vs C)",
            "values": {"signal_roi_usd": a_net, "ladder_replay_usd": c_net},
            "agree": abs(float(a_net) - float(c_net)) <= 0.01,
            "note": "Same 1-contract hold-to-settlement rule; ±$0.01 rounding tolerance.",
        })
    if totals.get("roi") is not None and b_nba.get("roi") is not None:
        checks.append({
            "check": "Flat-stake ROI (A vs B)",
            "values": {"signal_roi_pct": round(100 * float(totals["roi"]), 2),
                       "roi_rank_pct": round(100 * float(b_nba["roi"]), 2)},
            "agree": abs(float(totals["roi"]) - float(b_nba["roi"])) <= 0.005,
            "note": "≤0.5pt gap allowed: A stakes price+published fee, B stakes price "
                    "and nets the assumed 7% fee — definitions differ, story must not.",
        })

    # --- category join: coverage rows + ROI where scored ---
    roi_by_cat = {r.get("group"): r for r in rankings.get("by_category", [])}
    categories = []
    for cov in totals.get("category_coverage", []):
        row = dict(cov)
        scored = roi_by_cat.get(cov.get("category"))
        row["roi"] = scored.get("roi") if scored else None
        categories.append(row)

    payload = {
        "module": MODULE_ID,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "inputs": {
            "signal_roi": {
                "generated_at": a.get("generated_at"),
                "input_fingerprint": (a.get("reproduce") or {}).get("input_fingerprint"),
                "result_fingerprint": (a.get("reproduce") or {}).get("result_fingerprint"),
                "module": a.get("module"),
            },
            "ladder_replay": {
                "payload_sha256": c.get("payload_sha256"),
                "generator": c.get("generator"),
            },
            "flat_stake": {
                "snapshot_sha256": b_snapshot.get("snapshot_sha256"),
                "snapshot_rows": b_snapshot.get("snapshot_rows"),
                "ranking_csv_sha256": (b_ranking_manifest or {}).get("ranking_csv_sha256"),
                "ranking_json_sha256": (b_ranking_manifest or {}).get("ranking_json_sha256"),
                "family_size": b.get("family_size"),
            },
        },
        "universe": {
            "signals_total": totals.get("signals_total"),
            "resolved": totals.get("n"),
            "pending": totals.get("pending"),
            "excluded_synthetic": totals.get("excluded_synthetic"),
            "excluded_lookahead": totals.get("excluded_lookahead"),
            "excluded_bad_data": totals.get("excluded_bad_data"),
        },
        "headline_sentence": a.get("headline", ""),
        "canonical_1contract": {
            "n": totals.get("n"),
            "wins": totals.get("wins"),
            "losses": totals.get("losses"),
            "win_rate": totals.get("win_rate"),
            "win_rate_ci": totals.get("win_rate_ci"),
            "net_usd": totals.get("pnl_usd"),
            "staked_usd": totals.get("staked_usd"),
            "roi": totals.get("roi"),
            "p_value": totals.get("p_value"),
            "max_drawdown_usd": totals.get("max_drawdown_usd"),
            "verdict": totals.get("verdict"),
        },
        "recorded_demo_trades": {
            "n": c_head.get("recorded_trades_n"),
            "cost_usd": c_head.get("recorded_cost_usd"),
            "net_usd": c_head.get("recorded_pnl_usd"),
            "roi_pct": c_head.get("recorded_roi_pct"),
        },
        "ladder_stored_bet": c_head.get("stored_bet"),
        "ladder_all_settled": c_head.get("all_settled_ladder"),
        "calibration": totals.get("calibration"),
        "strategies": rankings.get("strategies", []),
        "best_signals": rankings.get("signals", []),
        "worst_signals": rankings.get("signals_worst", []),
        "by_gate_count": rankings.get("by_gate_count", []),
        "by_decision": rankings.get("by_decision", []),
        "by_price_band": rankings.get("by_price_band", []),
        "gate_diagnostics": sorted(
            a.get("gate_diagnostics", []),
            key=lambda g: (g.get("roi_edge_when_passed") is None,
                           -(g.get("roi_edge_when_passed") or 0.0))),
        "categories": categories,
        "dedup_first_per_ticker": dedup_first_per_ticker(rankings.get("signals_all", [])),
        "distinct_settled_games": c.get("distinct_settled_games"),
        "distinct_settled_tickers": c.get("distinct_settled_tickers"),
        "cross_checks": checks,
        "reproduce_commands": list(REPRODUCE_COMMANDS),
    }
    payload["payload_sha256"] = fingerprint(payload)
    return payload


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def _strategies_table(payload: dict) -> list[str]:
    lines = [
        "### Strategies ranked by ROI (1 contract per signal)",
        "",
        "| # | Strategy | n | W/L | Win rate | 95% CI | Net | Staked | ROI | p | Verdict |",
        "|---:|---|---:|---|---:|---|---|---:|---:|---:|---|",
    ]
    for r in payload.get("strategies", []):
        ci = r.get("win_rate_ci") or [None, None]
        lines.append(
            f"| {r.get('rank')} | `{_cell(r.get('group'))}` | {r.get('n')} | "
            f"{r.get('wins')}/{r.get('losses')} | "
            f"{100 * r['win_rate']:.1f}% | [{100 * ci[0]:.0f}–{100 * ci[1]:.0f}%] | "
            f"{_usd(r.get('pnl_usd'))} | {_usd(r.get('staked_usd'), signed=False)} | "
            f"{_pct(r.get('roi'))} | {_num(r.get('p_value'), 3)} | {_cell(r.get('verdict'))} |"
            if r.get("win_rate") is not None and ci[0] is not None else
            f"| {r.get('rank')} | `{_cell(r.get('group'))}` | {r.get('n')} | — | — | — | "
            f"{_usd(r.get('pnl_usd'))} | {_usd(r.get('staked_usd'), signed=False)} | {_pct(r.get('roi'))} | — | {_cell(r.get('verdict'))} |"
        )
    return lines


def _signals_table(payload: dict, top_n: int) -> list[str]:
    lines = [
        "### Best individual signals by ROI",
        "",
        "_Highest return per dollar staked. Cheap winning longshots always top this "
        "table — read the Net column, not just the ROI column._",
        "",
        "| Signal | Ticker | Decision | Gates | Entry | Outcome | Net | ROI |",
        "|---:|---|:---:|---:|---:|---|---:|---:|",
    ]
    for s in payload.get("best_signals", [])[:top_n]:
        lines.append(
            f"| #{s.get('signal_id')} | `{_cell(s.get('ticker'))}` | "
            f"{_cell(s.get('decision'))} | {s.get('gates_passed')}/{s.get('gates_total')} | "
            f"${float(s.get('price_usd') or 0):.2f} | {'WIN' if s.get('won') else 'loss'} | "
            f"{_usd(s.get('pnl_usd'))} | {_pct(s.get('roi'))} |"
        )
    return lines


def render_block(payload: dict, standalone: bool = False) -> str:
    """Render the front-door markdown (README block or standalone page)."""
    u = payload.get("universe", {})
    canon = payload.get("canonical_1contract", {})
    rec = payload.get("recorded_demo_trades", {})
    ladder = payload.get("ladder_stored_bet") or {}
    dedup = payload.get("dedup_first_per_ticker", {})
    cal = payload.get("calibration") or {}
    top_n = 10 if standalone else 5

    lines: list[str] = []
    if standalone:
        lines += [
            "# ROI — simple version (front door)",
            "",
            f"_Generated {payload.get('generated_at', '')} by "
            "`savehumanity/roi_simple__shbd8d5c86.py` from the three published ROI "
            "payloads below. Kalshi **demo only** — no real money, no orders from this page._",
            "",
        ]
    else:
        lines += [BEGIN_MARKER, "", "## ROI at a glance — start here", ""]

    rec_roi = "—" if rec.get("roi_pct") is None else f"{rec['roi_pct']:+.1f}%"
    lad_roi = "—" if ladder.get("roi_pct") is None else f"{ladder['roi_pct']:+.1f}%"

    lines += [
        f"**Bottom line.** {payload.get('headline_sentence', '')}",
        "",
        "| Resolved signals | Pending | Excluded (synthetic) | Net P&L (1-contract) | Staked | ROI | p | Verdict |",
        "|---:|---:|---:|---:|---:|---:|---:|---|",
        f"| {canon.get('n')} | {u.get('pending')} | {u.get('excluded_synthetic')} | "
        f"{_usd(canon.get('net_usd'))} | {_usd(canon.get('staked_usd'), signed=False)} | {_pct(canon.get('roi'))} | "
        f"{_num(canon.get('p_value'), 3)} | {_cell(canon.get('verdict'))} |",
        "",
        f"Universe: **{u.get('signals_total')} stored signals** → {u.get('resolved')} resolved "
        f"(across {payload.get('distinct_settled_games')} distinct games / "
        f"{payload.get('distinct_settled_tickers')} tickers), {u.get('pending')} pending "
        f"settlement, {u.get('excluded_synthetic')} synthetic fixtures excluded. "
        f"First-signal-per-ticker de-duplication: n={dedup.get('n_tickers')}, "
        f"net {_usd(dedup.get('net_usd'))} on {_usd(dedup.get('staked_usd'), signed=False)} staked "
        f"(ROI {_pct(dedup.get('roi'))}) — the honest independent-evidence count.",
        "",
        "### Which \"ROI\" is which (they are never blended)",
        "",
        "| Label | n | Net $ | ROI | What it means |",
        "|---|---:|---:|---:|---|",
        f"| Recorded demo trades (R1) | {rec.get('n')} | {_usd(rec.get('net_usd'))} | "
        f"{rec_roi} | Actual closed demo trades with stored exit PnL. Tiny n. |",
        f"| Canonical 1-contract replay | {canon.get('n')} | {_usd(canon.get('net_usd'))} | {_pct(canon.get('roi'))} | **The ranking rule below:** 1 contract at the recorded price, held to verified settlement, net of the published taker fee. |",
        f"| Stored-BET ladder replay (R3) | {ladder.get('n')} | {_usd(ladder.get('net_pnl_usd'))} | "
        f"{lad_roi} | What the system's own BET picks would have returned under the 1-unit staking ladder. |",
        "| Model-implied (R6) | — | — | — | Frozen model probabilities × EV, **no outcomes. Not profit.** Hypothesis ranking only: `reports/STRATEGY_LEADERBOARD.md`. |",
        "",
    ]
    lines += _strategies_table(payload)
    lines += [""]
    lines += _signals_table(payload, top_n)
    lines += [""]

    if standalone:
        # Gate-count table (does more gates -> better ROI?)
        lines += [
            "### ROI by validation gates passed",
            "",
            "_If gates work, ROI should rise with the count. It does not have to — this is the test._",
            "",
            "| Gates | n | W/L | Win rate | Net | Staked | ROI | Verdict |",
            "|---|---:|---|---:|---:|---:|---:|---|",
        ]
        for r in payload.get("by_gate_count", []):
            wr = "—" if r.get("win_rate") is None else f"{100 * r['win_rate']:.1f}%"
            lines.append(
                f"| `{_cell(r.get('group'))}` | {r.get('n')} | {r.get('wins')}/{r.get('losses')} | "
                f"{wr} | {_usd(r.get('pnl_usd'))} | {_usd(r.get('staked_usd'), signed=False)} | "
                f"{_pct(r.get('roi'))} | {_cell(r.get('verdict'))} |")
        lines += ["", "### Which single gates discriminate?", "",
                  "_ROI edge = ROI when the gate passed minus ROI when it failed._", "",
                  "| Gate | Passed n | ROI passed | Failed n | ROI failed | ROI edge | Reading |",
                  "|---|---:|---:|---:|---:|---:|---|"]
        for g in payload.get("gate_diagnostics", []):
            passed = g.get("passed") or {}
            failed = g.get("failed") or {}
            lines.append(
                f"| `{_cell(g.get('gate'))}` | {g.get('n_passed')} | {_pct(passed.get('roi'))} | "
                f"{g.get('n_failed')} | {_pct(failed.get('roi'))} | "
                f"{_pct(g.get('roi_edge_when_passed'))} | {_cell(g.get('note'))} |")
        lines += ["", "### Did the trade/no-trade filter help? (BET vs REJECT)", "",
                  "| Decision | n | W/L | Net | Staked | ROI | Verdict |",
                  "|---|---:|---|---:|---:|---:|---|---|"]
        for r in payload.get("by_decision", []):
            lines.append(
                f"| `{_cell(r.get('group'))}` | {r.get('n')} | {r.get('wins')}/{r.get('losses')} | "
                f"{_usd(r.get('pnl_usd'))} | {_usd(r.get('staked_usd'), signed=False)} | {_pct(r.get('roi'))} | "
                f"{_cell(r.get('verdict'))} |")
        # Categories
        lines += ["", "### Categories: scored vs waiting", "",
                  "| Category | Resolved signals | ROI | Pending | Settled markets in DB | State |",
                  "|---|---:|---:|---:|---:|---|"]
        for cat in payload.get("categories", []):
            lines.append(
                f"| `{_cell(cat.get('category'))}` | {cat.get('resolved')} | "
                f"{_pct(cat.get('roi'))} | {cat.get('pending')} | "
                f"{cat.get('settled_markets_in_db')} | {_cell(cat.get('coverage_gap'))} |")
        lines += [""]
        if cal:
            lines += [
                "### Did the model beat the price?",
                "",
                f"Model Brier {_num(cal.get('brier_model'), 4)} vs market "
                f"{_num(cal.get('brier_market'), 4)}; log-loss "
                f"{_num(cal.get('logloss_model'), 4)} vs {_num(cal.get('logloss_market'), 4)} "
                f"on n={cal.get('n')} — the model was marginally better calibrated than the "
                "price, yet fees and paying above the model's edge still left net ROI negative.",
                "",
            ]

    # Cross-checks + reproduce (both renderings)
    lines += [
        "### Cross-check: three independent implementations agree?",
        "",
        "| Check | Values | Agree? |",
        "|---|---|:---:|",
    ]
    for chk in payload.get("cross_checks", []):
        vals = "; ".join(f"{k}={v}" for k, v in (chk.get("values") or {}).items())
        lines.append(f"| {_cell(chk.get('check'))} | {_cell(vals)} | {'YES' if chk.get('agree') else '**NO**'} |")
    lines += [
        "",
        "**Reproduce everything above with one command** (read-only, no network, no keys):",
        "",
        "```bash",
        "python3 -m savehumanity.roi_simple__shbd8d5c86 --check   # this page + all 3 underlying systems",
        "python3 -m savehumanity.signal_roi --explain <signal id>  # trace any single row by hand",
        "```",
        "",
        f"_Numbers fingerprint `{(payload.get('payload_sha256') or '')[:16]}…` "
        f"(payload `data/roi_simple__shbd8d5c86.json`; standalone page "
        f"`reports/ROI_SIMPLE.md`). Full tables, price-band and "
        f"worst-signal detail: `reports/SIGNAL_ROI_RANKING.md`; ladder economics: "
        f"`reports/ROI_ANALYSIS.md`; flat-stake snapshot ranking: `reports/ROI_RANKING.md`. "
        f"Groups under 30 resolved signals are labelled NO EVIDENCE / DIRECTIONAL and never "
        f"top a ranking — a lucky longshot cannot win this board._",
    ]
    if standalone:
        lines += [
            "",
            "## Inputs (published fingerprints)",
            "",
            f"- signal_roi result fingerprint: `{(payload['inputs']['signal_roi'].get('result_fingerprint') or '')[:16]}…`",
            f"- ladder-replay payload sha256: `{(payload['inputs']['ladder_replay'].get('payload_sha256') or '')[:16]}…`",
            f"- flat-stake snapshot sha256: `{(payload['inputs']['flat_stake'].get('snapshot_sha256') or '')[:16]}…`",
            f"- front-door payload sha256: `{payload.get('payload_sha256')}`",
        ]
    else:
        lines += ["", END_MARKER]
    return "\n".join(lines) + "\n"


def inject_readme_block(readme_text: str, block: str) -> str:
    """Replace the generated block in README text, or insert it after the intro.

    Insertion point: immediately before the first ``## `` session heading that
    follows the title/intro blockquote, so ROI is the first content section.
    Idempotent: injecting twice yields the same text as injecting once.
    """
    if BEGIN_MARKER in readme_text and END_MARKER in readme_text:
        head, rest = readme_text.split(BEGIN_MARKER, 1)
        _, tail = rest.split(END_MARKER, 1)
        # Canonical separator: exactly one blank line after the block.
        # (Without normalising this, every regeneration adds a blank line.)
        if tail.strip():
            return head + block + "\n" + tail.lstrip("\n")
        return head + block + tail
    lines = readme_text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("## ") and i >= 2:
            return "".join(lines[:i]) + block + "\n" + "".join(lines[i:])
    return readme_text + "\n" + block


def extract_readme_block(readme_text: str) -> str | None:
    if BEGIN_MARKER not in readme_text or END_MARKER not in readme_text:
        return None
    start = readme_text.index(BEGIN_MARKER)
    end = readme_text.index(END_MARKER) + len(END_MARKER)
    return readme_text[start:end] + "\n"


def _normalize(text: str) -> str:
    """Strip volatile generated-at stamps for drift comparison."""
    out = []
    for line in text.splitlines():
        if line.startswith("_Generated "):
            out.append("_Generated <VOLATILE>")
        else:
            out.append(line)
    return "\n".join(out).strip()


# ---------------------------------------------------------------------------
# IO / CLI
# ---------------------------------------------------------------------------

def load_payloads(a_path: Path = A_JSON, c_path: Path = C_JSON,
                  b_path: Path = B_JSON,
                  b_snapshot_path: Path = B_SNAPSHOT_MANIFEST,
                  b_ranking_manifest_path: Path = B_RANKING_MANIFEST) -> dict:
    def _load(p: Path) -> dict:
        return json.loads(Path(p).read_text(encoding="utf-8"))

    return build_payload(
        _load(a_path), _load(c_path), _load(b_path), _load(b_snapshot_path),
        _load(b_ranking_manifest_path) if Path(b_ranking_manifest_path).exists() else None)


def write_outputs(payload: dict, md_path: Path, json_path: Path,
                  readme_path: Path | None = None) -> dict:
    md_path = Path(md_path)
    json_path = Path(json_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(render_block(payload, standalone=True), encoding="utf-8")
    json_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    readme_written = False
    if readme_path is not None and Path(readme_path).exists():
        readme = Path(readme_path).read_text(encoding="utf-8")
        Path(readme_path).write_text(
            inject_readme_block(readme, render_block(payload, standalone=False)),
            encoding="utf-8")
        readme_written = True
    return {"md": str(md_path), "json": str(json_path), "readme": readme_written}


def check_outputs(payload: dict, md_path: Path, json_path: Path,
                  readme_path: Path | None = None) -> list[str]:
    """Return a list of drift failures (empty = reproduced)."""
    failures: list[str] = []
    json_path = Path(json_path)
    if not json_path.exists():
        return [f"front-door payload missing: {json_path}"]
    committed = json.loads(json_path.read_text(encoding="utf-8"))
    if committed.get("payload_sha256") != payload.get("payload_sha256"):
        failures.append(
            f"payload fingerprint drift: committed {committed.get('payload_sha256')} "
            f"!= recomputed {payload.get('payload_sha256')}")
    md_path = Path(md_path)
    if not md_path.exists():
        failures.append(f"standalone page missing: {md_path}")
    elif _normalize(md_path.read_text(encoding="utf-8")) != \
            _normalize(render_block(payload, standalone=True)):
        failures.append(f"standalone page drift: {md_path}")
    if readme_path is not None and Path(readme_path).exists():
        block = extract_readme_block(Path(readme_path).read_text(encoding="utf-8"))
        if block is None:
            failures.append(f"README ROI front-door block missing (no markers) in {readme_path}")
        elif _normalize(block) != _normalize(render_block(payload, standalone=False)):
            failures.append(f"README ROI front-door block drift in {readme_path}")
    return failures


SUBCHECKS = [
    ("signal_roi --verify (1-contract, from DB)",
     [sys.executable, "-m", "savehumanity.signal_roi", "--verify"]),
    ("roi_rank__sh6cae3694 --check (ladder replay, from DB)",
     [sys.executable, "-m", "savehumanity.roi_rank__sh6cae3694", "--check"]),
    ("roi_rank rank --check (flat-stake, from snapshot)",
     [sys.executable, "-m", "savehumanity.roi_rank", "rank", "--check"]),
]


def run_subchecks() -> list[tuple[str, int]]:
    results = []
    for label, cmd in SUBCHECKS:
        proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
        results.append((label, proc.returncode))
        tail = (proc.stdout or "") + (proc.stderr or "")
        print(f"  [{'PASS' if proc.returncode == 0 else 'FAIL'}] {label}")
        for line in tail.strip().splitlines()[-3:]:
            print(f"         {line}")
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="ROI front door: clear tables at the top of the repo, one "
                    "reproduce command covering all three ROI systems.")
    ap.add_argument("--md", type=Path, default=OUT_MD)
    ap.add_argument("--json", type=Path, default=OUT_JSON)
    ap.add_argument("--readme", type=Path, default=README)
    ap.add_argument("--a-json", type=Path, default=A_JSON)
    ap.add_argument("--c-json", type=Path, default=C_JSON)
    ap.add_argument("--b-json", type=Path, default=B_JSON)
    ap.add_argument("--check", action="store_true",
                    help="verify committed page/README/payload and (unless "
                         "--skip-subchecks) all three underlying ROI systems")
    ap.add_argument("--skip-subchecks", action="store_true",
                    help="--check only at payload/page/README level (faster; unit tests)")
    args = ap.parse_args(argv)

    payload = load_payloads(args.a_json, args.c_json, args.b_json)

    if args.check:
        failures = check_outputs(payload, args.md, args.json, args.readme)
        print("== front-door payload/page/README ==")
        if failures:
            for f in failures:
                print(f"  [FAIL] {f}")
        else:
            print("  [PASS] payload, reports/ROI_SIMPLE.md and README block reproduce")
        if not args.skip_subchecks:
            print("== underlying ROI systems ==")
            for label, code in run_subchecks():
                if code != 0:
                    failures.append(f"subcheck failed: {label} (exit {code})")
        if failures:
            print("ROI FRONT DOOR: DRIFT DETECTED")
            print("Regenerate with: python3 -m savehumanity.roi_simple__shbd8d5c86")
            return 1
        print(f"ROI FRONT DOOR REPRODUCED (payload sha256 {payload['payload_sha256'][:16]}…)")
        return 0

    out = write_outputs(payload, args.md, args.json, args.readme)
    canon = payload["canonical_1contract"]
    print(f"wrote {out['md']}")
    print(f"wrote {out['json']}")
    print(f"README block updated: {out['readme']}")
    print(f"resolved={canon.get('n')} net={canon.get('net_usd')} "
          f"roi={canon.get('roi')} payload_sha256={payload['payload_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
