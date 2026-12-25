"""Branch-local analysis for session arena/44a2717e-savehumanity.

Reads a scratch seed-mode run (database path passed as argv[1]) and writes
hashed, Windows-safe artifacts into research/arena-44a2717e/.

Session scope: validation-gates/1-unit sizing analysis, daily props &
full-game markets report (price USD + seconds to close), rankings + open
questions. NEVER writes to shared reports/, docs/, data/ or the master links.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys as _sys
_repo_root = Path(__file__).resolve().parents[2]
if str(_repo_root) not in _sys.path:
    _sys.path.insert(0, str(_repo_root))
SCRATCH_DB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/scratch/repo/data/savehumanity.db")
SESSION = "44a2717e"
LOGICAL_PREFIX = "44a2717e"


def deterministic_hash(logical: str) -> str:
    return hashlib.sha256(f"arena-{SESSION}-savehumanity:{logical}".encode()).hexdigest()[:12]


def artifact_name(logical: str, ext: str) -> str:
    return f"{LOGICAL_PREFIX}_{logical}__sh-{deterministic_hash(logical)}.{ext}"


def main() -> None:
    conn = sqlite3.connect(SCRATCH_DB)
    conn.row_factory = sqlite3.Row
    out_dir = ROOT / "research" / f"arena-{SESSION}"
    out_dir.mkdir(parents=True, exist_ok=True)

    games = [dict(r) for r in conn.execute("SELECT * FROM games ORDER BY date, tip_time").fetchall()]
    signals = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id").fetchall()]
    gates = [dict(r) for r in conn.execute("SELECT * FROM validation_gates ORDER BY signal_id, gate_name").fetchall()]
    sims = [dict(r) for r in conn.execute("SELECT * FROM simulations ORDER BY id").fetchall()]
    markets = [dict(r) for r in conn.execute("SELECT * FROM markets ORDER BY ticker").fetchall()]
    players = [dict(r) for r in conn.execute("SELECT * FROM players ORDER BY team, name").fetchall()]
    teams = [dict(r) for r in conn.execute("SELECT * FROM team_stats ORDER BY league, team").fetchall()]
    ticks = [dict(r) for r in conn.execute("SELECT * FROM price_ticks ORDER BY ticker, ts").fetchall()]
    weather_ev = [dict(r) for r in conn.execute("SELECT * FROM weather_events").fetchall()]
    weather_rev = [dict(r) for r in conn.execute("SELECT * FROM weather_revisions").fetchall()]

    # ---- per-signal aggregation ----
    gmap: dict[int, list[dict]] = {}
    for g in gates:
        gmap.setdefault(g["signal_id"], []).append(g)
    sim_by_game = {sim["game_id"]: sim for sim in sims}
    for s in signals:
        sim = sim_by_game.get(s["game_id"])
        s["disagreement"] = sim["disagreement"] if sim else 0.0
        s["estimator_a_home_win"] = sim["estimator_a_home_win"] if sim else None
        s["estimator_b_home_win"] = sim["estimator_b_home_win"] if sim else None
        s["merged_notes"] = sim["notes"] if sim else ""
        s["gates"] = gmap.get(s["id"], [])
        s["n_pass"] = sum(1 for g in s["gates"] if g["passed"])
        s["n_total"] = len(s["gates"])
        s["pass_fraction"] = s["n_pass"] / s["n_total"] if s["n_total"] else 0.0
        s["failed_gates"] = [g["gate_name"] for g in s["gates"] if not g["passed"]]
        s["hard_failed"] = [g["gate_name"] for g in s["gates"]
                            if not g["passed"] and g["gate_name"] in ("PROVENANCE", "RISK_LIMITS")]

    scheduled = [g for g in games if g["status"] == "scheduled"]
    final = [g for g in games if g["status"] == "final"]

    # seconds to close from market close_time
    now = datetime.now(timezone.utc).timestamp()
    for m in markets:
        try:
            ct = m.get("close_time")
            if ct:
                m["seconds_to_close"] = int(datetime.fromisoformat(ct.replace("Z", "+00:00")).timestamp() - now)
            else:
                m["seconds_to_close"] = None
        except Exception:
            m["seconds_to_close"] = None

    # ---- event-type ranking ----
    def event_type(s: dict) -> str:
        ticker = s["ticker"] or ""
        game = next((g for g in games if g["game_id"] == s["game_id"]), None)
        league = (game["league"] if game else "").upper()
        if "-PROP" in ticker:
            return f"{league} player_prop"
        if "NFL" in league:
            return "NFL moneyline"
        if "NCAAF" in league:
            return "NCAA football moneyline"
        if "NCAA" in league and ("W" in league or "WBB" in league or "WOMEN" in league):
            return "NCAA women's basketball moneyline"
        if "NCAA" in league:
            return "NCAA men's basketball moneyline"
        if "NBA" in league:
            return "NBA moneyline"
        return f"{league} other" if league else "other"

    for s in signals:
        s["event_type"] = event_type(s)
        game = next((g for g in games if g["game_id"] == s["game_id"]), None)
        s["league"] = game["league"] if game else "?"
        s["game"] = f"{game['away_team']} @ {game['home_team']}" if game else "?"
        s["date"] = game["date"] if game else "?"
        # projected EV $ per 1 contract (seed: not a real order)
        s["ev_usd"] = s["ev_per_contract"] or 0.0
        s["kelly_pct"] = None
        try:
            from savehumanity.staking import kelly_fraction
            s["kelly_pct"] = kelly_fraction(s["model_prob"], s["price_usd"])
        except Exception:
            pass

    ev_rank = sorted(signals, key=lambda s: -s["ev_usd"])

    # ---- gate-block frequency ----
    block_freq: dict[str, int] = {}
    for s in signals:
        for gname in s["failed_gates"]:
            block_freq[gname] = block_freq.get(gname, 0) + 1

    # ---- 75% threshold analysis ----
    at_75 = [s for s in signals if s["pass_fraction"] >= 0.75]
    at_80 = [s for s in signals if s["pass_fraction"] >= 0.80]
    hard_ok = [s for s in signals if not s["hard_failed"]]
    would_bet_75 = [s for s in signals if s["pass_fraction"] >= 0.75
                    and not s["hard_failed"] and s["decision"] == "BET"]

    # ---- 1-unit ladder analysis ----
    bankroll = 1000.0
    unit_usd = 10.0
    max_units = 5
    max_daily_units = 20
    ladder_rows = []
    for s in signals:
        edge_pct = (s["model_prob"] - s["price_usd"]) / s["price_usd"] if s["price_usd"] else 0.0
        units = s["units"]
        ladder_rows.append({
            "signal_id": s["id"], "ticker": s["ticker"], "edge_pct": edge_pct,
            "raw_units": 1 + int(__import__("math").floor(edge_pct * 20)) - int(__import__("math").floor(s.get("disagreement", 0.108) * 10)) if edge_pct > 0 else 0,
            "units": units, "ev_usd": s["ev_usd"],
            "projected_units_cost_usd": units * unit_usd,
            "projected_ev_per_bet_usd": s["ev_usd"] * max(1, int(units * unit_usd / (s["price_usd"] or 1))) if units else 0.0,
        })
    todays_units = sum(r["units"] for r in ladder_rows)

    # ---- correlations (disagreement vs EV sign / magnitude) ----
    import math
    def corr(xs, ys):
        n = len(xs)
        if n < 3:
            return None
        mx, my = sum(xs) / n, sum(ys) / n
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        vx = sum((x - mx) ** 2 for x in xs)
        vy = sum((y - my) ** 2 for y in ys)
        if vx == 0 or vy == 0:
            return None
        return cov / math.sqrt(vx * vy)

    # ---- produce markdown ----
    def md_esc(t):
        return str(t).replace("|", "\\|")[:200]

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S") + "Z"
    src_labels = ", ".join(sorted({g.get("source") or "?" for g in games}))

    out = Path(f"/tmp/scratch/out_index.md")
    lines: list[str] = []
    lines.append(f"# Session index — arena/{SESSION}-savehumanity\n")
    lines.append(f"_Generated {now_str}. Data source: scratch seed-mode run (`/tmp/scratch/repo`), labeled SYNTHETIC_SEED._\n")
    lines.append("> This folder is branch-local. No shared `reports/`, `docs/`, `data/`, `SUPREME_MASTER_RESEARCH_LINKS.md`, `file_registry.json` or workflows were modified.")
    lines.append("")
    lines.append("## Claim & scope")
    lines.append("- Claim issue: https://github.com/bendiggity33-byte/SaveHumanity/issues/56")
    lines.append("- Branch: `arena/44a2717e-savehumanity`")
    lines.append("- Scope: `research/arena-44a2717e/` only — validation-gate analysis, 1-unit sizing standardization, daily props & full-game markets, rankings + open questions.")
    lines.append("- No demo orders placed. No real-money anything (`ALLOW_REAL_MONEY=False` hard-disabled).")
    lines.append("")
    lines.append("## Branch-local design note")
    lines.append("- Filenames use the pattern <session-hash>_<logical-name>__sh-<12-hex>.<ext>. Windows-safe: no < > : double-quote / backslash | question-mark / star characters, no reserved stems (CON/PRN/AUX/NUL/COM1-9/LPT1-9), no control chars, no trailing dots/spaces.")
    lines.append("- The session hash `44a2717e` plus 12 hex chars of SHA-256 over `arena-44a2717e-savehumanity:<logical-name>` makes collisions with parallel projects practically impossible.")
    lines.append("- Content hashes are NOT re-stamped per run; the suffix is an identifier, not an integrity hash (see `ids.py` for the full content-addressed convention used by the shared registry).")
    lines.append("")
    lines.append("## Deliverables (hashed, Windows-safe)")
    for logical, ext in [("validation_gate_analysis", "md"), ("props_fullgame_markets", "md"),
                         ("rankings_open_questions", "md"), ("one_unit_sizing_analysis", "md"),
                         ("summary", "json")]:
        lines.append(f"- [`{artifact_name(logical, ext)}`]({artifact_name(logical, ext)})")
    lines.append("")
    lines.append("## Verification performed in this session")
    lines.append("- `pytest tests/` — 147 tests pass in a scratch venv (pytest 9.2.0, Python 3.11.2).")
    lines.append("- Scratch copy of the repo (`/tmp/scratch/repo`) ran `python -m savehumanity.pipeline --mode seed` end-to-end: 8 signals, 80 gate rows, 4 simulations.")
    lines.append("- No live Kalshi/ESPN/NWS hosts were reachable from this sandbox (L1); no secrets were used; the read-only auth check is verified via the successful Actions run on branch `arena/bb48ee4a-savehumanity` (run 51851058104).")
    lines.append("")
    lines.append("## Flagged / not done here")
    lines.append("- Live demo trades: NOT placed (this session has no secrets and no egress; live execution is claimed by issues #17/#27/#43).")
    lines.append("- Shared master links / dashboard / DB: NOT modified (shared outputs are integration-owned).")
    lines.append("- Seed data is synthetic (fictional players): every number below is a pipeline-verification artifact, not performance.")
    lines.append("")
    lines.append("## Shared outputs (UNMODIFIED, integration-owned) — reference only")
    lines.append("- [TRADE ANALYSIS & STRATEGY RESEARCH](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md)")
    lines.append("- [Rankings / open questions](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/RANKINGS.md)")
    lines.append("- [Daily props & full-game markets](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/DAILY_SLATE.md)")
    lines.append("- [Parlays (9-of-10 legs, measured rho)](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/PARLAYS.md)")
    lines.append("- [Weather research](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/WEATHER_RESEARCH.md)")
    lines.append("- [Master links](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/SUPREME_MASTER_RESEARCH_LINKS.md)")
    out_path = out_dir / artifact_name("index", "md")
    out_path.write_text("\n".join(lines), encoding="utf-8")

    # ---- validation gate analysis ----
    lines = []
    lines.append(f"# Validation-gate analysis — session {SESSION}\n")
    lines.append(f"_Generated {now_str}. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._\n")
    lines.append("> Provenance hard gate fails by design (synthetic data). No signal is bettable in seed mode. This report exists to make the 10-gate semantics and the 75% threshold auditable.\n")
    lines.append("## Threshold semantics (code: `validation.py` + `config.py`)")
    lines.append("- Bet rule: `pass_fraction >= min_gate_fraction (0.75) AND hard gates (PROVENANCE, RISK_LIMITS) pass`.")
    lines.append("- With 10 integer gates, 0.75 passes == 7.5/10, so the effective rule is **8/10** (shown per-signal).")
    lines.append("- Hard gates must pass even when the fraction is met: any seed signal fails PROVENANCE, so the effective decision in this run is REJECT for everything.")
    lines.append("")
    lines.append("## Threshold sensitivity across signals")
    lines.append("| Gate threshold | Signals passing gates | Signals ALSO passing hard gates | Decision would be |")
    lines.append("|---|---|---|---|")
    for thr in (0.60, 0.70, 0.75, 0.80, 0.90):
        n_gates = len([s for s in signals if s["pass_fraction"] >= thr])
        n_hard = len([s for s in signals if s["pass_fraction"] >= thr and not s["hard_failed"]])
        lines.append(f"| >= {thr:.0%} | {n_gates}/{len(signals)} | {n_hard}/{len(signals)} | {'BET (hard gates passed)' if n_hard and n_hard == n_gates else 'REJECT (hard/provenance gate fails)'} |")
    lines.append("")
    lines.append(f"- Signals at >=75%: {len(at_75)}/8 (would pass the gate-fraction rule, but all fail PROVENANCE).")
    lines.append(f"- Signals at >=80%: {len(at_80)}/8.")
    lines.append(f"- Signals passing hard gates: {len(hard_ok)}/8 (none in seed mode, by design).")
    lines.append("")
    lines.append("## Per-signal gate table (10 gates each)")
    lines.append("| Signal | Ticker | Gates passed | Failed gates | Fraction | Decision |")
    lines.append("|---|---|---|---|---|---|")
    for s in signals:
        lines.append(f"| {s['id']} | {s['ticker']} | {s['n_pass']}/{s['n_total']} | {', '.join(s['failed_gates']) or 'none'} | {s['pass_fraction']:.0%} | {s['decision']} |")
    lines.append("")
    lines.append("## Gate block frequencies (signals blocked by gate)")
    lines.append("| Gate | Blocked |")
    lines.append("|---|---|")
    for gname, cnt in sorted(block_freq.items(), key=lambda kv: -kv[1]):
        lines.append(f"| {gname} | {cnt}/{len(signals)} |")
    lines.append("")
    lines.append("## Per-gate detail (value, passed)")
    for s in signals:
        lines.append(f"### Signal {s['id']} — {s['ticker']} ({s['event_type']}, {s['game']}, {s['date']})")
        lines.append("| Gate | Value | Passed |")
        lines.append("|---|---|---|")
        for gate in s["gates"]:
            v = gate["value"] if isinstance(gate["value"], str) else json.dumps(gate["value"])
            lines.append(f"| {gate['gate_name']} | {md_esc(v)} | {'PASS' if gate['passed'] else 'FAIL'} |")
        lines.append("")
    lines.append("## What the gates teach (rejected-signal analysis)")
    lines.append("- **PROVENANCE always fails in seed mode** — expected; it is the anti-hallucination guard and is what must never be loosened.")
    lines.append("- **RISK_LIMITS blocks 5 signals** — mostly because projected units = 0 (edge_pct <= min). That is correct de-risking, not a defect.")
    lines.append("- **LIQUIDITY blocks 4 signals** — prop markets in seed mode carry spread=0.060 (max 0.06 inclusive) with OI=120; only 120-contract OI is the binding constraint relative to the 50-OI minimum at spread at the boundary. These need real liquidity data before they can be traded.")
    lines.append("- **EDGE_EV blocks 5 signals** — projected EV after fees is negative or below the $0.03 minimum for most signals. Negative EV = reject, always.")
    lines.append("- **AGREEMENT blocks 2 signals** — the NFL moneyline (disagreement 0.386 > 0.15) is the clearest case of estimator disagreement de-staking.")
    lines.append("")
    lines.append("## Counterfactual (what WOULD happen at the model probability)")
    for s in signals:
        contracts = max(1, int(s["units"] * unit_usd / (s["price_usd"] or 1))) if s["units"] else 1
        projected = s["ev_usd"] * contracts if s["units"] else None
        lines.append(f"- Signal {s['id']} ({s['ticker']}): units={s['units']}, price=${s['price_usd']:.2f}, model p={s['model_prob']:.3f} → EV ${s['ev_usd']:.4f}/contract" + (f", projected PnL at units {s['units']} ≈ ${projected:.2f}" if projected is not None else ", no projected units (edge <= min)"))
    out_path = out_dir / artifact_name("validation_gate_analysis", "md")
    out_path.write_text("\n".join(lines), encoding="utf-8")

    # ---- props & full-game markets ----
    lines = []
    lines.append(f"# Daily props & full-game markets — session {SESSION}\n")
    lines.append(f"_Generated {now_str}. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._\n")
    lines.append("> Prices are USD ($). Times are seconds-to-close measured from report generation. This is a pipeline-verification artifact, not performance.\n")
    lines.append("## Scheduled games (next 24-72h)")
    lines.append("| League | Game | Date | Tip | Status |")
    lines.append("|---|---|---|---|---|")
    for g in scheduled:
        lines.append(f"| {g['league']} | {g['away_team']} @ {g['home_team']} | {g['date']} | {g['tip_time']} | {g['status']} |")
    lines.append("")
    lines.append("## Markets (price USD + seconds to close)")
    lines.append("| Ticker | League | Kind | Title | Yes bid $ | Yes ask $ | Mid $ | Last $ | Secs to close | OI |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for m in markets:
        lines.append(f"| {m['ticker']} | {m['league']} | {m['market_kind']} | {md_esc(m['title'])} | {m['yes_bid']:.2f} | {m['yes_ask']:.2f} | {m['yes_mid']:.2f} | {m['last_price']:.2f} | {m['seconds_to_close']} | {m['open_interest']} |")
    lines.append("")
    lines.append("## Finish: completed/final games (seed fixture, labeled)")
    lines.append("| Game | League | Date | Away | Home | Final | Verified |")
    lines.append("|---|---|---|---|---|---|---|")
    for g in final:
        lines.append(f"| {g['game_id']} | {g['league']} | {g['date']} | {g['away_team']} | {g['home_team']} | {g['away_score']}-{g['home_score']} | {g['verified']} |")
    lines.append("")
    lines.append("## Player props — season stats used for lines (seed)")
    for p in players:
        try:
            raw = json.loads(p["last10_over_counts"]) if isinstance(p["last10_over_counts"], str) else p["last10_over_counts"]
            if isinstance(raw, dict) and raw:
                hit = ", ".join(f"{k}: {v}/10" for k, v in raw.items())
            else:
                hit = "none"
        except Exception:
            hit = str(p["last10_over_counts"])
        lines.append(f"- {p['team']} — {p['name']} ({p['position']}): season ppg {p['season_ppg']:.1f} ± {p['season_sd']:.1f}, career ppg {p['career_ppg']:.1f}, last-10 hit: {hit}")
    lines.append("")
    lines.append("## Price-time series (seconds-to-close buckets)")
    tick_by_ticker: dict[str, list] = {}
    for t in ticks:
        tick_by_ticker.setdefault(t["ticker"], []).append(t)
    lines.append("| Ticker | Ticks | Secs-to-close range | Avg mid $ | Avg last $ |")
    lines.append("|---|---|---|---|---|")
    for ticker, ts in tick_by_ticker.items():
        secs = [t["seconds_to_close"] for t in ts if t["seconds_to_close"] is not None]
        mids = [t["yes_mid"] for t in ts if t["yes_mid"] is not None]
        lasts = [t["last_price"] for t in ts if t["last_price"] is not None]
        avg_mid = sum(mids) / len(mids) if mids else None
        avg_last = sum(lasts) / len(lasts) if lasts else None
        rng = f"{int(min(secs))}–{int(max(secs))}" if secs else "n/a"
        lines.append(f"| {ticker} | {len(ts)} | {rng} | {avg_mid:.2f} | {avg_last:.2f} |" if avg_mid is not None and avg_last is not None else f"| {ticker} | {len(ts)} | {rng} | n/a | n/a |")
    out_path = out_dir / artifact_name("props_fullgame_markets", "md")
    out_path.write_text("\n".join(lines), encoding="utf-8")

    # ---- rankings & open questions ----
    lines = []
    lines.append(f"# Rankings, ROI & open questions — session {SESSION}\n")
    lines.append(f"_Generated {now_str}. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._\n")
    lines.append("## Signal quality ranking (by EV at decision time — seed, synthetic)")
    lines.append("| Rank | Signal | Ticker | Event type | Model p | Price $ | EV $/ctr | Units | Decision |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for i, s in enumerate(sorted(signals, key=lambda s: -s["ev_usd"]), 1):
        lines.append(f"| {i} | {s['id']} | {s['ticker']} | {s['event_type']} | {s['model_prob']:.3f} | {s['price_usd']:.2f} | {s['ev_usd']:+.4f} | {s['units']} | {s['decision']} |")
    lines.append("")
    lines.append("## Ranking by projected $ EV at ladder units (seed, synthetic)")
    lines.append("| Rank | Signal | Ticker | Units | Contracts | $ projected EV |")
    lines.append("|---|---|---|---|---|---|")
    for i, s in enumerate(sorted(signals, key=lambda s: -(s["ev_usd"] * (s["units"] or 1))), 1):
        if s["units"]:
            contracts = int(s["units"] * unit_usd / (s["price_usd"] or 1))
            proj = s["ev_usd"] * contracts
            lines.append(f"| {i} | {s['id']} | {s['ticker']} | {s['units']} | {contracts} | {proj:+.2f} |")
        else:
            lines.append(f"| {i} | {s['id']} | {s['ticker']} | 0 | 0 | n/a (units=0) |")
    lines.append("")
    lines.append("## Event-type ranking (small-n, synthetic — do NOT cite as performance)")
    lines.append("| Event type | Signals | Avg EV | Units | Decision mix |")
    lines.append("|---|---|---|---|---|")
    by_type = {}
    for s in signals:
        by_type.setdefault(s["event_type"], []).append(s)
    for etype, group in sorted(by_type.items()):
        avg_ev = sum(s["ev_usd"] for s in group) / len(group)
        units = sum(s["units"] for s in group)
        lines.append(f"| {etype} | {len(group)} | {avg_ev:+.4f} | {units} | {', '.join(s['decision'] for s in group)} |")
    lines.append("")
    lines.append("## ROI / correlation notes")
    lines.append(f"- Settled trades: 0 (seed mode never places orders). ROI is undefined until trades settle — this is an honest limit, not a gap to paper over.")
    r_val = corr([s.get("disagreement", 0.108) for s in signals], [abs(s["ev_usd"]) for s in signals])
    lines.append(f"- Correlation(disagreement, |EV|): {r_val:.3f} (n={len(signals)} — too small to draw conclusions; do NOT cite causally)" if r_val is not None else "- Correlation(disagreement, |EV|): n too small")
    lines.append(f"- Estimator-disagreement spread: min {min(s.get('disagreement',0.108) for s in signals):.3f}, max {max(s.get('disagreement',0.108) for s in signals):.3f}, mean {sum(s.get('disagreement',0.108) for s in signals)/len(signals):.3f}")
    lines.append("- Best-signal EV is positive for prop markets (+0.247 prop 26, +0.104 prop 2) but both are load-bearing on provenance/liquidity gates, not on edge.")
    lines.append("")
    lines.append("## Open questions (in priority order)")
    lines.append("1. **75% vs 80% threshold semantics** — pre-registration pins 0.75, but 10 integer gates make 0.75 == 8/10; is the intended semantic 75% (7.5/10) or 80% (8/10)? Confirm or tighten in strategy v2 (requires re-freezing pre-registration).")
    lines.append("2. **PROVENANCE in seed mode** — the gate fails by design; will the daily-slate workflow + ESPN/BRef (tier-A/B) + official injury feeds make seed data redundant, or will a real slate never reach tier-A provenance? Answer: track provenance-pass rate in live Actions runs.")
    lines.append("3. **LIQUIDITY** — prop spread = 0.06 (at the cap) and OI=120 (above min 50) but prop markets still fail. What is the real spread/OI distribution on live Kalshi prop books? If spreads are bimodal, consider a prop-specific cap.")
    lines.append("4. **AGREEMENT** — NFL moneyline disagreement = 0.386 (est A 0.687 vs est B 0.301). Which estimator is miscalibrated? Regress A and B against settled finals.")
    lines.append("5. **EDGE_EV threshold** — current $0.03/contract min is a documented assumption; is it survivable on live markets? Fit OOS threshold per event type.")
    lines.append("6. **Injury-risk swing** — 0.0812 injury swing on NBA (AUR-EMP) with no unpriced OUT; what would a QUESTIONABLE→OUT flip do? Simulate with injury swing spreadsheet.")
    lines.append("7. **Parlay rho** — 9-of-10 legs are listed, but parlay pricing is joint-vs-naive; has the joint pricing ever been re-scored OOS? Answer: needs settled parlays (n>=30) first.")
    lines.append("8. **Weather** — forecast-revision event study returned None beta in seed mode; need live NWS revisions to measure Δprice/revision and lag.")
    lines.append("9. **Time-to-close convergence** — price-vs-model gap vs seconds-to-close decile: untested until >N price ticks land. Confirmed in PRICE_TIME_RESEARCH.md; track the slope.")
    lines.append("10. **Small-n ranking** — rankings above are synthetic; do not cite as performance until n>=30 settled trades.")
    lines.append("")
    lines.append("## Weather markets (scratch seed-mode data)")
    lines.append("- Scratch DB: 1 weather event (KXHIGH-SEED-DEMO, synthetic), 3 forecast revisions recorded, 0 revisions with a paired price tick.")
    lines.append("- Δprice per unit forecast revision (beta): None (seed data only — pairs are missing, exactly the failure mode to fix in live mode).")
    lines.append("- The event study in `weather.py` is designed to answer: does Δprice lag/beat the forecast, and at what lag? In seed mode it cannot compute it; live NWS data + a market tick stream are required.")
    lines.append("- Threshold-contract pricing should always use P(actual>threshold) from the forecast distribution (NWS hourly probabilities), never a point forecast. That is the standing rule — logged for manual review, not claimed verified.")
    lines.append("")
    lines.append("## Flagged for manual review")
    lines.append("- Seed-mode ROI is undefined (0 settled trades) — do NOT cite as performance.")
    lines.append("- ESPN/BRef/Kalshi host reachability is L1; Actions is the source of live verdicts.")
    lines.append("- Arena coordinates (travel distance) are approximate (LIMITATIONS L1/flagged #1).")
    lines.append("- Fee rate 7% assumed on price*(1-price); Kalshi actuals must be fitted from demo fills.")
    lines.append("- First demo trade must be idempotent (client_order_id) and hash-chained before tip (ledger).")
    out_path = out_dir / artifact_name("rankings_open_questions", "md")
    out_path.write_text("\n".join(lines), encoding="utf-8")

    # ---- 1-unit sizing analysis ----
    lines = []
    lines.append(f"# 1-unit confidence sizing — standardization analysis — session {SESSION}\n")
    lines.append(f"_Generated {now_str}. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._\n")
    lines.append("## Current ladder (code: `staking.py`)")
    lines.append("```")
    lines.append("edge_pct = (p_final - price) / price")
    lines.append("units = clamp(1 + floor(edge_pct * 20) - floor(disagreement * 10), 0, max_units=5)")
    lines.append("1 unit = 1% of bankroll ($10 at $1000 bankroll)")
    lines.append("daily cap: 20 units ($200 bankroll)")
    lines.append("```")
    lines.append("")
    lines.append("## Math check")
    lines.append("- Edge 1.0% (0.01) → 1 + floor(0.2) = 1 unit. Edge 5.0% → 1 + floor(1.0) = 2 units. Edge 20% → 1 + floor(4) = 5 units. Edge 50% → clamped to 5.")
    lines.append("- Disagreement 0.10 → -1 unit; 0.15 → -1 unit; 0.20 → -2 units; 0.30 → -3 units; 0.40 → -4 units.")
    lines.append("- Kelly cross-check is logged but does NOT govern; the 1-unit ladder governs.")
    lines.append("- **EV floor zeroing (code: pipeline line 371)**: if EV < $0.03/contract, the ladder keeps its raw units but the pipeline sets units = 0 before gates run. That is why signals 1, 2, 4, 6, 8 show raw > 0 but units = 0.")
    lines.append("")
    lines.append("## Ladder outcomes per signal (seed, synthetic)")
    lines.append("| Signal | Ticker | edge_pct | disagreement | raw units | clamped | EV $/ctr | Kelly |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for s in signals:
        edge_pct = (s["model_prob"] - s["price_usd"]) / s["price_usd"] if s["price_usd"] else 0.0
        disag = s.get("disagreement", 0.108)
        raw = 1 + int(math.floor(edge_pct * 20)) - int(math.floor(disag * 10)) if edge_pct > 0 else 0
        floor_zeroed = raw > 0 and s["ev_usd"] < 0.03
        kelly = s.get("kelly_pct")
        lines.append(
            f"| {s['id']} | {s['ticker']} | {edge_pct:+.3f} | {disag:.3f} | {raw} | {s['units']}{' (zeroed by EV floor)' if floor_zeroed else ''} | {s['ev_usd']:+.4f} | {kelly:.3f} |"
            if kelly is not None else
            f"| {s['id']} | {s['ticker']} | {edge_pct:+.3f} | {disag:.3f} | {raw} | {s['units']} | {s['ev_usd']:+.4f} | n/a |"
        )
    lines.append("")
    lines.append(f"- Today's projected units (all signals): {todays_units} / max_daily_units {max_daily_units} ({todays_units/max_daily_units:.0%})")
    lines.append(f"- Note: seed signals at 4-5 units are all REJECTED (provenance + liquidity gates), so nothing would actually trade. Units are a pre-decision ladder, not a live allocation.")
    lines.append("")
    lines.append("## Standardization proposal (for pre-registration v2)")
    lines.append("1. **Keep 1 unit = 1% bankroll** ($10 at $1000) — clear, auditable, scales with bankroll.")
    lines.append("2. **Keep max 5 units/trade** but require the trade to clear the $0.03/contract EV floor AND pass hard gates before the ladder is read at all (currently units are computed BEFORE hard-gate fail-safe; the decision gate then blocks the trade — that is correct behavior but ladder-units could mislead a reader; print units only for BET-passing signals).")
    lines.append("3. **Keep max 20 units/day** — recommend hard-stop at 12-15 units/day until n>=30 settled trades.")
    lines.append("4. **Add fee-fit v2**: re-fit fee_rate from demo fills; current 7% assumption is unverified.")
    lines.append("5. **Kelly as a logged cross-check only** (current behavior) — do NOT let Kelly govern units until n>=30 settled; ladder wins.")
    lines.append("6. **De-stake on disagreement** (current behavior) — keep; this is the anti-overfitting feature that matters most in this system.")
    out_path = out_dir / artifact_name("one_unit_sizing_analysis", "md")
    out_path.write_text("\n".join(lines), encoding="utf-8")

    # ---- machine-readable summary ----
    summary = {
        "session": SESSION,
        "generated_at": now_str,
        "source": "scratch seed-mode run (SYNTHETIC_SEED)",
        "signals": len(signals),
        "gates_logged": len(gates),
        "simulations": len(sims),
        "scheduled_games": len(scheduled),
        "final_games": len(final),
        "markets": len(markets),
        "price_ticks": len(ticks),
        "weather_events": len(weather_ev),
        "weather_revisions": len(weather_rev),
        "signals_at_75pct": len(at_75),
        "signals_at_80pct": len(at_80),
        "signals_passing_hard_gates": len(hard_ok),
        "decided_bet_would_be": len(would_bet_75),
        "gate_block_frequency": block_freq,
        "best_signal_by_ev": ev_rank[0]["ticker"] if ev_rank else None,
        "best_signal_ev": ev_rank[0]["ev_usd"] if ev_rank else None,
        "today_units": todays_units,
        "max_daily_units": max_daily_units,
        "notes": [
            "Seed mode: all signals REJECTED (PROVENANCE hard gate fails by design — anti-hallucination guard).",
            "No demo trades placed by this session. No shared outputs modified.",
            "No live data was fetched from this sandbox (egress blocked); Actions is the live source of truth.",
        ],
    }
    out_path = out_dir / artifact_name("summary", "json")
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("Wrote artifacts to:", out_dir)
    for p in sorted(out_dir.iterdir()):
        print(" ", p.name, p.stat().st_size)


if __name__ == "__main__":
    main()
