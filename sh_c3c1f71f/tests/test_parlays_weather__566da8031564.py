from sh_c3c1f71f import parlays, sportsdata, weather


def _props():
    return sportsdata.load_fixture("props-history")["games"]


def test_clearance_counts():
    c = parlays.clearance_counts(_props(), 25.5, "points", "A. SGA")
    assert c["n_games"] == 10
    assert c["cleared"] >= 9  # fixture design guarantees the clearer
    assert 0 <= c["rate"] <= 1


def test_qualifying_legs_rule_9_of_10():
    lines = [{"player": p["player"], "team": p["team"], "league": p["league"],
              "stat": p["stat"], "line": p["line"]} for p in sportsdata.PROP_PLAYERS]
    legs = parlays.qualifying_legs(_props(), lines)
    players = {l["player"] for l in legs}
    assert "A. SGA" in players and "J. Tatum" in players
    for l in legs:
        assert l["cleared"] >= 9 and l["n_games"] == 10


def test_measured_rho_bounds():
    lines = {p["player"]: p for p in sportsdata.PROP_PLAYERS}
    a = {"player": "A. SGA", "stat": "points", "line": lines["A. SGA"]["line"]}
    b = {"player": "J. Tatum", "stat": "points", "line": lines["J. Tatum"]["line"]}
    rho = parlays.measured_rho(_props(), a, b)
    assert rho is not None and -1 <= rho <= 1


def test_parlay_prob_prints_naive_next_to_rho():
    legs = [{"player": "A"}, {"player": "B"}]
    rhos = {("A", "B"): 0.35}
    out = parlays.parlay_prob(legs, rhos, [0.8, 0.7])
    assert out["naive_product"] == round(0.8 * 0.7, 4)
    assert out["rho_adjusted"] > out["naive_product"]  # positive rho raises joint
    assert out["pairwise_rhos"]["A|B"] == 0.35
    neg = parlays.parlay_prob(legs, {("A", "B"): -0.5}, [0.8, 0.7])
    assert neg["rho_adjusted"] < neg["naive_product"]


def test_build_daily_parlays_end_to_end():
    lines = [{"player": p["player"], "team": p["team"], "league": p["league"],
              "stat": p["stat"], "line": p["line"], "market_price_c": 80}
             for p in sportsdata.PROP_PLAYERS]
    out = parlays.build_daily_parlays(_props(), lines,
                                      {"A. SGA": 0.85, "J. Tatum": 0.73},
                                      {"A. SGA": 85, "J. Tatum": 78})
    assert out["n_qualifying"] >= 2
    assert out["parlays"]
    top = out["parlays"][0]
    assert "naive_product" in top and "rho_adjusted" in top
    assert "market_naive_product" in top and "ev_vs_market" in top
    assert len(top["legs"]) == 2


def _cities():
    return sportsdata.load_fixture("weather-forecasts")["cities"]


def test_forecast_bias_measured():
    c = _cities()[0]
    b = weather.forecast_bias(c["revisions"], c["observed_high_f"])
    # fixtures carry a stale-forecast bias (revisions below observed)
    assert b["n"] == 3 and b["mae_f"] > 0


def test_revision_series_analysis():
    c = _cities()[0]
    steps = weather.revision_series_analysis(c["revisions"])
    assert len(steps) == 2  # 3 revisions -> 2 steps
    assert all("delta_f" in s and "from_lag_h" in s for s in steps)


def test_weather_opportunity_fair_value_vs_market():
    c = _cities()[0]
    opp = weather.weather_opportunity(c, 30)  # market 30c
    p = opp["p_over"]
    assert 0 < p < 1
    # a low market price against a real chance of exceeding threshold gives edge
    assert opp["edge_c"] == round((p - 0.30) * 100, 1)
    assert "ev" in opp and "bias_f" in opp


def test_underreaction_needs_overlap():
    ur = weather.market_underreaction(_cities()[0]["revisions"], [], 44.0, 45.0)
    assert ur == {"n_events": 0, "note": "insufficient overlap of revisions and prices"}
