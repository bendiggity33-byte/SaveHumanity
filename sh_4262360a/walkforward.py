"""Deterministic walk-forward research engine (paper only by default).

This module is intentionally independent of the claimed canonical pipeline.
It implements a small, auditable hypothesis harness:

* Estimator A is an analytic point-differential model with home advantage
  pinned to prior measured home-win rates.
* Estimator B is a seeded Monte Carlo score simulation with rest, travel and
  injury adjustments.  Their disagreement is the headline confidence signal.
* Market-anchor weights are fitted only on earlier prediction rows.
* Every event receives ten gates.  A paper bet needs >=75% passes and all
  hard gates.  Live mode never sends an order; it returns ELIGIBLE_NOT_EXECUTED.
* Evaluation/final timestamps prevent look-ahead; a pick is hashed before its
  synthetic/official outcome is read for settlement.

No function in this module places a REST or WebSocket order.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .models import (
    DEMO_ARCHIVE_EVIDENCE, OFFICIAL_EVIDENCE, PAPER_EVIDENCE, PAPER_RECORD_CLASS,
    Observation, StrategySpec,
)
from .research_metrics import (
    gate_summary, grouped_trade_summary, prediction_summary, timing_summary, trade_summary,
)

GENESIS = "0" * 64
_ND = statistics.NormalDist()


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_json(value: Any) -> str:
    return sha256_text(canonical_json(value))


def parse_ts(value: float | str | None, default: float | None = None) -> float | None:
    """Parse epoch seconds or an ISO timestamp without local-time dependence."""
    if value is None or value == "":
        return default
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value) if math.isfinite(float(value)) else default
    text = str(value).strip()
    try:
        number = float(text)
        return number if math.isfinite(number) else default
    except ValueError:
        pass
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    except ValueError:
        return default


def _sort_timestamp(value: float | str | None) -> float:
    parsed = parse_ts(value)
    # Invalid/missing timestamps sort last and fail closed when evaluated.
    return parsed if parsed is not None else float("inf")


def iso_utc(value: float | None) -> str | None:
    if value is None:
        return None
    return datetime.fromtimestamp(value, timezone.utc).isoformat().replace("+00:00", "Z")


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return min(max(float(value), low), high)


def norm_cdf(value: float) -> float:
    return _ND.cdf(value)


def norm_ppf(value: float) -> float:
    return _ND.inv_cdf(clamp(value, 1e-9, 1 - 1e-9))


def log_loss(probability: float, outcome: int, epsilon: float = 1e-12) -> float:
    p = clamp(probability, epsilon, 1 - epsilon)
    return -(outcome * math.log(p) + (1 - outcome) * math.log(1 - p))


def ev_per_contract(probability: float, price_usd: float, fee_rate: float = 0.07) -> float:
    """Net EV per $1 contract, including the documented approximate fee."""
    if not 0.0 <= price_usd <= 1.0:
        return float("-inf")
    # Zero/one prices remain finite for audit.  Sizing separately rejects
    # boundary prices because they do not represent an executable interior
    # contract under this frozen one-unit policy.
    return probability - price_usd - fee_rate * price_usd * (1 - price_usd)


def _safe_filename(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")
    return (value or "item")[:90]


def freeze_preregistration(spec: StrategySpec, out_dir: str | Path | None = None) -> dict[str, Any]:
    """Freeze a spec by content hash, rejecting in-place threshold changes."""
    payload = spec.payload()
    digest = sha256_json(payload)
    result = {"strategy_id": spec.strategy_id, "payload_sha256": digest, "payload": payload}
    if out_dir is not None:
        directory = Path(out_dir)
        directory.mkdir(parents=True, exist_ok=True)
        safe_id = _safe_filename(spec.strategy_id)
        # A strategy ID has one frozen term set per output directory.  A new
        # hash must mean a new ID, not a silent second pre-registration.
        for existing in sorted(directory.glob(f"{safe_id}__sh-*.json")):
            old = json.loads(existing.read_text(encoding="utf-8"))
            if old.get("strategy_id") != spec.strategy_id:
                raise ValueError(f"strategy filename collision for {spec.strategy_id!r}")
            if old.get("payload_sha256") != digest:
                raise ValueError(f"strategy {spec.strategy_id!r} was frozen with different terms; use a new strategy_id")
        path = directory / f"{safe_id}__sh-{digest[:16]}.json"
        if not path.exists():
            path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        # Store a portable filename, not an absolute sandbox/output path;
        # otherwise identical runs in different directories hash differently.
        result["path"] = path.name
        result["path_basis"] = "filename within the selected output directory"
    return result


class Ledger:
    """Small tamper-evident hash chain used for picks and settlements."""

    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []

    @staticmethod
    def _hash(previous: str, ts: float, kind: str, payload_json: str) -> str:
        return sha256_text(f"{previous}|{ts:.6f}|{kind}|{payload_json}")

    def append(self, kind: str, payload: dict[str, Any], ts: float | None = None) -> dict[str, Any]:
        ts = time.time() if ts is None else float(ts)
        previous = self.entries[-1]["entry_hash"] if self.entries else GENESIS
        payload_json = canonical_json(payload)
        entry = {
            "seq": len(self.entries) + 1,
            "ts": ts,
            "kind": kind,
            "payload": payload,
            "payload_json": payload_json,
            "prev_hash": previous,
            "entry_hash": self._hash(previous, ts, kind, payload_json),
        }
        self.entries.append(entry)
        return entry

    def pick_hash(self, pick: dict[str, Any]) -> str:
        # The outcome is deliberately absent from this dictionary.
        return sha256_json(pick)

    def verify(self) -> dict[str, Any]:
        previous = GENESIS
        for entry in self.entries:
            # Verify both the serialized payload and its parsed object.  This
            # catches edits to either representation, not just hash fields.
            if entry["payload_json"] != canonical_json(entry["payload"]):
                return {"ok": False, "entries": len(self.entries), "first_bad_seq": entry["seq"]}
            expected = self._hash(previous, entry["ts"], entry["kind"], entry["payload_json"])
            if entry["prev_hash"] != previous or entry["entry_hash"] != expected:
                return {"ok": False, "entries": len(self.entries), "first_bad_seq": entry["seq"]}
            previous = entry["entry_hash"]
        return {"ok": True, "entries": len(self.entries), "first_bad_seq": None}


def _per_game(stats: dict[str, Any], key: str) -> float:
    explicit = stats.get(f"{key}_per_game")
    if explicit is not None:
        return float(explicit)
    value = float(stats.get(key) or 0.0)
    games = float(stats.get("games_played") or 0)
    # The canonical input convention is totals + games_played.  A bare value
    # without games_played is already a per-game rate.
    return value / games if games > 0 else value


def _margin_sd(spec: StrategySpec, league: str) -> float:
    return float(spec.thresholds.get("margin_sd", {}).get(league, 12.0))


def _result_available_ts(obs: Observation) -> float | None:
    """Return when the result could have been known, not merely when play ended.

    Archive/official adapters always supply ``result_available_at`` explicitly
    (usually the feed retrieval timestamp).  The final_at fallback preserves
    legacy synthetic fixtures; an explicit null never falls back to final_at.
    """
    if "result_available_at" in obs.metadata:
        return parse_ts(obs.metadata.get("result_available_at"))
    return parse_ts(obs.final_at)


def _settlement_chronology_ok(obs: Observation) -> bool:
    """Whether a claimed final has a safe pre-game/result chronology.

    ``final_at`` may be start-like in the archived adapter, so availability is
    checked independently.  Retrieval must not precede the claimed final and
    must be strictly after tip; an explicit missing availability timestamp
    never falls back to a start-like final timestamp.
    """
    if not obs.verified_final or obs.home_score is None or obs.away_score is None:
        return False
    final_ts = parse_ts(obs.final_at)
    available_ts = _result_available_ts(obs)
    evaluated_ts = parse_ts(obs.evaluated_at)
    tip_ts = parse_ts(obs.tip_time)
    if None in (final_ts, available_ts, evaluated_ts, tip_ts):
        return False
    return (evaluated_ts < tip_ts and final_ts >= tip_ts and final_ts > evaluated_ts
            and available_ts > tip_ts and available_ts >= final_ts)


def _outcome_available(obs: Observation, cutoff: float | None) -> bool:
    """Whether an observation's final was available at ``cutoff``.

    A final without a timestamp is never used for fitting.  The pre-game
    evaluation must also precede tip; otherwise the row is not a valid pick.
    """
    if cutoff is None or not _settlement_chronology_ok(obs):
        return False
    settlement_class = obs.metadata.get("settlement_evidence_class", obs.evidence_class)
    if settlement_class not in (OFFICIAL_EVIDENCE, PAPER_EVIDENCE):
        return False
    available_ts = _result_available_ts(obs)
    evaluated_ts = parse_ts(obs.evaluated_at)
    return available_ts is not None and available_ts <= cutoff and evaluated_ts is not None


def _history_row_available(row: dict[str, Any], cutoff: float | None) -> bool:
    if cutoff is None:
        return False
    if "result_available_at" in row:
        available_ts = parse_ts(row.get("result_available_at"))
    else:
        available_ts = parse_ts(row.get("final_at"))
    final_ts = parse_ts(row.get("final_at"))
    evaluated_ts = parse_ts(row.get("evaluated_at"))
    tip_ts = parse_ts(row.get("tip_time"))
    if None in (available_ts, final_ts, evaluated_ts, tip_ts):
        return False
    return (evaluated_ts < tip_ts and final_ts >= tip_ts and final_ts > evaluated_ts
            and available_ts > tip_ts and available_ts >= final_ts and available_ts <= cutoff)


def _home_win_rate(prior: list[Observation], league: str, default: float,
                   cutoff: float | None = None) -> tuple[float, str]:
    games = [o for o in prior if o.league == league and _outcome_available(o, cutoff)]
    if not games:
        return default, "pre-registered-prior-no-available-prior-finals"
    rate = sum(1 for o in games if o.home_score > o.away_score) / len(games)
    return rate, f"measured-from-{len(games)}-available-prior-finals"


def _rest_penalty(rest_days: int, travel_miles: float) -> float:
    # Transparent modelling assumption, not a fitted live coefficient.
    rest = max(0, 2 - int(rest_days)) * 0.25
    travel = max(0.0, float(travel_miles) - 1000.0) / 1000.0 * 0.10
    return rest + travel


def _expected_scores(obs: Observation, hca: float) -> tuple[float, float, float, float]:
    home_pf = _per_game(obs.home_stats, "points_for")
    home_pa = _per_game(obs.home_stats, "points_against")
    away_pf = _per_game(obs.away_stats, "points_for")
    away_pa = _per_game(obs.away_stats, "points_against")
    home_injury = float(obs.metadata.get("home_injury_points", obs.injury_adjustment))
    away_injury = float(obs.metadata.get("away_injury_points", 0.0))
    home_rest = _rest_penalty(obs.rest_home_days, obs.travel_home_miles)
    away_rest = _rest_penalty(obs.rest_away_days, obs.travel_away_miles)
    home = (home_pf + away_pa) / 2.0 + hca / 2.0 - home_rest - home_injury
    away = (away_pf + home_pa) / 2.0 - hca / 2.0 - away_rest - away_injury
    return home, away, home_rest, away_rest


def _analytic_home_probability(obs: Observation, hca: float, sd: float,
                               injury_adjustment: float | None = None) -> float:
    adjustment = obs.injury_adjustment if injury_adjustment is None else injury_adjustment
    home, away, _, _ = _expected_scores(obs, hca)
    if injury_adjustment is not None:
        home += adjustment  # caller supplies the difference from current injury state
    return norm_cdf((home - away) / sd)


def _simulate_b(obs: Observation, hca: float, n_sims: int, seed: int) -> dict[str, Any]:
    home, away, _, _ = _expected_scores(obs, hca)
    rng = random.Random(seed)
    # A shared pace shock induces same-game correlation for later parlay work;
    # independent score noise keeps this estimator distinct from estimator A.
    home_sd = max(4.0, math.sqrt(max(home, 1.0)) * 1.8)
    away_sd = max(4.0, math.sqrt(max(away, 1.0)) * 1.8)
    wins = 0.0
    home_total = 0.0
    away_total = 0.0
    ties = 0
    for _ in range(n_sims):
        pace = rng.gauss(1.0, 0.05)
        home_score = max(0.0, rng.gauss(home * pace, home_sd))
        away_score = max(0.0, rng.gauss(away * pace, away_sd))
        home_total += home_score
        away_total += away_score
        if home_score > away_score:
            wins += 1.0
        elif home_score == away_score:
            ties += 1
            wins += 0.5
    probability = wins / n_sims
    return {
        "p_home": probability,
        "mean_home_score": home_total / n_sims,
        "mean_away_score": away_total / n_sims,
        "tie_rate": ties / n_sims,
        "mc_stderr": math.sqrt(max(probability * (1 - probability), 0.0) / n_sims),
        "n_sims": n_sims,
        "seed": seed,
    }


def _pythagorean_probability(stats: dict[str, Any], league: str, spec: StrategySpec) -> float:
    pf = _per_game(stats, "points_for")
    pa = _per_game(stats, "points_against")
    if pf <= 0 or pa <= 0:
        return 0.5
    exponent = float(spec.thresholds.get("pythagorean_exponent", {}).get(league, 10.0))
    # Log-space avoids overflow for basketball's large exponent.
    log_ratio = exponent * (math.log(pa) - math.log(pf))
    if log_ratio > 700:
        return 0.0
    if log_ratio < -700:
        return 1.0
    return 1.0 / (1.0 + math.exp(log_ratio))


def luck_zscore(obs: Observation, spec: StrategySpec) -> tuple[float, bool]:
    """Pre-game Pythagorean luck diagnostic; no future results are used."""
    stats = obs.home_stats
    games = int(stats.get("games_played") or 0)
    if games < 4:
        return 0.0, False
    wins = float(stats.get("wins") or 0.0)
    p = clamp(_pythagorean_probability(stats, obs.league, spec), 0.01, 0.99)
    expected = p * games
    variance = games * p * (1 - p)
    if variance <= 0:
        return 0.0, False
    return (wins - expected) / math.sqrt(variance), True


def calibration_summary(history: list[dict[str, Any]], min_events: int = 8) -> dict[str, Any]:
    """Out-of-sample log-loss weights using only earlier prediction rows."""
    valid = [r for r in history if r.get("y") in (0, 1)
             and r.get("p_model") is not None and r.get("p_market") is not None]
    if not valid:
        return {"n": 0, "model_logloss": None, "market_logloss": None,
                "w_model": 0.5, "w_market": 0.5, "calibrated": False}
    model_loss = statistics.fmean(log_loss(float(r["p_model"]), int(r["y"])) for r in valid)
    market_loss = statistics.fmean(log_loss(float(r["p_market"]), int(r["y"])) for r in valid)
    # Inverse-loss weights are deliberately regularized; they are not a claim
    # that either estimator is true.  Calibration starts only after min_events.
    model_inv = 1.0 / max(model_loss, 0.05)
    market_inv = 1.0 / max(market_loss, 0.05)
    total = model_inv + market_inv
    return {
        "n": len(valid), "model_logloss": model_loss, "market_logloss": market_loss,
        "w_model": model_inv / total, "w_market": market_inv / total,
        "calibrated": len(valid) >= min_events,
    }


def size_trade(*, probability: float, price_usd: float, disagreement: float,
               ev_usd: float, spec: StrategySpec, bankroll_usd: float = 1000.0) -> dict[str, Any]:
    """Standardized 1-unit confidence ladder with a hard one-unit cap."""
    thresholds = spec.thresholds
    if (not math.isfinite(float(probability)) or not 0.0 < float(probability) < 1.0
            or not math.isfinite(float(ev_usd)) or not 0.0 < float(price_usd) < 1.0
            or ev_usd <= 0):
        units, tier = 0.0, "None"
    elif (disagreement <= float(thresholds["tier_high_max_disagreement"])
          and ev_usd >= float(thresholds["tier_high_min_ev_usd"])):
        units, tier = float(thresholds["tier_high_units"]), "High"
    elif (disagreement <= float(thresholds["tier_medium_max_disagreement"])
          and ev_usd >= float(thresholds["tier_medium_min_ev_usd"])):
        units, tier = float(thresholds["tier_medium_units"]), "Medium"
    elif ev_usd >= float(thresholds["min_ev_per_contract_usd"]):
        units, tier = float(thresholds["tier_low_units"]), "Low"
    else:
        units, tier = 0.0, "None"
    units = min(units, float(thresholds["max_units_per_trade"]))
    unit_usd = bankroll_usd * float(thresholds["unit_fraction"])
    contracts = int(math.floor(units * unit_usd / price_usd)) if units > 0 else 0
    return {"units": units, "tier": tier, "unit_usd": unit_usd,
            "contracts": contracts, "notional_usd": contracts * price_usd,
            "reason": f"{tier} tier; disagreement={disagreement:.4f}; EV=${ev_usd:.4f}; "
                      f"1 unit=${unit_usd:.2f}; cap={thresholds['max_units_per_trade']} unit"}


def _liquidity_ok(spread_usd: float | None, value: float | None,
                  metric: str, thresholds: dict[str, Any]) -> bool:
    """Check spread and the explicitly named liquidity field, fail closed."""
    if spread_usd is None or not math.isfinite(float(spread_usd)) \
            or not 0 <= float(spread_usd) <= float(thresholds["max_spread_usd"]):
        return False
    if value is None:
        return False
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    if not math.isfinite(number):
        return False
    if metric == "open_interest":
        return number >= int(thresholds["min_open_interest"])
    if metric in ("volume_24h_fp", "volume_fp"):
        # Positive volume is a transparent archive proxy.  It is not OI and
        # the report carries the metric name on every gate row.
        minimum = thresholds.get("min_volume_24h_fp", thresholds.get("min_volume_fp", 0.0))
        return number >= float(minimum)
    return False


def _liquidity_detail(metric: str, thresholds: dict[str, Any]) -> str:
    if metric == "open_interest":
        return f"spread<=${thresholds['max_spread_usd']} and OI>={thresholds['min_open_interest']}"
    if metric in ("volume_24h_fp", "volume_fp"):
        minimum = thresholds.get("min_volume_24h_fp", thresholds.get("min_volume_fp", 0.0))
        return (f"spread<=${thresholds['max_spread_usd']} and named {metric}>="
                f"{minimum}; this is a volume proxy, not open interest")
    return f"unknown liquidity metric {metric!r}; gate fails closed"


def evaluate_gates(*, obs: Observation, spec: StrategySpec, mode: str,
                   freshness_hours: float | None, provenance_ok: bool,
                   ev_usd: float, disagreement: float, luck_z: float,
                   luck_available: bool, n_sims: int, mc_stderr: float,
                   injury_swing: float, spread_usd: float | None,
                   open_interest: int | None, exposure_after_fraction: float,
                   units_planned: float, contracts: int, duplicate: bool,
                   daily_units_after: float, liquidity_metric: str = "open_interest",
                   quote_age_hours: float | None = None,
                   entry_price_usd: float | None = None,
                   selected_side: str | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Evaluate exactly ten gates; missing evidence is a failure, not a pass.

    ``liquidity_metric`` may be ``open_interest`` or the explicitly named
    ``volume_24h_fp`` archive field.  The latter is a liquidity proxy, never
    silently relabelled as open interest.  ``quote_age_hours`` is optional for
    legacy observations; archive adapters always provide it.
    """
    t = spec.thresholds

    def gate(name: str, passed: bool, value: Any, detail: str) -> dict[str, Any]:
        return {"gate_name": name, "passed": bool(passed), "value": value, "detail": detail}

    tip_ok = obs.tip_time is not None and parse_ts(obs.tip_time) is not None
    evaluated_ok = parse_ts(obs.evaluated_at) is not None
    retrieved_ok = parse_ts(obs.retrieved_at) is not None
    tip_order_ok = (tip_ok and evaluated_ok
                    and parse_ts(obs.evaluated_at) < parse_ts(obs.tip_time))
    final_timing_ok = True
    if obs.verified_final:
        # A claimed final needs scores, an auditable final time, and an
        # independent result-availability time that cannot predate tip/final.
        final_timing_ok = _settlement_chronology_ok(obs)
    quote_age_ok = True
    if quote_age_hours is not None:
        try:
            quote_age_ok = (math.isfinite(float(quote_age_hours))
                            and 0 <= float(quote_age_hours) <= float(t.get("max_quote_age_hours", t["max_data_age_hours"])))
        except (TypeError, ValueError):
            quote_age_ok = False
    fresh_ok = (tip_ok and evaluated_ok and retrieved_ok and tip_order_ok and final_timing_ok
                and freshness_hours is not None
                and 0 <= freshness_hours <= float(t["max_data_age_hours"])
                and quote_age_ok)
    entry_price_ok = True
    if entry_price_usd is not None:
        try:
            entry_price_ok = (float(t.get("min_entry_price_usd", 0.0)) <= float(entry_price_usd)
                              <= float(t.get("max_entry_price_usd", 1.0)))
        except (TypeError, ValueError):
            entry_price_ok = False
    side_ok = selected_side is None or selected_side in t.get("allowed_sides", ("yes", "no"))
    gates = [
        gate("FRESHNESS", fresh_ok,
             {"age_hours": freshness_hours, "valid_tip": tip_ok, "valid_evaluated": evaluated_ok,
              "valid_retrieved": retrieved_ok, "strictly_before_tip": tip_order_ok,
              "valid_final_timing": final_timing_ok, "quote_age_hours": quote_age_hours,
              "quote_age_ok": quote_age_ok},
             f"valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; "
             f"verified finals require scores, final_at >= tip and > evaluation, and result availability > tip and >= final_at; "
             f"age must be 0..{t['max_data_age_hours']}h; quote age must be within "
             f"{t.get('max_quote_age_hours', t['max_data_age_hours'])}h when supplied"),
        gate("PROVENANCE", provenance_ok, provenance_ok,
             "paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; "
             "live calibration may use only live evidence"),
        gate("EDGE_EV", ev_usd >= float(t["min_ev_per_contract_usd"]), round(ev_usd, 6),
             f"net EV/contract >= ${t['min_ev_per_contract_usd']}"),
        gate("AGREEMENT", disagreement <= float(t["max_estimator_disagreement"]), round(disagreement, 6),
             f"|A-B| <= {t['max_estimator_disagreement']}"),
        gate("LUCK_BAND", luck_available and abs(luck_z) <= float(t["max_luck_z"]),
             {"z": round(luck_z, 5), "available": luck_available},
             f"pre-game |luck z| <= {t['max_luck_z']} and sufficient season history"),
        gate("SAMPLE_MC", n_sims >= int(t["min_simulations"]) and mc_stderr <= float(t["max_mc_stderr"]),
             {"n_sims": n_sims, "mc_stderr": round(mc_stderr, 6)},
             f"n_sims>={t['min_simulations']} and MC stderr<={t['max_mc_stderr']}"),
        gate("INJURY_RISK", obs.injury_status_known and injury_swing <= float(t["max_injury_swing"])
             and not obs.relied_player_out_unpriced,
             {"injury_swing": round(injury_swing, 6), "status_known": obs.injury_status_known,
              "unpriced_out": obs.relied_player_out_unpriced},
             "injury status known, swing within band, and no unpriced relied-player OUT"),
        gate("LIQUIDITY", _liquidity_ok(
                 spread_usd, open_interest, liquidity_metric, t),
             {"spread_usd": spread_usd, "liquidity_metric": liquidity_metric,
              "liquidity_value": open_interest},
             _liquidity_detail(liquidity_metric, t)),
        gate("CONCENTRATION", exposure_after_fraction <= float(t["max_event_exposure_fraction"]),
             round(exposure_after_fraction, 6), f"event exposure<={t['max_event_exposure_fraction']} of bankroll"),
        gate("RISK_LIMITS", units_planned > 0 and contracts > 0 and not duplicate
             and daily_units_after <= float(t["max_daily_units"]) and mode in ("paper", "live")
             and entry_price_ok and side_ok,
             {"units": units_planned, "contracts": contracts, "duplicate": duplicate,
              "daily_units_after": daily_units_after, "mode": mode,
              "entry_price_usd": entry_price_usd, "entry_price_ok": entry_price_ok,
              "selected_side": selected_side, "side_ok": side_ok},
             "positive capped stake, no duplicate, daily unit cap, frozen entry price/side bounds; "
             "harness never sends orders"),
    ]
    passed = sum(g["passed"] for g in gates)
    fraction = passed / len(gates)
    by_name = {g["gate_name"]: g["passed"] for g in gates}
    hard_ok = all(by_name.get(name, False) for name in t["hard_gates"])
    threshold_ok = fraction >= float(t["gate_pass_fraction"])
    eligible = (threshold_ok and hard_ok and units_planned > 0 and contracts > 0
                and tip_order_ok and evaluated_ok and retrieved_ok)
    decision = {
        "eligible": eligible, "passed": passed, "total": len(gates),
        "fraction": fraction, "hard_ok": hard_ok, "threshold_met": threshold_ok,
        "failed": [g["gate_name"] for g in gates if not g["passed"]],
    }
    return gates, decision


