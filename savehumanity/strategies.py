# file-uid: a21abfb13115c8ca (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Strategy registry. Each strategy is frozen via preregistration.freeze()
BEFORE its first bet; thresholds live only here + in the frozen files."""
from __future__ import annotations

from . import preregistration

GATE_NAMES = ["G01_EDGE", "G02_AGREEMENT", "G03_SAMPLE", "G04_FRESHNESS", "G05_LIQUIDITY",
              "G06_INJURY", "G07_OOS_SKILL", "G08_LUCK_BAND", "G09_REST_TRAVEL", "G10_RISK_STALE"]

STRATEGIES = [
    {
        "strategy_id": "STRAT-FULLGAME-SIM", "version": 1,
        "hypothesis": "Full-game Monte Carlo simulation (two independent estimators) identifies mispriced Kalshi moneylines/spreads: when model WP - market price >= edge floor and estimators agree, the position has positive EV out-of-sample.",
        "signal": "simulate_game + estimators.compare; edge = blended model WP (market-anchored) - Kalshi YES price",
        "thresholds": {"min_edge_usd_prob": 0.04, "max_disagreement": 0.12, "min_sample_games": 15,
                       "max_spread_usd": 0.06, "min_volume": 50, "max_injury_uncertainty": 0.35,
                       "luck_z_max": 2.0, "max_rest_disadvantage_pts": 2.5, "max_exposure_fraction": 0.04},
        "universe": ["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW full-game markets on Kalshi demo"],
        "settlement_rule": "Settle from OFFICIAL final results only (validate_official_final). WIN if selected side wins the game outright; the sealed ledger pick_hash must match the pre-tip published hash.",
        "validation_gates": GATE_NAMES,
        "sizing_rule": "1-unit confidence system (sizing.py): 1 unit = 1% demo bankroll, half-Kelly x confidence multiplier, capped 3 units, 0.25-unit steps.",
        "required_gate_fraction": 0.75,
    },
    {
        "strategy_id": "STRAT-PROP-9OF10", "version": 2,
        "hypothesis": "Players who cleared a prop line in >=9 of their last 10 games have a persistent edge vs the market line when the model (minutes/pace-adjusted) agrees; daily parlays across independent legs price correctly with measured rho, not the naive product.",
        "signal": "simulate_player_prop cleared_9_of_10 flag + prob_over. v2 inputs (2026-12-26): per-player ESPN gamelogs (flagged grade) — season average shrunk 70/30 toward prior-season average, last-10 values from current season, minutes profile = last-5 vs season, usage bump for healthy teammates of Out players (0.5x Out minutes share, cap 0.4). Kalshi ladder tickers parsed to floor lines; only listings with tradeable YES prices are modeled.",
        "thresholds": {"min_edge_usd_prob": 0.05, "max_disagreement": 0.15, "min_sample_games": 10,
                       "max_spread_usd": 0.08, "min_volume": 20, "max_injury_uncertainty": 0.25,
                       "luck_z_max": 2.0, "max_rest_disadvantage_pts": 2.5, "max_exposure_fraction": 0.02},
        "universe": ["NBA/NFL/NCAAF/NCAAM/NCAAW player props on Kalshi demo (points/rebounds/assists/pass/rush where listed)"],
        "settlement_rule": "Settle from OFFICIAL box scores: leg wins iff player stat > line (strictly; Kalshi ladder 'X+' YES = stat >= X = stat > floor X-0.5, matching the modeled line). DNP/no-stat = void (Kalshi settles at pre-game fair price), never a loss. Parlay settles WIN only if all legs WIN. v2 evidence path: flagged-ESPN summary box scores settle paper-shadow props only; demo execution still requires OFFICIAL provenance (G04) and official box scores.",
        "validation_gates": GATE_NAMES,
        "sizing_rule": "1-unit confidence system, parlay exposure cap 2% bankroll total; never size a parlay off the naive product.",
        "required_gate_fraction": 0.75,
    },
    {
        "strategy_id": "STRAT-WEATHER-REV", "version": 1,
        "hypothesis": "Kalshi temperature markets (KXHIGH*/KXLOW*) underprice forecast revisions: after a >=2F same-day revision in the settlement station forecast, contract prices lag the implied probability shift by a measurable window.",
        "signal": "weather.revision_price_analysis slope/correlation + normal model of daily high vs strike; freshness gate requires forecast revision timestamp",
        "thresholds": {"min_edge_usd_prob": 0.06, "max_disagreement": 0.15, "min_sample_games": 8,
                       "max_spread_usd": 0.06, "min_volume": 50, "max_injury_uncertainty": 0.0,
                       "luck_z_max": 99.0, "max_rest_disadvantage_pts": 99.0, "max_exposure_fraction": 0.03},
        "universe": ["Kalshi weather: KXHIGH*/KXLOW* daily temperature series (confirm station in live market rules)"],
        "settlement_rule": "Settle ONLY from the source named in the live market rules (currently The Weather Company per Kalshi rules text); NWS CLI station is a cross-check, not settlement truth.",
        "validation_gates": GATE_NAMES,
        "sizing_rule": "1-unit confidence system; disagreement here = forecast-model vs market-implied probability gap stability.",
        "required_gate_fraction": 0.75,
    },
    {
        "strategy_id": "STRAT-PRICEJUMP-NEWS", "version": 1,
        "hypothesis": "Contract jumps >= $0.10 in either direction that are NOT explained by fundamental news (checked via attached news links) revert: unexplained jumps are overreactions.",
        "signal": "tracker.detect_jumps + news_links review flag; enter only the side opposite the unexplained jump",
        "thresholds": {"min_edge_usd_prob": 0.05, "max_disagreement": 0.18, "min_sample_games": 0,
                       "max_spread_usd": 0.06, "min_volume": 100, "max_injury_uncertainty": 1.0,
                       "luck_z_max": 99.0, "max_rest_disadvantage_pts": 99.0, "max_exposure_fraction": 0.02},
        "universe": ["All tracked Kalshi demo series: sports, weather, culture, crypto, elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, invest"],
        "settlement_rule": "Settle from Kalshi market finalization (result yes/no) cross-checked against the named settlement source in market rules.",
        "validation_gates": GATE_NAMES,
        "sizing_rule": "1-unit confidence system, minimum confidence tier required (contested = no trade).",
        "required_gate_fraction": 0.75,
    },
]


def freeze_all(directory) -> list[dict]:
    out = []
    for s in STRATEGIES:
        p = preregistration.freeze(s, directory)
        out.append({"strategy_id": s["strategy_id"], "version": s["version"], "file": str(p)})
    return out


def thresholds_for(strategy_id: str) -> dict:
    for s in STRATEGIES:
        if s["strategy_id"] == strategy_id:
            return dict(s["thresholds"])
    return dict(STRATEGIES[0]["thresholds"])
