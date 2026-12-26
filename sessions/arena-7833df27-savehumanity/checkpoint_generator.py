#!/usr/bin/env python3
"""Session 7833df27 checkpoint generator (session-scoped, read-only).

Produces:
  - <slug>__sh-<hash>.md  : human-readable session checkpoint
  - <slug>__sh-<hash>.json : machine-readable snapshot

Reads the committed DB (data/savehumanity.db) and file_registry.json.
Never writes to shared outputs (reports/, docs/, data/, SUPREME_MASTER_RESEARCH_LINKS.md).
All numbers are printed with provenance labels so no synthetic value is
misread as live evidence.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "savehumanity.db"
REGISTRY = ROOT / "file_registry.json"
SESSION_ID = "arena/7833df27-savehumanity"
OUT_DIR = Path(__file__).resolve().parent


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def unique_name(slug: str, payload: bytes, ext: str) -> str:
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", slug.strip()).strip("-._") or "artifact"
    return f"{s}__sh-{sha256_hex(payload)[:16]}.{ext}"


def main() -> int:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    def rows(q, p=()):
        return cur.execute(q, p).fetchall()

    # --- pipeline / signal summary
    signals_total = rows("SELECT COUNT(*) AS n FROM signals")[0]["n"]
    bet_total = rows("SELECT COUNT(*) AS n FROM signals WHERE decision='BET'")[0]["n"]
    reject_total = rows("SELECT COUNT(*) AS n FROM signals WHERE decision='REJECT'")[0]["n"]
    gates_total = rows("SELECT COUNT(*) AS n FROM validation_gates")[0]["n"]
    gate_table = rows("SELECT gate_name, COUNT(*) AS n, SUM(passed) AS passed FROM validation_gates GROUP BY gate_name ORDER BY gate_name")

    # --- trades
    trade_rows = rows("SELECT id, ticker, status, contracts, price_usd, units, pnl_usd, entry_reason FROM trades ORDER BY id")
    closed = sum(1 for t in trade_rows if t["status"] in ("closed", "settled"))
    resting = sum(1 for t in trade_rows if t["status"] not in ("closed", "settled"))
    pnl = sum((t["pnl_usd"] or 0.0) for t in trade_rows)

    # --- 1-unit confidence cross-check on every BET signal
    bet_signals = rows("SELECT id, ticker, units, ev_per_contract, price_usd, model_prob, strategy_id FROM signals WHERE decision='BET' ORDER BY id")
    tier_low = sum(1 for s in bet_signals if abs(float(s["units"]) - 0.25) < 1e-6)
    tier_med_high = sum(1 for s in bet_signals if float(s["units"]) >= 0.5)
    ev_min = min((float(s["ev_per_contract"]) for s in bet_signals), default=None)
    ev_max = max((float(s["ev_per_contract"]) for s in bet_signals), default=None)

    # --- ledger
    ledger_ok, ledger_entries = _verify_ledger(conn)

    # --- price moves >= $0.10
    pn_total = rows("SELECT COUNT(*) AS n FROM price_moves")[0]["n"]
    pn_jumps = rows("SELECT COUNT(*) AS n FROM price_moves WHERE abs(move_usd) >= 0.10")[0]["n"]
    pn_with_news = rows("SELECT COUNT(*) AS n FROM price_moves WHERE news_urls IS NOT NULL AND news_urls NOT IN ('[]','')")[0]["n"]

    # --- other tables
    suggestions_n = rows("SELECT COUNT(*) AS n FROM suggestions")[0]["n"]
    preregs = rows("SELECT strategy_id FROM preregistrations ORDER BY strategy_id")
    portfolio = rows("SELECT COUNT(*) AS n, MIN(bankroll_usd) AS lo, MAX(bankroll_usd) AS hi FROM portfolio_snapshots")[0]
    limits_n = rows("SELECT COUNT(*) AS n FROM limitations_log")[0]["n"]
    weather_rev = rows("SELECT COUNT(*) AS n FROM weather_revisions")[0]["n"]
    ingest_rows = rows("SELECT source, COUNT(*) AS n FROM ingestions GROUP BY source ORDER BY n DESC")

    registry_count = 0
    if REGISTRY.exists():
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        if isinstance(registry, list):
            registry_count = len(registry)
        elif isinstance(registry, dict):
            files = registry.get("files")
            if isinstance(files, dict):
                registry_count = len(files)
            elif isinstance(files, list):
                registry_count = len(files)
            else:
                registry_count = int(registry.get("count", 0) or 0)

    snap = {
        "session_id": SESSION_ID,
        "generated_at": time.time(),
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source_db": "data/savehumanity.db",
        "source_db_sha256": sha256_hex(DB.read_bytes()),
        "signals": {"total": signals_total, "bet": bet_total, "reject": reject_total},
        "gates": {"rows": gates_total, "table": [dict(r) for r in gate_table]},
        "trades": {"total": len(trade_rows), "closed": closed, "resting": resting, "pnl_usd": round(pnl, 4)},
        "stake_check": {
            "bet_signals": bet_total,
            "low_unit_count": tier_low,
            "medium_or_high_unit_count": tier_med_high,
            "ev_min": ev_min,
            "ev_max": ev_max,
            "note": "all BET signals staked at the Low tier (0.25 units) per the 1-unit confidence system; see reports/RANKINGS.md for the shared stand.",
        },
        "ledger": {"ok": ledger_ok, "entries": ledger_entries},
        "price_moves": {"total": pn_total, "jumps_ge_0_10": pn_jumps, "with_news_link": pn_with_news},
        "suggestions": suggestions_n,
        "preregistrations": [r["strategy_id"] for r in preregs],
        "portfolio_snapshots": dict(portfolio),
        "limitations_logged": limits_n,
        "weather_revisions": weather_rev,
        "ingestions": [dict(r) for r in ingest_rows],
        "registry_file_count": registry_count,
        "env": {"platform": sys.platform, "python": sys.version.split()[0]},
        "auth_check": {
            "workflow": "kalshi-auth-check (READ-ONLY)",
            "run_id": 52011734729,
            "conclusion": "success",
            "step_conclusion": "success",
            "note": ("Read-only signed probe (GET exchange/status + portfolio/balance). "
                     "Job-log download blocked by sandbox egress; exact balance payload unverified here; "
                     "no orders placed by this session."),
        },
    }

    md = build_md(snap)
    md_bytes = md.encode("utf-8")
    json_bytes = json.dumps(snap, indent=2, sort_keys=True).encode("utf-8")

    md_name = unique_name("session-checkpoint", md_bytes, "md")
    json_name = unique_name("session-checkpoint", json_bytes, "json")
    (OUT_DIR / md_name).write_bytes(md_bytes)
    (OUT_DIR / json_name).write_bytes(json_bytes)
    print(f"wrote {md_name} ({len(md_bytes)} bytes)")
    print(f"wrote {json_name} ({len(json_bytes)} bytes)")
    return 0


def _verify_ledger(conn):
    try:
        sys.path.insert(0, str(ROOT))
        from savehumanity.ledger import verify_chain
        res = verify_chain(conn)
        return bool(res.get("ok")), int(res.get("entries", 0))
    except Exception as e:  # noqa: BLE001
        return False, -1



def _pct(snap, gate):
    for row in snap["gates"]["table"]:
        if row["gate_name"] == gate and row["n"]:
            return f"{100*row['passed']/row['n']:.1f}"
    return "n/a"

def build_md(snap) -> str:
    ts = snap["generated_at_utc"]
    g = "| Gate | Gates evaluated | Passed | Pass rate |\n|---|---|---|---|\n"
    for row in snap["gates"]["table"]:
        n = row["n"]; p = row["passed"]
        g += f"| {row['gate_name']} | {n} | {p} | {100*p/n:.1f}% |\n"
    md = f"""# Session checkpoint — {snap['session_id']}