def _valid_settled_numeric(record: dict[str, Any]) -> bool:
    """Whether a legacy paper row has finite, positive-stake PnL inputs.

    This is only a numeric guard; evidence eligibility is enforced by the
    independent ROI reproducer.  No missing value is converted to zero.
    """
    if record.get("decision") != "BET" or record.get("outcome") not in ("win", "loss"):
        return False
    try:
        stake = float(record.get("stake_usd"))
        pnl = float(record.get("pnl_usd"))
    except (TypeError, ValueError):
        return False
    return math.isfinite(stake) and math.isfinite(pnl) and stake > 0


def _performance(records: list[dict[str, Any]], bankroll_usd: float = 1000.0) -> dict[str, Any]:
    paper = [r for r in records if r["decision"] == "BET"]
    settled = [r for r in paper if _valid_settled_numeric(r)]
    cost = math.fsum(float(r["stake_usd"]) for r in settled)
    pnl = math.fsum(float(r["pnl_usd"]) for r in settled)
    wins = sum(r["outcome"] == "win" for r in settled)
    by_type: dict[str, dict[str, Any]] = {}
    for r in settled:
        key = r["event_type"]
        row = by_type.setdefault(key, {"n": 0, "wins": 0, "cost_usd": 0.0, "pnl_usd": 0.0})
        row["n"] += 1
        row["wins"] += r["outcome"] == "win"
        row["cost_usd"] += float(r["stake_usd"])
        row["pnl_usd"] += float(r["pnl_usd"])
    for row in by_type.values():
        row["roi_pct"] = row["pnl_usd"] / row["cost_usd"] * 100 if row["cost_usd"] else None
        row["reliable"] = row["n"] >= 5
    by_evidence: dict[str, dict[str, Any]] = defaultdict(lambda: {
        "evaluations": 0, "paper_trades": 0, "settled_paper_trades": 0,
        "wins": 0, "cost_basis_usd": 0.0, "paper_pnl_usd": 0.0,
    })
    for record in records:
        evidence_class = record["market_conditions"]["evidence_class"]
        row = by_evidence[evidence_class]
        row["evaluations"] += 1
        if record["decision"] == "BET":
            row["paper_trades"] += 1
        if _valid_settled_numeric(record):
            row["settled_paper_trades"] += 1
            row["wins"] += int(record["outcome"] == "win")
            row["cost_basis_usd"] += float(record["stake_usd"])
            row["paper_pnl_usd"] += float(record["pnl_usd"])
    for row in by_evidence.values():
        row["paper_roi_pct"] = (row["paper_pnl_usd"] / row["cost_basis_usd"] * 100
                                 if row["cost_basis_usd"] else None)
    evidence_class_counts = {
        "synthetic_fixture": sum(
            r["market_conditions"]["evidence_class"] == PAPER_EVIDENCE for r in records),
        "paper": sum(r.get("paper_record_class") == PAPER_RECORD_CLASS for r in records),
        DEMO_ARCHIVE_EVIDENCE: sum(
            r["market_conditions"]["evidence_class"] == DEMO_ARCHIVE_EVIDENCE for r in records),
        OFFICIAL_EVIDENCE: sum(
            r["market_conditions"].get("settlement_evidence_class") == OFFICIAL_EVIDENCE
            for r in records),
    }
    detailed_trades = trade_summary(records, bankroll_usd=bankroll_usd)
    return {
        "evaluations": len(records), "paper_trades": len(paper),
        "verified_demo_trades": 0, "settled_paper_trades": len(settled),
        "rejected": sum(r["decision"] == "REJECT" for r in records),
        "eligible_not_executed": sum(r["decision"] == "ELIGIBLE_NOT_EXECUTED" for r in records),
        "open_paper_trades": sum(r["decision"] == "BET" and r["outcome"] == "open" for r in records),
        "cost_basis_usd": cost, "paper_pnl_usd": pnl,
        "paper_roi_pct": pnl / cost * 100 if cost else None,
        "paper_win_rate": wins / len(settled) if settled else None,
        "win_rate_ci95": detailed_trades["win_rate_ci95"],
        "max_drawdown_usd": detailed_trades["max_drawdown_usd"],
        "max_drawdown_pct_of_bankroll": detailed_trades["max_drawdown_pct_of_bankroll"],
        "profit_factor": detailed_trades["profit_factor"],
        "risk_reward_ratio": detailed_trades["risk_reward_ratio"],
        "mean_ev_per_contract": detailed_trades["mean_ev_per_contract"],
        "gate_summary": gate_summary(records),
        "by_event_type": by_type,
        "by_evidence_class": dict(by_evidence),
        "evidence_class_counts": evidence_class_counts,
        "evidence_note": "Paper records, synthetic-fixture inputs, archived-demo quotes, and official finals are separate; no paper PnL is a verified-demo fill",
    }


