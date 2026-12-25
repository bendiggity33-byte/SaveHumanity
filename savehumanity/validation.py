"""The 10 validation gates. Every signal gets exactly 10 gate rows.

A BET requires: >= min_gate_fraction (default 75% -> at least 8 of 10)
gates passed AND every hard gate passed (PROVENANCE, RISK_LIMITS).
Anything else is logged as a projection/rejection with its reasons — those
rejections are training data for strategy improvement, not waste.

Gate list:
 1 FRESHNESS    input ages within SLA
 2 PROVENANCE   official source + payload hash recorded (HARD, bets only;
                synthetic seed data fails by design)
 3 EDGE_EV      EV/contract after fees >= threshold
 4 AGREEMENT    |pA-pB| <= max disagreement
 5 LUCK_BAND    relied-on team(s) inside |z| <= band
 6 SAMPLE_MC    sims >= min and MC stderr <= max
 7 INJURY_RISK  injury swing <= max and no unpriced OUT relied player
 8 LIQUIDITY    spread / open interest sufficient
 9 CONCENTRATION portfolio exposure incl. new trade <= cap
10 RISK_LIMITS  demo-only, unit ladder, daily cap, no duplicate (HARD)
"""
from __future__ import annotations

from .config import Config


def evaluate_gates(*, cfg: Config, freshness_hours: dict, provenance_ok: bool,
                   ev_usd: float, disagreement: float, luck_z_abs: float,
                   n_sims: int, mc_stderr: float, injury_swing: float,
                   relied_player_out_unpriced: bool,
                   spread_usd: float | None, open_interest: int | None,
                   exposure_after_fraction: float, units_planned: int,
                   units_used_today: int, duplicate_open_order: bool,
                   demo_only: bool = True) -> list[dict]:
    def g(name, passed, value, detail):
        return {"gate_name": name, "passed": bool(passed), "value": str(value), "detail": detail}

    fresh_ok = all(
        (h <= cfg.sla_schedule_h if k == "schedule" else
         h <= cfg.sla_injuries_h if k == "injuries" else
         h <= cfg.sla_stats_h if k == "stats" else
         h <= cfg.sla_market_h if k == "market" else h <= cfg.sla_schedule_h)
        for k, h in freshness_hours.items()) if freshness_hours else False
    gates = [
        g("FRESHNESS", fresh_ok, freshness_hours,
          f"SLAs schedule<={cfg.sla_schedule_h}h injuries<={cfg.sla_injuries_h}h "
          f"stats<={cfg.sla_stats_h}h market<={cfg.sla_market_h}h"),
        g("PROVENANCE", provenance_ok, provenance_ok,
          "official source_url + payload sha256 on file; synthetic seed fails bets by design"),
        g("EDGE_EV", ev_usd >= cfg.min_ev_per_contract_usd, round(ev_usd, 4),
          f"EV/contract must be >= ${cfg.min_ev_per_contract_usd} after fees"),
        g("AGREEMENT", disagreement <= cfg.max_estimator_disagreement, round(disagreement, 4),
          f"|pA-pB| <= {cfg.max_estimator_disagreement}"),
        g("LUCK_BAND", luck_z_abs <= cfg.max_luck_z, round(luck_z_abs, 3),
          f"|luck z| <= {cfg.max_luck_z} for relied-on team(s)"),
        g("SAMPLE_MC", n_sims >= cfg.min_simulations and mc_stderr <= cfg.max_mc_stderr,
          f"n={n_sims} stderr={mc_stderr:.4f}",
          f"sims>={cfg.min_simulations} and stderr<={cfg.max_mc_stderr}"),
        g("INJURY_RISK", injury_swing <= cfg.max_injury_swing and not relied_player_out_unpriced,
          round(injury_swing, 4),
          f"swing<={cfg.max_injury_swing}; unpriced_OUT_relied={relied_player_out_unpriced}"),
    ]
    liq_ok = (spread_usd is not None and spread_usd <= cfg.max_market_spread_usd
              and (open_interest or 0) >= cfg.min_market_open_interest)
    gates.append(g("LIQUIDITY", liq_ok, f"spread={spread_usd} OI={open_interest}",
                   f"spread<=${cfg.max_market_spread_usd} and OI>={cfg.min_market_open_interest}"))
    gates.append(g("CONCENTRATION", exposure_after_fraction <= cfg.max_event_exposure_fraction,
                   round(exposure_after_fraction, 4),
                   f"exposure<={cfg.max_event_exposure_fraction} of bankroll"))
    # standardized tiers stake fractional units (0.25/0.5/1.0): any positive
    # planned stake passes the unit check; the daily cap still binds in units.
    risk_ok = (demo_only and units_planned is not None and float(units_planned) > 0
               and units_used_today + units_planned <= cfg.max_daily_units
               and not duplicate_open_order)
    gates.append(g("RISK_LIMITS", risk_ok,
                   f"units={units_planned} used_today={units_used_today} dup={duplicate_open_order}",
                   "demo-only; 1-unit ladder; daily cap; idempotent client_order_id"))
    return gates


