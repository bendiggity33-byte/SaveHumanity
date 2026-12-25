"""Gate behaviour: ten gates, 75 % rule, side pricing, reasons recorded."""
from sh_arena8804f45e.config import Settings
from sh_arena8804f45e.validation_gates import (sports_event_gates, weather_event_gates,
                                          evaluate, historical_event_gates,
                                          THRESHOLDS)
from sh_arena8804f45e.data_sources import Provenance


class Sim:
    """Minimal stand-in with the fields the gates read."""
    def __init__(self, **kw):
        self.est_a_margin = kw.get("est_a_margin", 3.0)
        self.est_b_margin = kw.get("est_b_margin", 3.5)
        self.home_win_prob = kw.get("home_win_prob", 0.60)
        self.disagreement = abs(self.est_a_margin - self.est_b_margin)
        self.est_b_sd = 12.5
        self.proposed_units = kw.get("units", 1.0)
        self.n_home_games = kw.get("n_home_games", 12)
        self.n_away_games = kw.get("n_away_games", 12)
        self.injuries = kw.get("injuries", {"modelled": True, "unresolved_questionable": []})
        self.luck = kw.get("luck", {"home": {"z": 0.4}, "away": {"z": -0.2}})
        self.rest = kw.get("rest", {"home": {"b2b": False}, "away": {"b2b": False}})


def fresh_prov():
    from datetime import datetime, timezone
    return [Provenance(k, "https://example.official/x", datetime.now(timezone.utc).isoformat())
            for k in ("schedule", "team_stats", "standings", "injuries", "markets")]


def mkt(**kw):
    base = dict(ticker="T", event_id="A@B", home_price=0.55, spread_cents=3,
                volume=500, pick_key="T|yes|55", side="yes", home="B", away="A",
                source_url="https://kalshi.demo/x", settlement_source="rules")
    base.update(kw)
    return base


def test_ten_real_gates_plus_advisory():
    g = sports_event_gates(Sim(), mkt(), fresh_prov(), 0.0, set(), Settings())
    real = [x for x in g if x.weight > 0]
    assert len(real) == 10
    assert any(x.weight == 0 for x in g)          # luck advisory


def test_all_good_inputs_trade(monkeypatch):
    s = Settings()
    g = sports_event_gates(Sim(), mkt(), fresh_prov(), 0.0, set(), s, prereg_ok=True)
    ev = evaluate(g, 0.75)
    assert ev["decision"] == "TRADE", ev["failed"]
    assert ev["passed"] == 10


def test_seventy_five_percent_threshold_is_the_boundary():
    # 7/10 = 70% -> NO_TRADE ; 8/10 = 80% -> TRADE
    from sh_arena8804f45e.validation_gates import _g
    gates = [_g(f"G{i}", "x", i < 7, "r") for i in range(10)]
    assert evaluate(gates, 0.75)["decision"] == "NO_TRADE"
    gates = [_g(f"G{i}", "x", i < 8, "r") for i in range(10)]
    assert evaluate(gates, 0.75)["decision"] == "TRADE"


def test_side_pricing_no_side_uses_complement():
    # model 0.40 vs yes-price 0.60 -> NO is the value side at 0.40
    ev = evaluate(sports_event_gates(Sim(home_win_prob=0.40), mkt(home_price=0.60),
                                     fresh_prov(), 0.0, set(), Settings()), 0.75)
    g05 = next(g for g in ev["gates"] if g["id"] == "G05")
    assert g05["evidence"]["side"] == "no" or g05["passed"] is False
    # explicit NO side must price the complement (0.40), not 0.60
    ev2 = evaluate(sports_event_gates(Sim(home_win_prob=0.40),
                                      mkt(home_price=0.60, side="no"),
                                      fresh_prov(), 0.0, set(), Settings()), 0.75)
    g05b = next(g for g in ev2["gates"] if g["id"] == "G05")
    assert abs(g05b["evidence"]["market"] - 0.40) < 1e-9


def test_disagreement_gate_fails_on_wide_spread():
    g = sports_event_gates(Sim(est_a_margin=10, est_b_margin=1), mkt(), fresh_prov(),
                           0.0, set(), Settings())
    ev = evaluate(g, 0.75)
    assert "G04" in ev["failed"]


def test_stale_provenance_fails_freshness_and_provenance():
    from datetime import datetime, timezone, timedelta
    old = (datetime.now(timezone.utc) - timedelta(days=9)).isoformat()
    prov = [Provenance("team_stats", "https://x", old, stale=True)]
    ev = evaluate(sports_event_gates(Sim(), mkt(), prov, 0.0, set(), Settings()), 0.75)
    assert "G01" not in ev["failed"]      # URL present
    assert "G02" in ev["failed"]          # stale


def test_missing_url_fails_provenance():
    prov = [Provenance("team_stats", "", "2026-12-25T00:00:00+00:00")]
    ev = evaluate(sports_event_gates(Sim(), mkt(), prov, 0.0, set(), Settings()), 0.75)
    assert "G01" in ev["failed"]


def test_risk_limit_gate_blocks_oversized_book():
    ev = evaluate(sports_event_gates(Sim(units=3.0), mkt(), fresh_prov(), 8.5, set(),
                                     Settings()), 0.75)
    assert "G09" in ev["failed"]


def test_duplicate_pick_fails_novelty():
    ev = evaluate(sports_event_gates(Sim(), mkt(), fresh_prov(), 0.0,
                                     {"T|yes|55"}, Settings()), 0.75)
    assert "G10" in ev["failed"]


def test_weather_has_ten_gates():
    f = {"prob": 0.65, "revision_delta": 2.5, "ensemble_spread": 2.0,
         "unexpected_events_modelled": True, "unexpected_events": "wind"}
    m = {"price": 0.55, "volume": 400, "pick_key": "W|1",
         "settlement_source": "https://www.weather.gov/okx/"}
    g = weather_event_gates(f, m, fresh_prov(), set())
    assert len(g) == 10
    assert evaluate(g, 0.75)["decision"] == "TRADE"


def test_historical_gates_are_ten_and_evaluable():
    g = historical_event_gates(Sim(), {"home_price": 0.5, "side": "yes",
                                       "settlement_rule": "official final"},
                               "2026-12-20", set(), {})
    assert len(g) == 10
    ev = evaluate(g, 0.75)
    assert ev["decision"] == "TRADE"
    assert all(x["reason"] for x in ev["gates"])