def _suggestions(records: list[dict[str, Any]], performance: dict[str, Any]) -> list[dict[str, str]]:
    suggestions: list[dict[str, str]] = []
    if performance["settled_paper_trades"] < 30:
        suggestions.append({
            "title": "Collect more out-of-sample events before changing thresholds",
            "rationale": f"only {performance['settled_paper_trades']} settled paper trades; "
                         "threshold tuning now would overfit",
            "status": "proposed", "experiment_result": "not promoted; frozen specs unchanged",
        })
    rejected = [r for r in records if r["decision"] == "REJECT"]
    failed: dict[str, int] = defaultdict(int)
    for record in rejected:
        for name in record["failed_gates"]:
            failed[name] += 1
    if failed:
        name, count = max(failed.items(), key=lambda item: item[1])
        suggestions.append({
            "title": f"Investigate repeated {name} rejection before loosening any gate",
            "rationale": f"{name} blocked {count} evaluation(s); improve data/calibration or reject the edge",
            "status": "proposed", "experiment_result": "no gate relaxation applied",
        })
    if performance["paper_roi_pct"] is not None and performance["paper_roi_pct"] < 0:
        suggestions.append({
            "title": "Prune the losing variant only after a held-out confirmation",
            "rationale": f"paper ROI={performance['paper_roi_pct']:.2f}% on "
                         f"{performance['settled_paper_trades']} trades; synthetic results are not live evidence",
            "status": "proposed", "experiment_result": "awaiting out-of-sample confirmation",
        })
    return suggestions