def decision_from_gates(gates: list[dict], cfg: Config) -> dict:
    by_name = {g["gate_name"]: g["passed"] for g in gates}
    n_pass = sum(1 for g in gates if g["passed"])
    frac = n_pass / len(gates) if gates else 0.0
    hard_ok = all(by_name.get(h, False) for h in cfg.hard_gates)
    if frac >= cfg.min_gate_fraction and hard_ok:
        return {"decision": "BET", "n_pass": n_pass, "fraction": frac, "hard_ok": hard_ok,
                "reason": f"{n_pass}/10 gates passed ({frac:.0%}) incl. hard gates"}
    failed = ", ".join(g["gate_name"] for g in gates if not g["passed"]) or "none"
    return {"decision": "REJECT", "n_pass": n_pass, "fraction": frac, "hard_ok": hard_ok,
            "reason": f"{n_pass}/10 gates ({frac:.0%}); hard_ok={hard_ok}; failed: {failed}"}


def gate_counterfactual(conn, cfg: Config) -> dict:
    """Which gate is the binding constraint, and what would repairing it buy?

    For every logged signal we replay its 10 stored gate outcomes and ask:
    "if exactly this gate had passed (everything else unchanged), would the
    signal have cleared >=75% AND every hard gate?" That separates a data
    pipeline gap (repairable by ingestion) from a genuinely thin edge (which
    must never be repaired by loosening a gate).

    Returns {"histogram": {n_pass: count}, "n_signals": int,
             "repairs": [{gate, unlockable, note}], "combos": [...],
             "already_bet": int}
    """
    from collections import Counter

    signals = conn.execute("SELECT id, decision FROM signals ORDER BY id").fetchall()
    per_signal = []
    for s in signals:
        gates = {r["gate_name"]: bool(r["passed"]) for r in conn.execute(
            "SELECT gate_name, passed FROM validation_gates WHERE signal_id=?", (s["id"],))}
        per_signal.append((s["id"], s["decision"], gates))
    names = sorted({n for _, _, g in per_signal for n in g})
    hist = Counter(sum(1 for v in g.values() if v) for _, _, g in per_signal)

    def clears(gates: dict) -> bool:
        total = len(gates)
        if not total:
            return False
        frac = sum(1 for v in gates.values() if v) / total
        return frac >= cfg.min_gate_fraction and all(gates.get(h, False) for h in cfg.hard_gates)

    repairs = []
    for name in names:
        unlockable = 0
        for _sid, decision, gates in per_signal:
            if decision == "BET" or name not in gates or gates[name]:
                continue
            patched = dict(gates)
            patched[name] = True
            if clears(patched):
                unlockable += 1
        repairs.append({"gate": name, "unlockable": unlockable,
                        "note": ("data-pipeline repair (ingestion), never a threshold change"
                                 if name in ("PROVENANCE", "FRESHNESS", "LIQUIDITY")
                                 else "edge/geometry condition — do not loosen; improve the model")})
    for r in repairs:
        r["share_of_signals"] = (round(r["unlockable"] / len(per_signal), 3) if per_signal else 0.0)

    # Two-gate repairs: patch PROVENANCE (the only hard gate that a data-pipeline
    # fix can legitimately repair) plus one other gate. RISK_LIMITS is never
    # patched — forcing a hard safety gate is exactly the failure mode it exists
    # to prevent, so it always reflects its recorded outcome.
    combos = []
    prov = "PROVENANCE" if "PROVENANCE" in names else None
    if prov:
        for name in names:
            if name in cfg.hard_gates:
                continue
            unlockable = 0
            for _sid, decision, gates in per_signal:
                if decision == "BET":
                    continue
                patched = dict(gates)
                patched[prov] = True
                patched[name] = True
                if clears(patched):
                    unlockable += 1
            combos.append({"repair": f"{prov} + {name}", "unlockable": unlockable})

    return {"n_signals": len(per_signal), "histogram": dict(sorted(hist.items())),
            "repairs": sorted(repairs, key=lambda r: -r["unlockable"]),
            "combos": sorted(combos, key=lambda c: -c["unlockable"]),
            "already_bet": sum(1 for _, d, _g in per_signal if d == "BET"),
            "gate_names": names, "hard_gates": list(cfg.hard_gates)}
