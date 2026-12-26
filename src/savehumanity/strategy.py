"""Strategies, pre-registration freeze, 10 validation gates/event, 1-unit staking.

Gate policy: trade allowed iff hard gates pass AND >=75% of all 10 gates pass (>=8/10).
Hard gates (cannot be waived): G1 provenance/freshness, G9 demo-only+dedupe+risk, G10 sealed/preregistered.
"""
from __future__ import annotations
import hashlib, json, time
from dataclasses import dataclass, asdict
from .db import jdump
from .simulation import luck_zscore

def canonical(x) -> str: return json.dumps(x, sort_keys=True, default=str)
def sha256_hex(s: str) -> str: return hashlib.sha256(s.encode()).hexdigest()

@dataclass
class Strategy:
    strategy_id: str; version: str; league: str; market_kind: str  # full_game | player_prop | weather | other
    signal: str; thresholds: dict; universe: str; settlement_rule: str; created_iso: str
    def payload(self) -> dict: return asdict(self)
    def digest(self) -> str: return sha256_hex(canonical(self.payload()))

def default_strategies() -> list[Strategy]:
    iso = "2026-12-25T00:00:00Z"
    return [
        Strategy("SH-FULLGAME-EDGE","1.0.0","NBA","full_game",
                 "blend(model A/B, market-anchored) prob exceeds break-even by >=3c with disagreement<=0.12",
                 {"min_edge":0.03,"min_ev_per_unit":0.02,"max_disagreement":0.12,"min_gate_fraction":0.75},
                 "Open Kalshi NBA full-game winner markets with verified official schedule/stats",
                 "Settle only from verified official final score feed (one row/game); Kalshi result_yes from market settlement API", iso),
        Strategy("SH-PROP-9OF10","1.0.0","NBA","player_prop",
                 "Player cleared line in >=9 of last 10 logged games AND MC over-prob >= line-implied+3c",
                 {"min_clear_last10":9,"min_edge":0.03,"min_ev_per_unit":0.02,"max_disagreement":0.15},
                 "NBA player points props on Kalshi with >=10 logged games from official/ESPN gamelog",
                 "Official box score points > line", iso),
        Strategy("SH-FULLGAME-EDGE-XLEAGUE","1.0.0","NFL/NCAAF/NCAA_WBB/NCAA_MBB","full_game",
                 "Same dual-estimator + market-anchor signal as SH-FULLGAME-EDGE, per-league margin_sd and pinned per-league home rate",
                 {"min_edge":0.03,"min_ev_per_unit":0.02,"max_disagreement":0.12,"min_gate_fraction":0.75},
                 "Open Kalshi full-game winner markets in NFL/NCAAF/NCAA WBB/MBB with verified schedule + ESPN standings-derived inputs",
                 "Settle only from verified official final score feed per league; Kalshi result via market settlement", iso),
        Strategy("SH-WEATHER-FCST","1.0.0","ALL","weather",
                 "NWS forecast distribution for city high temp implies bucket prob edge >=4c vs Kalshi mid",
                 {"min_edge":0.04,"forecast_max_age_hours":6},
                 "Kalshi daily high-temperature city markets (e.g. KXHIGHNY family)",
                 "Kalshi settlement source (named station) via market rules; forecast is NOT settlement", iso),
        Strategy("SH-PARLAY-COPULA","0.1.0","NBA","parlay",
                 "Daily parlay of 9-of-10 props priced with measured-rho Gaussian copula; naive product printed",
                 {"min_clear_last10":9,"min_legs":2,"max_legs":5},
                 "2-5 leg same-day NBA prop parlays from SH-PROP-9OF10 universe",
                 "All legs must settle won from official box scores", iso),
    ]

HARD_GATES = {"G01","G09","G10"}

@dataclass
class GateResult:
    gate_id: str; name: str; passed: bool; hard: bool; value: float | None; detail: str

