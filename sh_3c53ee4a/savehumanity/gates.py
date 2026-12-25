"""The 10 validation gates (per event). A candidate may be traded only when

    pass_fraction >= Config.gate_pass_threshold   (default 0.75)

AND every mandatory gate passes. Mandatory gates are safety/compliance
items that a 75% vote can never override: G1 provenance/freshness,
G9 risk limits, G10 preregistration + settlement-rule clarity, and the
demo-only execution environment checked before any order is sent.

Every gate emits a human-readable reason with the measured value and the
threshold, so accept AND reject decisions are both fully auditable
("why we didn't take a position" is a first-class output).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .config import Config

MANDATORY_GATES = {"G1", "G7", "G9", "G10"}


@dataclass
class GateResult:
    gate_id: str
    name: str
    passed: bool
    value: str
    threshold: str
    reason: str
    mandatory: bool = False


@dataclass
class GateReport:
    candidate_id: str
    strategy_id: str
    results: list[GateResult] = field(default_factory=list)
    context: dict = field(default_factory=dict)

    @property
    def passed_count(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def pass_fraction(self) -> float:
        return self.passed_count / len(self.results) if self.results else 0.0

    @property
    def mandatory_failures(self) -> list[str]:
        return [r.gate_id for r in self.results if r.mandatory and not r.passed]

    def allows_trade(self, threshold: float) -> bool:
        return self.pass_fraction >= threshold and not self.mandatory_failures

    def to_dict(self) -> dict:
        return {
            "candidate_id": self.candidate_id,
            "strategy_id": self.strategy_id,
            "passed_count": self.passed_count,
            "total_gates": len(self.results),
            "pass_fraction": round(self.pass_fraction, 4),
            "mandatory_failures": self.mandatory_failures,
            "results": [vars(r) for r in self.results],
            "context": self.context,
        }


def _g(gid: str, name: str, ok: bool, value: str, threshold: str, reason: str) -> GateResult:
    return GateResult(gid, name, bool(ok), value, threshold, reason, mandatory=gid in MANDATORY_GATES)


def evaluate_gates(ctx: dict, cfg: Config) -> GateReport:
    """ctx keys (all optional; missing -> the relevant gate fails closed):

      data_age_h, data_provenance_ok, sim_se, n_sims, disagreement,
      edge_after_costs (EV per $1), oos_n, oos_logloss, market_logloss,
      spread, quote_age_s, price_ok, injury_fresh_ok, injuries_accounted,
      luck_z_max_abs, strategy_leans_on_flagged_team,
      exposure_after_units, max_daily_exposure_units, bankroll_ok,
      prereg_ok, settlement_rule_clear, market_open, demo_env_ok,
      prob_model, prob_market_pair (two-way prices for devig sanity)
    """
    R: list[GateResult] = []

    age = ctx.get("data_age_h")
    R.append(_g("G1", "Data freshness & provenance", 
                ctx.get("data_provenance_ok") is True and age is not None and age <= cfg.data_freshness_max_age_h,
                f"age_h={age}", f"provenance present and age_h<={cfg.data_freshness_max_age_h}",
                "Official-source inputs must exist, carry provenance (URL+time+sha256), and be fresh. "
                + ("Satisfied." if ctx.get("data_provenance_ok") else "MISSING provenance — refusing unverified data.")))

    dis = ctx.get("disagreement")
    R.append(_g("G2", "Estimator agreement (disagreement)",
                dis is not None and dis <= cfg.max_disagreement,
                f"disagreement={dis}", f"|pA-pB|<={cfg.max_disagreement}",
                "The two independent estimators must roughly agree; their disagreement is the headline "
                "confidence signal. Large disagreement = model uncertainty too high to bet."))

    edge = ctx.get("edge_after_costs")
    R.append(_g("G3", "Edge after costs",
                edge is not None and edge >= cfg.min_edge_after_costs,
                f"EV/$1={edge}", f">={cfg.min_edge_after_costs}",
                "Expected value per $1 staked, net of modelled Kalshi fees and a slippage buffer, "
                "must clear the minimum. Gross edge without costs does not count."))

    se, ns = ctx.get("sim_se"), ctx.get("n_sims")
    R.append(_g("G4", "Simulation stability",
                se is not None and ns is not None and ns >= cfg.min_sims and se <= 0.02,
                f"se={se} n_sims={ns}", f"n_sims>={cfg.min_sims} and SE<=0.02",
                "Monte Carlo standard error must be small enough that the estimated probability is "
                "decision-grade, with a minimum simulation count."))

    oos_n = ctx.get("oos_n") or 0
    ll, mll = ctx.get("oos_logloss"), ctx.get("market_logloss")
    R.append(_g("G5", "Out-of-sample track record",
                oos_n >= 20 and ll is not None and (mll is None or ll <= mll),
                f"oos_n={oos_n} logloss={ll} market_logloss={mll}", "n>=20 and model log-loss <= market prior log-loss",
                "Walk-forward out-of-sample log-loss must exist and be at least as good as the "
                "market/opening prior. No OOS sample = no trade (prevents fitting noise)."))

    spread, qage = ctx.get("spread"), ctx.get("quote_age_s")
    R.append(_g("G6", "Market liquidity & quote sanity",
                ctx.get("price_ok") is True and spread is not None and spread <= 0.10
                and qage is not None and qage <= cfg.quote_max_age_s,
                f"spread={spread} quote_age_s={qage}", f"spread<=0.10 and age<={cfg.quote_max_age_s}s",
                "Executable price must be sane (not pinned at 0/1), spread tight enough, quote fresh."))

    R.append(_g("G7", "Injury report current & accounted",
                ctx.get("injury_fresh_ok") is True and ctx.get("injuries_accounted") is True,
                f"fresh={ctx.get('injury_fresh_ok')} accounted={ctx.get('injuries_accounted')}",
                "both true",
                "Latest official injury report (with revision + retrieval times) must be loaded and "
                "material absences must be reflected in the simulation inputs."))

    lz = ctx.get("luck_z_max_abs")
    R.append(_g("G8", "Luck noise band",
                ctx.get("strategy_leans_on_flagged_team") is not True and (lz is None or lz <= 2.0),
                f"max|luck_z|={lz} leans_flagged={ctx.get('strategy_leans_on_flagged_team')}",
                "|z|<=2.0 and strategy does not lean on an out-of-band team",
                "A team winning far more (or less) than its point differential implies is probably "
                "lucky; strategies leaning on it are refused (regression risk)."))

    exp_after = ctx.get("exposure_after_units")
    R.append(_g("G9", "Risk & exposure limits", 
                ctx.get("bankroll_ok") is True and exp_after is not None
                and exp_after <= cfg.max_daily_exposure_units,
                f"exposure_after={exp_after} units", f"<={cfg.max_daily_exposure_units} units/day cap",
                "Portfolio-level caps (daily exposure, per-event cap, bankroll sufficiency) must hold "
                "after this trade. MANDATORY: cannot be outvoted.", ))

    R.append(_g("G10", "Preregistration & settlement clarity",
                ctx.get("prereg_ok") is True and ctx.get("settlement_rule_clear") is True
                and ctx.get("market_open") is True and ctx.get("demo_env_ok") is True,
                f"prereg={ctx.get('prereg_ok')} rule={ctx.get('settlement_rule_clear')} "
                f"open={ctx.get('market_open')} demo={ctx.get('demo_env_ok')}",
                "all true",
                "Strategy must be frozen in a preregistration file before its first bet, the market "
                "settlement rule must be unambiguous, the market open, and execution demo-only. "
                "MANDATORY: cannot be outvoted."))

    rep = GateReport(candidate_id=ctx.get("candidate_id", "unknown"),
                     strategy_id=ctx.get("strategy_id", "unknown"), results=R,
                     context={k: ctx.get(k) for k in
                              ("prob_model", "prob_market_pair", "ticker", "side", "event_kind")})
    return rep