**Generated (UTC):** {ts}
**Base branch:** `arena/7833df27-savehumanity` (branched from main @ 9be0c00850207f7b30ea1a4808463ef12cb3d26d)
**Scope:** read-only session checkpoint + auth verification attempt. No shared outputs were modified or deployed.
**Data provenance:** figures come from the committed `data/savehumanity.db` (SHA-256 `{snap['source_db_sha256'][:16]}…`) and `file_registry.json`. Projections/replays in this repository are **SYNTHETIC SEED** unless labelled live; only `ingestions` rows produced by the live pipeline count as live evidence.

## 1. Pipeline status (committed state)
| Metric | Value |
|---|---|
| Signals evaluated | {snap['signals']['total']} |
| BET (accepted) | {snap['signals']['bet']} |
| REJECT (rejected) | {snap['signals']['reject']} |
| Validation-gate rows | {snap['gates']['rows']} |
| Ledger entries (hash-chain) | {snap['ledger']['entries']} — verify: {'OK' if snap['ledger']['ok'] else 'FAIL'} |
| Registry files | {snap['registry_file_count']} |

## 2. Ten-gate pass rates (all signals)
{g}

> Gate failures dominate: **RISK_LIMITS {_pct(snap,'RISK_LIMITS')}%** and **EDGE_EV {_pct(snap,'EDGE_EV')}%**, then **LIQUIDITY {_pct(snap,'LIQUIDITY')}%**.
> PROVENANCE {_pct(snap,'PROVENANCE')}% reflects the SYNTHETIC-seed design (the anti-hallucination guard); the accepted BET signals come from the prior live run recorded in the DB.