def run_walkforward(observations: Iterable[Observation | dict[str, Any]],
                    spec: StrategySpec | None = None, *, mode: str = "paper",
                    bankroll_usd: float = 1000.0, n_sims: int = 2000,
                    seed: int = 20261225, out_dir: str | Path | None = None,
                    record_callback=None, resume_state: dict[str, Any] | None = None,
                    state_callback=None) -> dict[str, Any]:
    """Run a chronological, no-lookahead research cycle.

    ``mode='paper'`` creates paper records only.  ``mode='live'`` performs the
    same read-only evaluation but labels eligible rows ELIGIBLE_NOT_EXECUTED;
    this harness has no order placement path.
    """
    if mode not in ("paper", "live"):
        raise ValueError("mode must be 'paper' or 'live'")
    spec = spec or StrategySpec(
        strategy_id="SH-STRAT-005-walkforward-calibration-v1",
        signal="Analytic pinned-HCA margin vs Monte Carlo score simulation; market-anchor log-loss blend",
        universe=("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball"),
    )
    preregistration = freeze_preregistration(spec, out_dir)
    ledger = Ledger()
    prior_observations: list[Observation] = []
    prediction_history: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    seen_games: set[str] = set()
    daily_units: dict[str, float] = defaultdict(float)
    records: list[dict[str, Any]] = []
    ordered = [o if isinstance(o, Observation) else Observation.from_dict(o) for o in observations]
    ordered.sort(key=lambda o: (_sort_timestamp(o.evaluated_at),
                                _sort_timestamp(o.tip_time), o.date, o.game_id))
    start_index = 0
    if resume_state is not None:
        expected = {
            "strategy_id": spec.strategy_id,
            "strategy_payload_sha256": preregistration["payload_sha256"],
            "seed": seed,
            "n_sims": n_sims,
        }
        for field_name, value in expected.items():
            if field_name in resume_state and resume_state[field_name] != value:
                raise ValueError(f"resume checkpoint {field_name} does not match this run")
        start_index = int(resume_state.get("next_index", 0))
        if not 0 <= start_index <= len(ordered):
            raise ValueError("resume checkpoint next_index is outside the input")
        records = list(resume_state.get("records", []))
        if len(records) != start_index:
            raise ValueError("resume checkpoint records/next_index mismatch")
        prior_observations = [Observation.from_dict(row)
                              for row in resume_state.get("prior_observations", [])]
        prediction_history = list(resume_state.get("prediction_history", []))
        seen_keys = set(resume_state.get("seen_keys", []))
        seen_games = set(resume_state.get("seen_games", []))
        daily_units = defaultdict(float, resume_state.get("daily_units", {}))
        ledger.entries = list(resume_state.get("ledger_entries", []))
        if not ledger.verify()["ok"]:
            raise ValueError("resume checkpoint ledger failed verification")

    for offset, obs in enumerate(ordered[start_index:], start=start_index):
        if obs.game_id in seen_games:
            raise ValueError(f"duplicate game_id in walk-forward input: {obs.game_id}")
        seen_games.add(obs.game_id)
        # Missing timestamps are invalid evidence, not a reason to invent a
        # current time.  Freshness will fail closed and the row is still logged.
        retrieved_ts = parse_ts(obs.retrieved_at)
        evaluated_ts = parse_ts(obs.evaluated_at)
        tip_ts = parse_ts(obs.tip_time)
        final_ts = parse_ts(obs.final_at)
        freshness = ((evaluated_ts - retrieved_ts) / 3600.0
                     if evaluated_ts is not None and retrieved_ts is not None else None)
        ledger_ts = evaluated_ts if evaluated_ts is not None else 0.0
        sd = _margin_sd(spec, obs.league)
        default_hwr = float(spec.thresholds["default_home_win_rate"])
        measured_hwr, hwr_source = _home_win_rate(
            prior_observations, obs.league, default_hwr, cutoff=evaluated_ts)
        # Pin HCA to the measured rate, with a conservative neutral boundary.
        hca = sd * norm_ppf(clamp(measured_hwr, 0.5001, 0.85))
        home_neutral = (_per_game(obs.home_stats, "points_for")
                        + _per_game(obs.away_stats, "points_against")) / 2.0
        away_neutral = (_per_game(obs.away_stats, "points_for")
                        + _per_game(obs.home_stats, "points_against")) / 2.0
        expected_margin_a = (home_neutral - away_neutral) / 2.0 + hca
        p_a = norm_cdf(expected_margin_a / sd)
        b = _simulate_b(obs, hca, n_sims, seed + sum(ord(c) for c in obs.game_id))
        p_b = b["p_home"]
        disagreement = abs(p_a - p_b)
        blend = (p_a + p_b) / 2.0
        # Synthetic fixtures may test the walk-forward mechanism but never
        # calibrate an official/live market anchor.  Official-input paper runs
        # and live runs may use only rows with the same evidence class.
        calibration_class = obs.metadata.get("calibration_class", obs.evidence_class)
        eligible_history = [
            row for row in prediction_history
            if calibration_class in (OFFICIAL_EVIDENCE, DEMO_ARCHIVE_EVIDENCE)
            and row.get("calibration_class", row.get("evidence_class")) == calibration_class
            and _history_row_available(row, evaluated_ts)
        ]
        calibration = calibration_summary(
            eligible_history, int(spec.thresholds["min_calibration_events"]))
        if calibration["calibrated"]:
            final_home = (calibration["w_model"] * blend
                          + calibration["w_market"] * obs.market_home_price)
        else:
            # Before enough prior events, retain the raw model blend rather
            # than silently treating an uncalibrated weight as validated.
            final_home = blend
        final_home = clamp(final_home, 0.001, 0.999)

        # Price both sides in YES/NO terms; never invert an away market silently.
        home_price = float(obs.market_home_price)
        if obs.market_away_price is None:
            # A complement is only an assumption.  It may be used to evaluate
            # a candidate, but a NO-side selection without an explicit away
            # price is blocked by provenance rather than silently treated as a
            # verified Kalshi quote.
            away_price = 1.0 - home_price
            away_price_basis = "complement_assumption_not_verified"
        else:
            away_price = float(obs.market_away_price)
            away_price_basis = "explicit_away_price"
        fee_rate = float(spec.thresholds["fee_rate"])
        ev_home = ev_per_contract(final_home, home_price, fee_rate)
        ev_away = ev_per_contract(1.0 - final_home, away_price, fee_rate)
        side = "yes" if ev_home >= ev_away else "no"
        selected_price_verified = side == "yes" or obs.market_away_price is not None
        price = home_price if side == "yes" else away_price
        probability = final_home if side == "yes" else 1.0 - final_home
        ev = ev_home if side == "yes" else ev_away
        sizing = size_trade(probability=probability, price_usd=price,
                            disagreement=disagreement, ev_usd=ev, spec=spec,
                            bankroll_usd=bankroll_usd)
        units = float(sizing["units"])
        contracts = int(sizing["contracts"])
        key = sha256_json({"strategy": spec.strategy_id, "game": obs.game_id,
                           "ticker": obs.market_ticker, "side": side, "date": obs.date})[:24]
        duplicate = key in seen_keys
        seen_keys.add(key)
        z_home, home_luck_available = luck_zscore(obs, spec)
        # The away diagnostic is computed independently from its own pre-game row.
        away_obs = Observation(**{**obs.to_dict(), "home": obs.away, "away": obs.home,
                                  "home_stats": obs.away_stats, "away_stats": obs.home_stats})
        z_away, away_luck_available = luck_zscore(away_obs, spec)
        luck_available = home_luck_available and away_luck_available
        luck_z = max(abs(z_home), abs(z_away))
        # Healthy counterfactual for the injury swing, using the same analytic model.
        current_home, current_away, _, _ = _expected_scores(obs, hca)
        healthy_home = current_home + float(obs.metadata.get("home_injury_points", obs.injury_adjustment))
        healthy_away = current_away + float(obs.metadata.get("away_injury_points", 0.0))
        current_p = norm_cdf((current_home - current_away) / sd)
        healthy_p = norm_cdf((healthy_home - healthy_away) / sd)
        injury_swing = abs(current_p - healthy_p)
        existing_exposure = float(obs.metadata.get("open_exposure_fraction", 0.0))
        new_exposure = contracts * price / bankroll_usd if contracts else 0.0
        exposure_after = existing_exposure + new_exposure
        daily_after = daily_units[obs.date] + units
        stats_complete = bool(obs.metadata.get("stats_complete", True))
        quote_valid = bool(obs.metadata.get("quote_valid", True))
        settlement_class = obs.metadata.get("settlement_evidence_class", obs.evidence_class)
        provenance_ok = selected_price_verified and stats_complete and quote_valid and (
            (mode == "paper" and obs.evidence_class == PAPER_EVIDENCE
             and obs.source_url.startswith("seed-fixture://"))
            or (obs.evidence_class == OFFICIAL_EVIDENCE and bool(obs.source_url)
                and bool(obs.metadata.get("payload_sha256")))
            or (mode == "paper" and obs.evidence_class == DEMO_ARCHIVE_EVIDENCE
                and obs.source_url.startswith("kalshi-demo-archive://")
                and bool(obs.metadata.get("payload_sha256"))
                and obs.metadata.get("market_source") == "kalshi_demo_archive"
                and settlement_class == OFFICIAL_EVIDENCE
                and bool(obs.metadata.get("settlement_source_url"))
                and bool(obs.metadata.get("settlement_payload_sha256")))
        )
        gates, gate_decision = evaluate_gates(
            obs=obs, spec=spec, mode=mode, freshness_hours=freshness,
            provenance_ok=provenance_ok, ev_usd=ev, disagreement=disagreement,
            luck_z=luck_z, luck_available=luck_available, n_sims=n_sims,
            mc_stderr=b["mc_stderr"], injury_swing=injury_swing,
            spread_usd=obs.spread_usd,
            open_interest=obs.metadata.get("liquidity_value", obs.open_interest),
            exposure_after_fraction=exposure_after, units_planned=units,
            contracts=contracts, duplicate=duplicate, daily_units_after=daily_after,
            liquidity_metric=obs.metadata.get("liquidity_metric", "open_interest"),
            quote_age_hours=obs.metadata.get("quote_age_hours"),
            entry_price_usd=price, selected_side=side,
        )
        eligible = gate_decision["eligible"]
        if eligible and mode == "paper":
            decision = "BET"
            if obs.evidence_class == PAPER_EVIDENCE:
                execution_class = "paper_synthetic"
            elif obs.evidence_class == DEMO_ARCHIVE_EVIDENCE:
                execution_class = "paper_demo_archive_official_final"
            else:
                execution_class = "paper_official_inputs"
        elif eligible:
            decision = "ELIGIBLE_NOT_EXECUTED"
            execution_class = "not_executed"
        else:
            decision = "REJECT"
            execution_class = "rejected"

        # Hash the pick before reading the outcome for settlement.  The pick
        # contains no score, winner, PnL, or settlement field.
        pick_hash = None
        published_before_tip = False
        if eligible:
            pick = {
                "strategy_id": spec.strategy_id, "game_id": obs.game_id,
                "ticker": obs.market_ticker, "side": side, "price_usd": price,
                "model_prob": probability, "units": units, "contracts": contracts,
                "published_at": iso_utc(evaluated_ts), "event_start": iso_utc(tip_ts),
            }
            pick_hash = ledger.pick_hash(pick)
            ledger.append("pick", {"pick_sha256": pick_hash, **pick}, ts=ledger_ts)
            # FRESHNESS includes the strict pre-tip requirement, so an eligible
            # row here always has a valid hash timestamp and remains at ten gates.
            published_before_tip = evaluated_ts < tip_ts

        settled = _settlement_chronology_ok(obs)
        home_won = (obs.home_score > obs.away_score) if settled else None
        counterfactual = None
        if settled:
            counterfactual = "win" if ((home_won and side == "yes") or (not home_won and side == "no")) else "loss"
        outcome = None
        pnl = None
        roi = None
        settlement_source = "NOT_SETTLED"
        if decision == "BET":
            daily_units[obs.date] += units
            if settled:
                outcome = counterfactual
                fee = fee_rate * price * (1 - price)
                stake = contracts * (price + fee)
                pnl = contracts * ((1 - price) - fee) if outcome == "win" else -stake
                roi = pnl / stake if stake else None
                if settlement_class == PAPER_EVIDENCE:
                    settlement_source = "SYNTHETIC_FIXTURE_NOT_OFFICIAL"
                elif obs.evidence_class == DEMO_ARCHIVE_EVIDENCE:
                    settlement_source = "OFFICIAL_FINAL_PAPER_SETTLEMENT_DEMO_ARCHIVE_ENTRY"
                else:
                    settlement_source = "OFFICIAL_INPUT_PAPER_SETTLEMENT"
                ledger.append("settlement", {
                    "game_id": obs.game_id, "pick_sha256": pick_hash,
                    "outcome": outcome, "pnl_usd": pnl,
                    "source": settlement_source, "verified_official": settlement_class == OFFICIAL_EVIDENCE,
                    "market_evidence_class": obs.evidence_class,
                }, ts=ledger_ts)
            else:
                outcome = "open"
                settlement_source = "AWAITING_VERIFIED_FINAL"
        elif decision == "ELIGIBLE_NOT_EXECUTED":
            settlement_source = "NOT_EXECUTED_BY_THIS_HARNESS"
        else:
            settlement_source = "COUNTERFACTUAL_ONLY_NOT_A_TRADE"

        failed = gate_decision["failed"]
        gate_text = ", ".join(f"{g['gate_name']}={'PASS' if g['passed'] else 'FAIL'}" for g in gates)
        entry_reason = (
            f"{spec.strategy_id}: A={p_a:.4f}, B={p_b:.4f}, disagreement={disagreement:.4f} "
            f"(headline); blend={blend:.4f}; market-anchor final home={final_home:.4f} "
            f"(calibrated={calibration['calibrated']}, n={calibration['n']}); "
            f"side={side.upper()} price=${price:.4f} "
            f"({away_price_basis if side == 'no' else 'explicit_home_price'}), "
            f"model side p={probability:.4f}, net EV=${ev:.4f}/contract; "
            f"{gate_decision['passed']}/{gate_decision['total']} gates "
            f"({gate_decision['fraction']:.1%}); sizing={sizing['reason']}. "
            + (f"Accepted for PAPER ONLY; no order sent. Gates: {gate_text}."
               if decision == "BET" else
               f"Eligible but NOT EXECUTED by this harness. Gates: {gate_text}."
               if decision == "ELIGIBLE_NOT_EXECUTED" else
               f"Rejected/no position; failed={failed or ['none']}. Gates: {gate_text}.")
        )
        if decision == "BET":
            exit_reason = (f"Settled from {settlement_source}: {obs.away} {obs.away_score} @ "
                           f"{obs.home} {obs.home_score}; outcome={outcome}; PnL=${pnl:.4f}."
                           if settled else "Hold to verified final; no settlement or PnL claimed.")
        elif decision == "ELIGIBLE_NOT_EXECUTED":
            exit_reason = "No position opened; no exit or order is permitted by this research harness."
        else:
            exit_reason = "No entry position; counterfactual outcome is excluded from trade ROI."
        concerns = list(failed)
        if side == "no" and not selected_price_verified:
            concerns.append("NO-side price is only a complement assumption; explicit away quote required")
        if decision == "BET":
            concerns.append("paper-only evidence; not a verified demo fill")
        if obs.verified_final and not _settlement_chronology_ok(obs):
            concerns.append("verified-final settlement chronology is invalid or incomplete")
        record = {
            "evaluation_id": len(records) + 1, "game_id": obs.game_id, "date": obs.date,
            "league": obs.league, "event_type": obs.metadata.get("event_type", "full_game_moneyline"),
            "home": obs.home, "away": obs.away, "ticker": obs.market_ticker,
            "strategy_id": spec.strategy_id, "side": side, "price_usd": price,
            "model_prob": probability, "blend_home_prob": blend, "final_home_prob": final_home,
            "market_home_prob": home_price, "estimator_a_home_win": p_a,
            "estimator_b_home_win": p_b, "disagreement": disagreement,
            "ev_per_contract": ev, "units": units if decision == "BET" else 0.0,
            "planned_units": units, "contracts": contracts if decision == "BET" else 0,
            "planned_contracts": contracts,
            "planned_stake_usd": contracts * (price + fee_rate * price * (1 - price)),
            "stake_usd": contracts * (price + fee_rate * price * (1 - price)) if decision == "BET" else 0.0,
            "decision": decision, "execution_class": execution_class,
            "paper_record_class": PAPER_RECORD_CLASS if mode == "paper" else "read_only_evaluation",
            "gates": gates, "gates_passed": gate_decision["passed"],
            "gates_total": gate_decision["total"], "gate_pass_fraction": gate_decision["fraction"],
            "hard_gates_passed": gate_decision["hard_ok"], "failed_gates": failed,
            "entry_reason": entry_reason, "exit_reason": exit_reason,
            "market_conditions": {"spread_usd": obs.spread_usd,
                                  "liquidity_metric": obs.metadata.get("liquidity_metric", "open_interest"),
                                  "liquidity_value": obs.metadata.get("liquidity_value", obs.open_interest),
                                  "open_interest": obs.open_interest,
                                  "evidence_class": obs.evidence_class,
                                  "settlement_evidence_class": settlement_class,
                                  "source_url": obs.source_url,
                                  "home_price_usd": home_price, "away_price_usd": away_price,
                                  "selected_price_basis": away_price_basis if side == "no" else "explicit_home_price",
                                  "selected_price_verified": selected_price_verified},
            "concerns": concerns,
            "outcome": outcome, "counterfactual_outcome": counterfactual if decision != "BET" else None,
            "pnl_usd": pnl, "roi_pct": roi * 100 if roi is not None else None,
            "settlement_source": settlement_source, "settled": settled and decision == "BET",
            "pick_sha256": pick_hash, "published_before_tip": published_before_tip,
            "published_at": iso_utc(evaluated_ts), "event_start": iso_utc(tip_ts),
            "final_at": iso_utc(final_ts),
            "final_timestamp_basis": obs.metadata.get("final_timestamp_basis", "final_at"),
            "final_timestamp_verified": bool(obs.metadata.get("final_timestamp_verified", True)),
            "result_available_at": iso_utc(_result_available_ts(obs)),
            "result_availability_basis": obs.metadata.get(
                "result_availability_basis", "legacy_final_at_fallback"),
            "seconds_to_close_at_evaluation": (tip_ts - evaluated_ts
                                                if tip_ts is not None and evaluated_ts is not None else None),
            "calibration": calibration, "home_win_rate_source": hwr_source,
            "verified_demo_trade": False,
        }
        records.append(record)
        if record_callback is not None:
            record_callback(record)
        # The next event may use this row; the current event could not.
        if settled:
            prediction_history.append({
                "game_id": obs.game_id, "p_model": blend, "p_market": home_price,
                "y": int(bool(home_won)), "evidence_class": obs.evidence_class,
                "calibration_class": calibration_class,
                "p_estimator_a": p_a, "p_estimator_b": p_b,
                "p_final": final_home, "decision": decision,
                "paper_record_class": PAPER_RECORD_CLASS if mode == "paper" else "read_only_evaluation",
                "evaluated_at": iso_utc(evaluated_ts), "tip_time": iso_utc(tip_ts),
                "final_at": iso_utc(final_ts),
                "result_available_at": (iso_utc(_result_available_ts(obs))
                                         if _result_available_ts(obs) is not None else None),
            })
        prior_observations.append(obs)
        if decision != "BET":
            ledger.append("evaluation", {
                "game_id": obs.game_id, "decision": decision, "failed_gates": failed,
                "pick_sha256": pick_hash,
            }, ts=ledger_ts)
        elif decision == "BET" and not settled:
            ledger.append("trade_open", {"game_id": obs.game_id, "pick_sha256": pick_hash}, ts=ledger_ts)
        if state_callback is not None:
            state_callback({
                "next_index": offset + 1,
                "records": records,
                "prior_observations": [row.to_dict() for row in prior_observations],
                "prediction_history": prediction_history,
                "seen_keys": sorted(seen_keys),
                "seen_games": sorted(seen_games),
                "daily_units": dict(daily_units),
                "ledger_entries": ledger.entries,
                "strategy_id": spec.strategy_id,
                "strategy_payload_sha256": preregistration["payload_sha256"],
                "seed": seed,
                "n_sims": n_sims,
            })

    performance = _performance(records, bankroll_usd=bankroll_usd)
    official_history = [row for row in prediction_history
                        if row.get("calibration_class", row.get("evidence_class")) == OFFICIAL_EVIDENCE]
    demo_archive_history = [row for row in prediction_history
                            if row.get("calibration_class", row.get("evidence_class")) == DEMO_ARCHIVE_EVIDENCE]
    synthetic_history = [row for row in prediction_history
                         if row.get("evidence_class") == PAPER_EVIDENCE]
    final_calibration = calibration_summary(
        official_history, int(spec.thresholds["min_calibration_events"]))
    synthetic_diagnostic = calibration_summary(
        synthetic_history, int(spec.thresholds["min_calibration_events"]))
    evaluation_times = [parse_ts(o.evaluated_at) for o in ordered]
    evaluation_times = [value for value in evaluation_times if value is not None]
    data_through = max(evaluation_times) if evaluation_times else None
    result = {
        "mode": mode, "strategy": preregistration, "records": records,
        "ledger": ledger, "ledger_verify": ledger.verify(),
        "performance": performance, "calibration": final_calibration,
        "synthetic_calibration_diagnostic": synthetic_diagnostic,
        "demo_archive_calibration_diagnostic": calibration_summary(
            demo_archive_history, int(spec.thresholds["min_calibration_events"])),
        "prediction_history": prediction_history,
        "prediction_diagnostics": prediction_summary(prediction_history),
        "trade_metrics": trade_summary(records, bankroll_usd=bankroll_usd),
        "league_trade_metrics": grouped_trade_summary(records, "league", bankroll_usd=bankroll_usd),
        "event_type_trade_metrics": grouped_trade_summary(records, "event_type", bankroll_usd=bankroll_usd),
        "execution_trade_metrics": grouped_trade_summary(records, "execution_class", bankroll_usd=bankroll_usd),
        "evidence_trade_metrics": grouped_trade_summary(
            records, "market_conditions.evidence_class", bankroll_usd=bankroll_usd),
        "timing_metrics": timing_summary(records),
        "gate_metrics": gate_summary(records),
        "suggestions": _suggestions(records, performance),
        "execution_policy": "PAPER_ONLY_NO_ORDERS" if mode == "paper" else "READ_ONLY_EVALUATION_NO_ORDERS",
        "generated_at": data_through if data_through is not None else 0.0,
        "generated_at_basis": "maximum valid input evaluated_at; deterministic, not wall-clock time",
        "data_through": iso_utc(data_through),
        "calibration_basis": "post-run diagnostic; each record uses only outcomes available at its own evaluation",
    }
    return result


def rank_trades(records: list[dict[str, Any]], limit: int = 10) -> list[dict[str, Any]]:
    settled = [r for r in records if _valid_settled_numeric(r)]
    return sorted(settled, key=lambda r: float(r["pnl_usd"]), reverse=True)[:limit]


def rank_event_types(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(_performance(records)["by_event_type"].items(),
                  key=lambda item: (item[1]["roi_pct"] is not None, item[1]["roi_pct"] or 0),
                  reverse=True)
