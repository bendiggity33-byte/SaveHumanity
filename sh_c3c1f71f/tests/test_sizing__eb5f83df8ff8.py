from sh_c3c1f71f import sizing


def test_one_unit_baseline():
    """confidence 0.60, edge 5c (price 55), slope 1 -> exactly 1.0 units —
    the standardized 1-unit value bet definition."""
    sizing.set_calibration_slopes({})  # isolate from E2E-cycle overrides
    out = sizing.size_position(0.60, 55, "NBA")
    assert abs(out["units"] - 1.0) < 1e-9
    assert out["contracts"] == 45  # $25 / $0.55


def test_no_edge_no_bet():
    out = sizing.size_position(0.51, 50, "NBA")
    assert out["units"] == 0 and out["contracts"] == 0
    assert "below min" in out["reason"]
    out2 = sizing.size_position(0.95, 50, "NBA")  # huge confidence, no price edge? edge=45c
    assert out2["units"] > 0


def test_caps_enforced():
    out = sizing.size_position(0.95, 20, "NBA")  # would be huge
    assert out["units"] <= sizing.DEFAULT_LIMITS["max_units"]
    assert out["contracts"] <= sizing.DEFAULT_LIMITS["max_contracts_per_trade"]


def test_price_band_guard():
    assert sizing.size_position(0.99, 2, "NBA")["contracts"] == 0
    assert sizing.size_position(0.99, 98, "NBA")["contracts"] == 0


def test_calibration_slope_scales_units():
    sizing.set_calibration_slopes({"NBA": 1.4})
    up = sizing.size_position(0.60, 55, "NBA")["units"]     # slope 1.4
    out = sizing.size_position(0.60, 55, "NCAAM")            # default slope 1.0
    assert abs(out["units"] - 1.0) < 1e-9
    assert abs(up - 1.4) < 1e-9
    sizing.set_calibration_slopes({})


def test_risk_check_duplicate_and_loss_limits():
    st = {"open_positions": {"KXTEST": {}}, "daily_pnl_dollars": 0,
          "open_exposure_dollars": 0, "balance_dollars": 1000}
    r = sizing.risk_check(st, "KXTEST", 10, 10.0)
    assert not r["within_limits"] and any("duplicate" in v for v in r["violations"])
    st2 = {"open_positions": {}, "daily_pnl_dollars": -200, "open_exposure_dollars": 0,
           "balance_dollars": 1000}
    r2 = sizing.risk_check(st2, "KXOTHER", 10, 10.0)
    assert not r2["within_limits"] and any("daily loss" in v for v in r2["violations"])
    st3 = {"open_positions": {}, "daily_pnl_dollars": 0, "open_exposure_dollars": 0,
           "balance_dollars": 1000}
    assert sizing.risk_check(st3, "KXNEW", 10, 10.0)["within_limits"]