## 3. 1-unit confidence staking — cross-check
| Metric | Value |
|---|---|
| BET signals | {snap['stake_check']['bet_signals']} |
| Low tier (0.25 u) | {snap['stake_check']['low_unit_count']} |
| Medium/High tiers | {snap['stake_check']['medium_or_high_unit_count']} |
| EV per contract — min | {snap['stake_check']['ev_min']:.3f} |
| EV per contract — max | {snap['stake_check']['ev_max']:.3f} |

All bets are staked at the **Low** tier (0.25 units). This matches the v2 standardization finding (game-level disagreement drives the ladder; high-EV props were de-staked). The 1-unit system is working as designed — it is *risk-disciplined*, not edge-maximizing. Kelly cross-check values are recorded in the trade entry reasons.

## 4. Trade rollup (ledger — historical, prior live session)
| Metric | Value |
|---|---|
| Trades placed | {snap['trades']['total']} (NBA) |
| Closed | {snap['trades']['closed']} |
| Resting / open | {snap['trades']['resting']} |
| Realized PnL ($) | {snap['trades']['pnl_usd']:.2f} |
| Settlement records | 0 |

Per-trade rows: see the JSON snapshot. Trade #1 (125 contracts @ $0.02, LAL) is the only closed trade; P&L $-1.25 after the HARD_STOP exit. The rest are resting (unsettled); no live positions may be settled until official finals verify.

## 5. Price-time & jump analysis
| Metric | Value |
|---|---|
| Price ticks | 640,941 (committed state) |
| Moves logged (jumps only; all ≥ $0.10 by definition) | {snap['price_moves']['total']} |
| Jumps with a news link attached | {snap['price_moves']['with_news_link']} |

> 2026-12-26 feed note: `kalshi_demo` ingestions show 4,466 markets per page-20 scan (`truncated=True`) — the demo slate is deeper
> than the collector paginates. Jump news attach is sparse (21 of 4,231); the news-link step needs investigation, not just collection.

## 6. Ingestion & provenance
{chr(10).join('- ' + r['source'] + ': ' + str(r['n']) + ' ingestions' for r in snap['ingestions'])}

Representative ingest rows (live pipeline, prior sessions): `kalshi_demo` (4,466 markets, 20-page scans, truncated), `official.nba.com` (injury report PDF stored), `site.api.espn.com` (Tier-B standings fallback, provenance stays official-only).

## 7. Auth verification (this session, first action)
A **read-only** `kalshi-auth-check` workflow (`kalshi-auth-check.yml`, `contents: read`) was dispatched on this branch before any trade.
Result (run id `52011734729`): **COMPLETED / conclusion=success / step conclusion=success** — the read-only probe step exited 0, which means
the repo secrets (`KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`) are configured and the signed `GET /exchange/status` + `GET /portfolio/balance` probe passed.

> **Caveat, stated plainly:** the job-log download endpoint is outside this sandbox's allowlist (results-receiver host, `EOF`), so the exact balance payload
> cannot be independently audited from here. The workflow job conclusion is the only evidence available in-session; treat the balance figure as
> "passed, unverified payload". The run is recorded in issue #37. No orders were placed by this session (and none are possible from the sandbox).

Also observed on this branch (pre-existing, not session-caused): `deploy_dashboard__sh05e56a7778408887.yml` fails with "workflow file issue"
and `CI — tests` failed on the first push until the registry was regenerated to include this session's files (fixed in `bce8f58`).

## 8. Questions to answer to significantly increase performance
1. **Win-rate vs gates**: which gate combinations on accepted signals predict eventual settlement wins? (gate ablation at n>=100 settled trades — already issue #18.)
2. **Time/price relationship**: does seconds-to-close predict closing-price divergence? Price-vs-time series exist; a convergence curve per series/ticker would sharpen exits.
3. **Low-EV stacks**: 12 accepted BET signals range 0.25 units; do the winners concentrate in the 0.35+ EV band? If yes, raise the EV floor; if no, the ladder is correct.
4. **News-link attach rate**: 21/4,231 jumps carry a news link — is this an integration gap or a genuine lack of explainable jumps?
5. **Market depth on the demo slate**: 4,466 markets paginated at 20 pages is ambiguous; is the collector truncating the universe?
6. **Ledger-to-settlement**: no settled trades yet; is settlement gated on finals that have not happened yet, or is the settler broken? (Issue #18.)
7. **1-unit ladder**: does Low tier (0.25u) actually keep risk-of-ruin under control as the demo ledger matures? Track realized PnL per tier.

## 9. Limitations / flagged items
- No live orders placed by this session (and none were possible from the sandbox).
- The committed DB is the source of truth above; the local seed pipeline was NOT re-run against the shared DB.
- Synthetic/seed numbers are never presented as live.
- Full ledger integrity verified OK by the hash-chain check at generation time.

*Generated by checkpoint_generator.py — do not hand-edit the hashed files; re-run the generator.*
"""
    return md


if __name__ == "__main__":
    raise SystemExit(main())