def evaluate_gates(ctx: dict) -> list[GateResult]:
    """ctx keys: data_age_hours, stats_source_ok, schedule_source_ok, edge, ev_per_unit, disagreement,
    market_prob, model_oos_logloss, market_oos_logloss, luck_z_home, luck_z_away, side_is_home,
    injury_fresh, injury_known, sealed, preregistered_ok, demo_only, duplicate, open_units, max_open_units,
    liquidity_usable, seconds_to_tip, min_seconds_to_tip, corr_known"""
    g = []
    add = lambda gid,name,passed,hard,value,detail: g.append(GateResult(gid,name,bool(passed),hard,value,detail))
    add("G01","Provenance & freshness (official sources, age limits)", ctx.get("stats_source_ok") and ctx.get("schedule_source_ok") and ctx.get("data_age_hours",999) <= 72, True,
        ctx.get("data_age_hours"), f"stats_age_h={ctx.get('data_age_hours')} stats_ok={ctx.get('stats_source_ok')} sched_ok={ctx.get('schedule_source_ok')}")
    add("G02","Edge >= 3c after fee proxy", ctx.get("edge",0) >= 0.03, False, ctx.get("edge"), f"edge={ctx.get('edge'):.4f}" if isinstance(ctx.get('edge'),(int,float)) else "edge missing")
    add("G03","EV/unit >= 0.02", ctx.get("ev_per_unit",-9) >= 0.02, False, ctx.get("ev_per_unit"), f"ev={ctx.get('ev_per_unit')}")
    add("G04","Estimator disagreement <= 0.12", ctx.get("disagreement",9) <= 0.12, False, ctx.get("disagreement"), f"disagreement={ctx.get('disagreement')}")
    add("G05","Market-anchored blend weights sane (OOS logloss measured)", ctx.get("model_oos_logloss") is not None and ctx.get("market_oos_logloss") is not None, False,
        ctx.get("model_oos_logloss"), f"model_ll={ctx.get('model_oos_logloss')} market_ll={ctx.get('market_oos_logloss')}")
    z = ctx.get("luck_z_home") if ctx.get("side_is_home") else ctx.get("luck_z_away")
    add("G06","Luck z-score inside noise band |z|<=2 for backed team", z is None or abs(z) <= 2.0, False, z, f"luck_z_backed={z}")
    add("G07","Injury report fresh & parsed (or explicitly none)", ctx.get("injury_fresh") and ctx.get("injury_known", False), False, None,
        f"injury_fresh={ctx.get('injury_fresh')} known={ctx.get('injury_known')}")
    add("G08","Liquidity & timing (usable book, not too close to tip/close)", ctx.get("liquidity_usable") and ctx.get("seconds_to_tip",0) >= ctx.get("min_seconds_to_tip",300), False,
        ctx.get("seconds_to_tip"), f"liq={ctx.get('liquidity_usable')} secs_to_tip={ctx.get('seconds_to_tip')}")
    add("G09","HARD: demo-only, no duplicate, portfolio heat within cap", ctx.get("demo_only") and not ctx.get("duplicate") and ctx.get("open_units",0) < ctx.get("max_open_units",10), True,
        ctx.get("open_units"), f"demo={ctx.get('demo_only')} dup={ctx.get('duplicate')} open_units={ctx.get('open_units')}/{ctx.get('max_open_units')}")
    add("G10","HARD: pre-registered strategy frozen + pick sealed in hash ledger before tip", ctx.get("sealed") and ctx.get("preregistered_ok"), True, None,
        f"sealed={ctx.get('sealed')} prereg_ok={ctx.get('preregistered_ok')}")
    return g

def gates_allow_trade(results: list[GateResult], min_fraction: float = 0.75) -> tuple[bool, float, str]:
    frac = sum(r.passed for r in results) / max(len(results),1)
    hard_ok = all(r.passed for r in results if r.hard)
    ok = hard_ok and frac >= min_fraction
    failed = ",".join(r.gate_id for r in results if not r.passed) or "none"
    return ok, frac, f"passed {sum(r.passed for r in results)}/{len(results)} ({frac:.0%}), hard_ok={hard_ok}, failed={failed}"

def fee_per_contract_usd(price_cents: float, taker: bool = True, multiplier: float = 1.0) -> float:
    """Kalshi fee per contract in dollars. Official schedule (effective 2026-07-07):
    taker fee = round_up(0.07 * C * P * (1-P)) per order; maker = round_up(0.0175 * M * C * P * (1-P)),
    P in dollars, rounded up to a centicent ($0.0001). Source: https://kalshi.com/docs/kalshi-fee-schedule.pdf
    Fees charge only on matched orders; series multipliers vary (see LIMITATIONS)."""
    import math as _m
    P = max(0.0, min(1.0, price_cents/100.0))
    rate = 0.07 if taker else 0.0175 * multiplier
    raw = rate * P * (1-P)
    return _m.ceil(raw * 10000 - 1e-9) / 10000.0  # epsilon guards float repr at exact centicents

def break_even_prob(price_cents: float, fee_per_contract: float = 0.0) -> float:
    """Win probability needed to break even on a $1-payout contract: cost + fee (both $/contract)."""
    return price_cents/100.0 + fee_per_contract

def ev_per_contract(model_p: float, price_cents: float, include_fees: bool = False) -> float:
    """Expected profit per $1-payout contract. include_fees=True deducts the taker fee
    (conservative for immediately-matched orders; resting orders may pay maker/none by series)."""
    fee = fee_per_contract_usd(price_cents) if include_fees else 0.0
    return model_p * 1.0 - price_cents/100.0 - fee

def stake_units(confidence: float, edge: float, ev: float, max_units: float = 1.0) -> float:
    """Standardized 1-unit confidence staking: base 0.25, scaled by edge/EV/disagreement, capped at 1."""
    if edge < 0.03 or ev <= 0: return 0.0
    u = 0.25 + 0.75 * min(1.0, max(0.0, (edge - 0.03) / 0.12))  # edge 3c->0.25u, >=15c->1u
    u *= (1.0 - 0.5 * min(confidence, 1.0)) if confidence > 0.12 else 1.0  # disagreement haircut (conf arg = disagreement)
    return round(min(max_units, max(0.0, u)), 4)

def contracts_for_units(stake_dollars: float, price_cents: float, max_contracts: int = 100) -> int:
    if price_cents <= 0: return 0
    return max(0, min(max_contracts, int(stake_dollars / (price_cents / 100.0))))


def kelly_fraction(model_p: float, price_cents: float) -> float:
    """Full-Kelly bankroll fraction for a $1-payout binary bought at price_cents.
    f* = (p - c) / (1 - c), floored at 0. Pure function — unit-tested."""
    c = max(0.0, min(0.99, price_cents/100.0))
    return max(0.0, (model_p - c) / (1.0 - c)) if c < 1 else 0.0

def kelly_units(model_p: float, price_cents: float, bankroll_units: float = 100.0,
                fraction: float = 0.25, max_units: float = 1.0) -> float:
    """Quarter-Kelly expressed in standardized units, capped at the 1-unit system maximum."""
    f = kelly_fraction(model_p, price_cents) * fraction * bankroll_units
    return round(min(max_units, max(0.0, f)), 4)
