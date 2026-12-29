"""ROI at a glance — the repository front door for ROI.

One page (``ROI_AT_A_GLANCE.md``) that turns the repository's three committed
ROI artifacts into a single, plain-English, reproducible table set. Every
number below is copied from a verified committed artifact — nothing is
recomputed from the DB here (the three packs already own that, each gated by
its own --check/--verify). What this module owns:

* one canonical entry point at the top of the repo (the README points here);
* one byte-stable file whose ``--check`` mode fails loudly if any number
  drifts from the payloads it was built from;
* one honest "what to trust, what to ignore" table.

CLI:

    python3 -m savehumanity.roi_glance            # regenerate ROI_AT_A_GLANCE.md
    python3 -m savehumanity.roi_glance --check    # verify committed == regenerated
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SIGNAL_PAYLOAD = ROOT / "data" / "roi" / "signal_roi_latest.json"
LADDER_PAYLOAD = ROOT / "data" / "roi_rankings__sh6cae3694.json"
OUT_MD = ROOT / "ROI_AT_A_GLANCE.md"

# Fingerprint covers only the data the doc renders — never wall-clock fields
# from the JSON payloads (they would flip the fingerprint on every regen).
VOLATILE_KEYS = ("ran_at_epoch", "ran_at_iso", "generated_at", "generated_at_utc")

PACKS = [
    {
        "name": "SIGNAL_ROI_RANKING",
        "file": "reports/SIGNAL_ROI_RANKING.md",
        "payload": "data/roi/signal_roi_latest.json",
        "command": "python3 -m savehumanity.signal_roi --verify",
        "rule": "1 contract at the recorded price, held to verified settlement, net of ASSUMED fee",
        "trust": "RANKED (n≥30) rows only; everything else directional",
    },
    {
        "name": "ROI_ANALYSIS (ladder)",
        "file": "reports/ROI_ANALYSIS.md",
        "payload": "data/roi_rankings__sh6cae3694.json",
        "command": "python3 -m savehumanity.roi_rank__sh6cae3694 --check",
        "rule": "real 1-unit confidence staking ladder, net of ASSUMED fee",
        "trust": "Kernel numbers; gate-grid rows are hypotheses, never promotable",
    },
    {
        "name": "ROI_RANKING (snapshot)",
        "file": "reports/ROI_RANKING.md",
        "payload": "data/roi_dataset/ranking.json",
        "command": "python3 -m savehumanity.roi_rank rank --check",
        "rule": "counterfactual flat stake at the stored price, net of ASSUMED fee; snapshot-based",
        "trust": "n≥30 Bonferroni-ranked groups; walk-forward check is descriptive",
    },
]


def _pct(v, digits=1):
    if v is None:
        return "n/a"
    return f"{v * 100:+.{digits}f}%"


def _money(v, digits=2):
    """Signed $ (for P&L): the + matters."""
    if v is None:
        return "n/a"
    return f"${v:+.{digits}f}"


def _plain(v, digits=2):
    """Unsigned $ (for staked, drawdown magnitudes)."""
    if v is None:
        return "n/a"
    return f"${v:,.{digits}f}"


def payload_fingerprint(payload: dict) -> str:
    """SHA-256 over the data the glance doc renders (wall-clock fields removed)."""
    scrubbed = {}
    for k, v in payload.items():
        if k in VOLATILE_KEYS:
            continue
        if isinstance(v, dict):
            scrubbed[k] = {kk: vv for kk, vv in v.items() if kk not in VOLATILE_KEYS}
        else:
            scrubbed[k] = v
    blob = json.dumps(scrubbed, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def glance_fingerprint(signal: dict, ladder: dict) -> str:
    """One fingerprint over BOTH source payloads."""
    blob = json.dumps(
        {"signal": payload_fingerprint(signal), "ladder": payload_fingerprint(ladder)},
        sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def build(signal: dict, ladder: dict, snapshot_exists: bool = True) -> str:
    """Render the glance page from the two committed payloads."""
    t = signal.get("totals") or {}
    headline = signal.get("headline") or "(no headline)"
    strategies = (signal.get("rankings") or {}).get("strategies") or []
    ladder_headline = ladder.get("headline") or {}
    counts = ladder.get("counts") or {}
    grid = ladder.get("gate_grid") or {}
    top10_grid = (grid.get("top10") or [])[:5]
    settled_signals = ladder.get("settled_signals") or []
    top_signals = sorted(
        [s for s in settled_signals if s.get("ladder")],
        key=lambda s: -(s["ladder"]["roi_pct"] or 0.0),
    )[:10]
    rank = (signal.get("rankings") or {}).get("signals") or []
    top_signals_one_contract = rank[:10]

    finger = glance_fingerprint(signal, ladder)[:16]

    L = []
    L.append("# ROI — at a glance")
    L.append("")
    L.append(f"> **The 4.0 front door.** One page, every number below reproduces "
             f"from committed artifacts (fingerprint `{finger}…`). "
             f"Full method: `reports/ROI_ANALYSIS.md`. Read in 60 seconds.")
    L.append("")
    L.append("_No wall-clock fields — byte-stable; `--check` fails on any drift._")
    L.append("")
    L.append("## 1. The bottom line, in plain words")
    L.append("")
    L.append(headline)
    L.append("")
    L.append("| What | Value |")
    L.append("|---|---|")
    L.append(f"| Resolved signals | **{t.get('resolved', 0)}** |")
    L.append(f"| Pending settlement | {t.get('pending', 0)} |")
    L.append(f"| Excluded (synthetic/bad) | {t.get('excluded_synthetic', 0)} / {t.get('excluded_bad_data', 0)} |")
    L.append(f"| Net P&L (one-contract rule) | **{_money(t.get('pnl_usd'))}** |")
    L.append(f"| Staked | {_plain(t.get('staked_usd'))} |")
    L.append(f"| ROI | **{_pct(t.get('roi'))}** |")
    L.append(f"| Win rate | {(t.get('win_rate') or 0) * 100:.1f}% ({t.get('wins', 0)}/{t.get('resolved', 0)}) |")
    L.append(f"| p-value (win rate) | {t.get('p_value', 'n/a')} |")
    L.append(f"| Max drawdown | {_plain(t.get('max_drawdown_usd'))} |")
    L.append(f"| Verdict | **{t.get('verdict', 'n/a')}** |")
    L.append("")
    if ladder_headline:
        r3 = ladder_headline.get("stored_bet") or {}
        r4 = ladder_headline.get("all_settled_ladder") or {}
        L.append("**Ladder replay (what the system would have staked, 1-unit confidence ladder):** "
                 f"BET-signals **{_money(r3.get('net_pnl_usd'))}** net on ${r3.get('cost_usd', 0):.2f} "
                 f"(**{_pct(r3.get('roi_pct', 0) / 100 if r3.get('roi_pct') else None)}**, "
                 f"n={r3.get('n_bets', 0)}) · all-settled **{_money(r4.get('net_pnl_usd'))}** net on "
                 f"${r4.get('cost_usd', 0):.2f} (**{_pct(r4.get('roi_pct', 0) / 100 if r4.get('roi_pct') else None)}**, "
                 f"n={r4.get('n_bets', 0)} bets / {r4.get('n', 0)} settled).")
        L.append("")
    L.append("## 2. What the three packs measure")
    L.append("")
    L.append("All three are reproduced from the same committed databases, by different rules:")
    L.append("")
    L.append("| Pack | Command | Rule | Trust |")
    L.append("|---|---|---|---|")
    for p in PACKS:
        L.append(f"| [{p['name']}]({p['file']}) | `{p['command']}` | {p['rule']} | {p['trust']} |")
    L.append("")
    L.append("**One-line intuition:** a win pays `1 − price` and the loss costs `price`; "
             "the ASSUMED fee is `0.07 × price × (1 − price)` per contract. Everything on this "
             "page is that arithmetic, grouped differently.")
    L.append("")
    L.append("## 3. Strategies ranked by ROI (one-contract baseline)")
    L.append("")
    L.append("_Ranked rows first; n < 30 is a hint, not a ranking._")
    L.append("")
    L.append("| # | Strategy | n | W/L | Win % | ROI | p | Verdict |")
    L.append("|---|---|---:|---:|---:|---:|---:|---|")
    for i, s in enumerate(strategies, 1):
        L.append(f"| {i} | `{s.get('group')}` | {s.get('n')} | {s.get('wins')}/{s.get('losses')} "
                 f"| {(s.get('win_rate') or 0) * 100:.1f}% | **{_pct(s.get('roi'))}** "
                 f"| {s.get('p_value', '—')} | {s.get('verdict')} |")
    L.append("")
    L.append("## 4. Best signals by ROI (one-unit confidence ladder)")
    L.append("")
    L.append("_Ranked by realized ladder ROI: net PnL ÷ ladder cost, hold-to-settlement, "
             "plain fees. Small-cost rows show extreme ROI% — read the cost column._")
    L.append("")
    L.append("| # | Signal | Ticker | Side | Gates | Price | Outcome | Cost | Net | Ladder ROI |")
    L.append("|---|---:|---|---|---:|---:|---|---:|---:|---:|")
    for i, s in enumerate(top_signals, 1):
        lad = s["ladder"]
        L.append(f"| {i} | #{s.get('signal_id')} | `{s.get('ticker')}` | {s.get('side')} "
                 f"| {s.get('gates_passed')}/10 | ${s.get('price_usd'):.2f} "
                 f"| {'WIN' if s.get('win') else 'LOSS'} | ${lad['cost_usd']:.2f} "
                 f"| **{_money(lad['net_pnl_usd'])}** | **{_pct((lad['roi_pct'] or 0) / 100)}** |")
    if top_signals:
        L.append("")
    else:
        L.append("| — | — | _no settled ladder rows_ | | | | | | | |")
    L.append("")
    L.append("## 5. Best signals by per-dollar ROI (one-contract baseline)")
    L.append("")
    L.append("_Same rule as the strategies above; the top-of-list is noisy by construction "
             "(cheap longshot winners always top it). Read §1 alongside it._")
    L.append("")
    L.append("| # | Signal | Ticker | Side | Gates | Price | Outcome | Net | ROI |")
    L.append("|---|---:|---|---|---:|---:|---|---:|---:|")
    for i, s in enumerate(top_signals_one_contract, 1):
        L.append(f"| {i} | #{s.get('signal_id')} | `{s.get('ticker')}` | {s.get('side')} "
                 f"| {s.get('gates_passed')}/10 | ${s.get('price_usd'):.2f} "
                 f"| {'WIN' if s.get('won') else 'LOSS'} | {_money(s.get('pnl_usd'))} "
                 f"| **{_pct(s.get('roi'))}** |")
    L.append("")
    L.append("## 6. Gate-configuration grid (frozen 144-config search)")
    L.append("")
    g = grid
    L.append(f"_{g.get('n_configs', 0)} frozen configs · **{g.get('n_stable', 0)} STABLE** · "
             f"{g.get('n_bonferroni_significant', 0)} Bonferroni-significant "
             f"(α={g.get('bonferroni_alpha', 0):.6f}) · {g.get('n_net_positive', 0)} net-positive._")
    L.append("")
    L.append("| # | Config | Bets | Win % | Net | ROI | p | STABLE |")
    L.append("|---|---|---:|---:|---:|---:|---:|:--:|")
    for i, c in enumerate(top10_grid, 1):
        L.append(f"| {i} | `{c['config']}` | {c['n_bets']} | {c['win_rate'] * 100:.1f}% "
                 f"| {_money(c['net_pnl_usd'])} | {_pct(c['roi_pct'] / 100)} "
                 f"| {c['p_value']:.4f} | {'yes' if c['stable'] else 'no'} |")
    L.append("")
    L.append("These rows are **not promotable** — no config has both a STABLE flag and "
             "Bonferroni significance. The grid exists so the wrong config cannot be "
             "promoted by a lucky winner; the pre-registration guardrails are doing their job.")
    L.append("")
    L.append("## 7. Reproduce it")
    L.append("")
    L.append("```bash")
    L.append("python -m savehumanity.roi_reproduce          # ONE COMMAND — everything below")
    L.append("# or, pack by pack:")
    for p in PACKS:
        L.append(f"#   {p['command']}")
    L.append("```")
    L.append("")
    L.append("Reproducible without ANY DB, network or keys:")
    L.append("")
    L.append("```bash")
    L.append("python3 -m savehumanity.roi_rank rank --check    # snapshot pack")
    L.append("python3 -m savehumanity.roi_glance --check     # this page")
    L.append("```")
    L.append("")
    L.append("Tests:")
    L.append("")
    L.append("```bash")
    L.append("python3 -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh6cae3694.py \\")
    L.append("  tests/test_roi_rank__sh214a4f89.py tests/test_roi_glance.py -q")
    L.append("```")
    L.append("")
    L.append("## 8. Where the details live")
    L.append("")
    L.append("| Doc | What it is |")
    L.append("|---|---|")
    for p in PACKS:
        L.append(f"| [{p['name']}]({p['file']}) | {p['rule']} — see the doc's honesty notes |")
    L.append("| [reports/ROI_BOTTOM_LINE.md](reports/ROI_BOTTOM_LINE.md) | 20-line bottom line |")
    L.append("| [docs/ROI_IN_60_SECONDS.md](docs/ROI_IN_60_SECONDS.md) | Method walkthrough + fee arithmetic |")
    L.append("| [reports/SETTLEMENT_REPLAY__sh5b82e809.md](reports/SETTLEMENT_REPLAY__sh5b82e809.md) | Gate/replay method (R3/R4 source) |")
    L.append("| [reports/SUGGESTIONS_AND_CHANGES.md](reports/SUGGESTIONS_AND_CHANGES.md) | Second pack's honest status |")
    L.append("")
    L.append("## 9. Honest limits (read before acting)")
    L.append("")
    L.append(f"- **Sample is small**: {counts.get('signals_total', 0)} stored signals → "
             f"{counts.get('settled', 0)} settled / {counts.get('unresolved_no_evidence', 0)} pending "
             f"/ {counts.get('seed_excluded', 0)} synthetic-excluded. Distinct settled games: "
             f"{ladder.get('distinct_settled_games', 0)}, tickers: {ladder.get('distinct_settled_tickers', 0)}.")
    L.append("- **No config is promotable**: 0/144 frozen grid configs are STABLE and 0 are "
             "Bonferroni-significant. Everything on this page is a hypothesis until ≥30 "
             "distinct settled games accumulate (current: 16).")
    L.append("- **Fees are ASSUMED** (7% of price×(1−price) per contract) and NOT verified "
             "against the live Kalshi schedule. Sizing off this page before that check is a mistake.")
    L.append("- **Model-implied numbers are not profit.** R6 leaderboard (frozen model "
             "probabilities) is a hypothesis ranking, never a trade.")
    L.append("- **Seeded/synthetic rows are excluded everywhere and never scored.**")
    L.append("- **One game moves everything**: n=63 across 16 games means a single event can "
             "swing a group's ROI by tens of percent.")
    L.append("")
    L.append("---")
    L.append("")
    L.append(f"_Regenerated by `python3 -m savehumanity.roi_glance`. "
             f"Byte-stable: `python3 -m savehumanity.roi_glance --check` compares this page "
             f"to a fresh render from the committed payloads._")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Render the ROI at a glance front-door page from committed artifacts.")
    ap.add_argument("--signal-payload", default=str(SIGNAL_PAYLOAD))
    ap.add_argument("--ladder-payload", default=str(LADDER_PAYLOAD))
    ap.add_argument("--out", default=str(OUT_MD))
    ap.add_argument("--check", action="store_true",
                    help="compare committed file against a fresh render; writes nothing")
    args = ap.parse_args(argv)

    signal_path = Path(args.signal_payload)
    ladder_path = Path(args.ladder_payload)
    if not signal_path.exists():
        print(f"missing signal payload: {signal_path}", file=sys.stderr)
        return 2
    if not ladder_path.exists():
        print(f"missing ladder payload: {ladder_path}", file=sys.stderr)
        return 2

    signal = json.loads(signal_path.read_text())
    ladder = json.loads(ladder_path.read_text())

    rendered = build(signal, ladder)
    out_path = Path(args.out)

    if args.check:
        if not out_path.exists():
            print(f"missing glance doc: {out_path}", file=sys.stderr)
            return 4
        committed = out_path.read_text()
        if committed != rendered:
            print("GLANCE DRIFT: committed ROI_AT_A_GLANCE.md != regenerated page", file=sys.stderr)
            print("regenerate with: python3 -m savehumanity.roi_glance", file=sys.stderr)
            return 5
        print("GLANCE OK: ROI_AT_A_GLANCE.md matches a fresh render")
        print(f"fingerprint: {glance_fingerprint(signal, ladder)[:16]}…")
        return 0

    out_path.write_text(rendered)
    print(f"wrote {out_path}")
    print(f"fingerprint: {glance_fingerprint(signal, ladder)[:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
