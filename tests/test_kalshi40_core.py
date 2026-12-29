"""Kalshi 4.0 package tests — execution, gates, events, backtest, accounting.

Every assertion here is either a hand-computed number or an invariant that the
research depends on.  If these pass, the report's arithmetic is trustworthy;
if any fails, no ROI in the repository can be believed.
"""
from __future__ import annotations

import math

import pytest

from kalshi40 import calibration as CAL
from kalshi40 import metrics as M
from kalshi40 import prereg as PR
from kalshi40 import sweeps as SW
from kalshi40.archive import iso_to_epoch, series_prefix
from kalshi40.backtest import (
    MAKER_STRESS_SCENARIOS,
    Trial,
    maker_stress,
    apply_ladder,
    evaluate_strategy,
    gate_ladder_ablation,
    leave_one_out,
    null_controls,
    walk_forward,
)
from kalshi40.events import HORIZON_MAX_HOLD_S, build_events, build_settlement_events
from kalshi40.execution import (
    DEFAULT_FEE_RATE,
    maker_exit_fill,
    maker_exit_price,
    REFERENCE_CONTRACTS,
    Quote,
    effective_fee_per_contract,
    entry_price,
    exit_price,
    fee_per_contract,
    maker_entry_price,
    maker_fill,
    order_fee,
    round_trip_pnl,
    settlement_pnl,
)
from kalshi40.gates import (
    GATE_ORDER,
    LADDER_FLOW,
    LADDER_SETTLE,
    GateConfig,
    evaluate_gate_mask,
    evaluate_gates,
    ladder_passes,
    prefix_mask,
)
from kalshi40.strategies import ROSTER_BY_SID, Strategy, build_roster, signal_side

from kalshi40.testfixtures import (
    build_flat_market,
    build_jump_market,
    build_settlement_market,
    make_archive,
    make_event,
    make_series,
)

# ---------------------------------------------------------------------------
# execution model
# ---------------------------------------------------------------------------
def test_fee_matches_published_formula():
    """0.07 * p * (1-p) per contract, before rounding."""
    assert fee_per_contract(0.50) == pytest.approx(0.07 * 0.5 * 0.5)
    assert fee_per_contract(0.02) == pytest.approx(0.07 * 0.02 * 0.98)


def test_order_fee_rounds_up_to_a_cent():
    assert order_fee(0.50, 1) == pytest.approx(0.02)   # 0.0175 -> 0.02
    assert order_fee(0.50, 100) == pytest.approx(1.75)


def test_effective_fee_amortises_the_cent_rounding():
    """The defect that made the first dry run report a 20x fee.

    A single 2c contract is charged a full cent (0.0014 exact); amortised over
    the reference order size the per-contract fee is the true value.
    """
    assert order_fee(0.02, 1) == pytest.approx(0.01)
    assert effective_fee_per_contract(0.02) == pytest.approx(0.0014, abs=1e-4)
    assert effective_fee_per_contract(0.02) < order_fee(0.02, 1) / 2
    assert REFERENCE_CONTRACTS == 100.0


def test_entry_and_exit_cross_the_spread():
    q = Quote(ts=0, yes_bid=0.40, yes_ask=0.44)
    assert entry_price("yes", q) == 0.44
    assert entry_price("no", q) == pytest.approx(0.60)
    assert exit_price("yes", q) == 0.40
    assert exit_price("no", q) == pytest.approx(0.56)


def test_crossed_or_dead_books_are_refused():
    assert not Quote(ts=0, yes_bid=0.60, yes_ask=0.50).is_sane()
    assert not Quote(ts=0, yes_bid=1.20, yes_ask=1.30).is_sane()
    # the placeholder Kalshi writes when a market stops trading
    assert not Quote(ts=0, yes_bid=0.0, yes_ask=1.0).is_sane()
    assert entry_price("yes", Quote(ts=0, yes_bid=0.0, yes_ask=1.0)) is None


def test_round_trip_pnl_is_two_fees_and_the_spread():
    row = round_trip_pnl(side="yes", entry=0.50, exit_=0.50)
    assert row["gross_usd"] == 0.0
    assert row["fees_usd"] == pytest.approx(2 * effective_fee_per_contract(0.50))
    assert row["net_usd"] == pytest.approx(-row["fees_usd"])


def test_settlement_pnl_pays_one_dollar_and_one_fee():
    win = settlement_pnl(side="yes", entry=0.60, outcome="yes")
    loss = settlement_pnl(side="yes", entry=0.60, outcome="no")
    fee = effective_fee_per_contract(0.60)
    assert win["net_per_contract"] == pytest.approx(1 - 0.60 - fee)
    assert loss["net_per_contract"] == pytest.approx(-0.60 - fee)
    assert win["won"] is True and loss["won"] is False


def test_maker_requires_a_print_through_the_posted_price():
    q = Quote(ts=0, yes_bid=0.40, yes_ask=0.44)
    posted = maker_entry_price("yes", q)
    assert posted == 0.40
    # no prints -> no fill
    assert maker_fill("yes", posted, q, ()) == (False, None)
    # a print above our bid does not fill us
    assert maker_fill("yes", posted, q, ((1, 0.42, 5.0),))[0] is False
    # a print at our bid fills us, at our price (no improvement assumed)
    filled, price = maker_fill("yes", posted, q, ((1, 0.40, 5.0),))
    assert filled is True and price == 0.40


def test_maker_exit_rests_at_the_far_side_and_needs_a_buyer():
    q = Quote(ts=0, yes_bid=0.40, yes_ask=0.44)
    assert maker_exit_price("yes", q) == 0.44
    assert maker_exit_price("no", q) == pytest.approx(0.60)
    # nothing on the tape -> no fill
    assert maker_exit_fill("yes", 0.44, q, ()) == (False, None)
    # a buyer crossing into our ask fills us at our posted price
    filled, px = maker_exit_fill("yes", 0.44, q, ((1, 0.45, 3.0),))
    assert filled is True and px == 0.44
    # a print below our ask does not fill us
    assert maker_exit_fill("yes", 0.44, q, ((1, 0.41, 3.0),))[0] is False


def test_adverse_selection_makes_passive_fills_worth_less(jump_market):
    events = build_events(jump_market, {})
    if not events:
        pytest.skip("fixture produced no events")
    strategy = _strategy("K40-MAKER-FLOW-H5", params=(0.0,))
    best = evaluate_strategy(strategy, events, maker_adverse_selection_usd=0.0)
    worse = evaluate_strategy(strategy, events, maker_adverse_selection_usd=0.02)
    if not best or not worse:
        pytest.skip("fixture produced no passive fills")
    assert sum(t.pnl for t in worse) <= sum(t.pnl for t in best) + 1e-9


def test_queue_gate_requires_volume_through_the_posted_price():
    q = Quote(ts=0, yes_bid=0.40, yes_ask=0.44)
    prints = ((1, 0.40, 30.0), (2, 0.50, 999.0), (3, 0.39, 40.0), (4, 0.40, 50.0))
    # default (any-print) rule fills on the first qualifying print
    assert maker_fill("yes", 0.40, q, prints)[0] is True
    # 25-contract queue: first print (30) already clears it
    assert maker_fill("yes", 0.40, q, prints, min_volume_through=25.0)[0] is True
    # 100-contract queue: 30 + 40 (through-bid print) = 70 < 100; +50 = 120 fills.
    # The 999-lot at 0.50 is NOT through our bid and must not count.
    assert maker_fill("yes", 0.40, q, prints, min_volume_through=100.0)[0] is True
    assert maker_fill("yes", 0.40, q, prints, min_volume_through=121.0)[0] is False
    # exit side mirrors: volume must arrive at/above our posted ask
    xprints = ((1, 0.44, 10.0), (2, 0.43, 500.0), (3, 0.45, 20.0))
    assert maker_exit_fill("yes", 0.44, q, xprints, min_volume_through=25.0)[0] is True
    assert maker_exit_fill("yes", 0.44, q, xprints, min_volume_through=31.0)[0] is False


def test_queue_gate_only_removes_passive_fills(jump_market):
    events = build_events(jump_market, {})
    if not events:
        pytest.skip("fixture produced no events")
    strategy = _strategy("K40-MAKER2-FLOW-H5")
    base = evaluate_strategy(strategy, events)
    deep = evaluate_strategy(strategy, events, maker_min_volume_through=400.0)
    if not base:
        pytest.skip("fixture produced no passive fills")
    assert len(deep) <= len(base)
    # every surviving deep-queue trial also exists in the base set
    base_ids = {(t.event_id, t.side) for t in base}
    assert all((t.event_id, t.side) in base_ids for t in deep)


def test_maker_stress_covers_every_scenario(jump_market):
    events = build_events(jump_market, {})
    if not events:
        pytest.skip("fixture produced no events")
    rows = maker_stress(ROSTER_BY_SID["K40-MAKER2-REV-H5"], events, n_boot=40)
    assert [r["scenario"] for r in rows] == [n for n, _ in MAKER_STRESS_SCENARIOS]
    base = rows[0]
    for row in rows[1:]:
        if row["scenario"].startswith("queue"):
            # Queue gating (S-40-04) changes WHICH trades fill by
            # construction: it can only remove fills, so the trade count
            # cannot exceed base -- but ROI on the surviving subset is
            # unrestricted and must not be asserted <= base.
            assert row["n_trades"] <= base["n_trades"]
        else:
            # Fee/adverse scenarios re-price the identical trade set, so
            # they can only make the same trades worse (D-40-14).
            assert row["roi"] <= base["roi"] + 1e-9


# ---------------------------------------------------------------------------
# gates
# ---------------------------------------------------------------------------
def test_gate_mask_matches_evidence_path():
    event = make_event()
    cfg = GateConfig()
    results = evaluate_gates(event, side="yes", held_entry_price=0.50, horizon=5, cfg=cfg)
    mask = evaluate_gate_mask(event, side="yes", held_entry_price=0.50, horizon=5, cfg=cfg)
    assert [r.gate for r in results] == list(GATE_ORDER)
    expected = 0
    for i, r in enumerate(results):
        if r.passed:
            expected |= 1 << i
    assert mask == expected


def test_price_band_uses_the_held_side_price():
    cfg = GateConfig(min_price=0.10, max_price=0.90)
    event = make_event(yes_bid=0.02, yes_ask=0.04)
    # buying YES at 0.04 is inside the band's rejection zone
    assert not evaluate_gate_mask(event, side="yes", held_entry_price=0.04,
                                  horizon=5, cfg=cfg) & 1 << 1
    # buying NO at 0.98 is equally out of band (held price, not YES price)
    assert not evaluate_gate_mask(event, side="no", held_entry_price=0.98,
                                  horizon=5, cfg=cfg) & 1 << 1


def test_time_to_close_unknown_is_configurable():
    event = make_event(time_to_close_s=None)
    bit = 1 << GATE_ORDER.index("TIME_TO_CLOSE")
    assert evaluate_gate_mask(event, side="yes", held_entry_price=0.5, horizon=5,
                              cfg=GateConfig(ttc_unknown_passes=True)) & bit
    assert not evaluate_gate_mask(event, side="yes", held_entry_price=0.5, horizon=5,
                                  cfg=GateConfig(ttc_unknown_passes=False)) & bit


def test_ladder_prefix_and_passes():
    assert prefix_mask(LADDER_FLOW, 0) == 0
    assert ladder_passes(0xFFFFFFFF, LADDER_FLOW, 3) is True
    assert ladder_passes(0, LADDER_FLOW, 1) is False
    # a gate outside the ladder must not affect the verdict
    only_unrelated = ~(1 << GATE_ORDER.index("JUMP_SIZE"))
    assert ladder_passes(only_unrelated, LADDER_FLOW, len(LADDER_FLOW)) is True


def test_settlement_ladder_has_no_jump_gates():
    assert "JUMP_SIZE" not in LADDER_SETTLE and "JUMP_Z" not in LADDER_SETTLE


# ---------------------------------------------------------------------------
# events
# ---------------------------------------------------------------------------
def test_event_universe_is_deterministic(flat_market):
    a = build_events(flat_market, {})
    b = build_events(flat_market, {})
    assert [e.event_id for e in a] == [e.event_id for e in b]
    assert a and all(e.exits for e in a)


def test_horizon_caps_bound_the_holding_period():
    """A '5 quote' horizon must not silently mean hours (defect D-40-02)."""
    quotes = [(1000 + 4000 * i, 0.49, 0.51) for i in range(20)]  # 67 minutes apart
    archive = make_archive({"KSLOW-1": make_series("KSLOW-1", quotes)})
    events = build_events(archive, {})
    for event in events:
        for horizon, (exit_ts, *_rest) in event.exits.items():
            assert exit_ts - event.ts <= HORIZON_MAX_HOLD_S[horizon]
    # with this spacing the 5-quote horizon must be empty everywhere
    assert all(5 not in e.exits for e in events)


def test_dead_books_never_become_events():
    quotes = [(1000 + 60 * i, 0.0, 1.0) for i in range(12)]
    archive = make_archive({"KDEAD-1": make_series("KDEAD-1", quotes)})
    assert build_events(archive, {}) == []


def test_settlement_events_respect_lead_grid(settlement_market):
    archive, labels = settlement_market
    events = build_settlement_events(archive, labels)
    assert events
    # no decision may be taken at or after detection
    for event in events:
        assert event.settle_ts is None or event.ts < event.settle_ts
        assert event.settle_outcome == "yes"


def test_label_after_decision_is_required():
    quotes = [(1000 + 60 * i, 0.6, 0.62) for i in range(6)]
    archive = make_archive({"KLATE-1": make_series("KLATE-1", quotes)})
    from kalshi40.labels import Label
    labels = {"KLATE-1": Label("KLATE-1", "no", 1000.0, "finalized", "", "fixture")}
    # resolution detected before any quote => nothing usable
    assert build_settlement_events(archive, labels) == []


# ---------------------------------------------------------------------------
# backtest mechanics
# ---------------------------------------------------------------------------
def _strategy(sid="K40-MOM-JUMP-H5", **overrides) -> Strategy:
    base = ROSTER_BY_SID[sid]
    return base.with_overrides(**overrides) if overrides else base


def test_mirror_pair_cannot_both_be_profitable(jump_market):
    """The invariant that killed session 3.0's reversion 'edge'."""
    events = build_events(jump_market, {})
    if not events:
        pytest.skip("fixture produced no events")
    mom = evaluate_strategy(_strategy("K40-MOM-JUMP-H5"), events)
    rev = evaluate_strategy(_strategy("K40-REV-JUMP-H5"), events)
    mom_by_id = {t.event_id: t for t in mom}
    rev_by_id = {t.event_id: t for t in rev}
    shared = set(mom_by_id) & set(rev_by_id)
    assert shared, "the two mirrors must trade the same events"
    for eid in shared:
        # the two sides pay opposite spreads, so their gross PnL mirrors
        assert mom_by_id[eid].side != rev_by_id[eid].side
    mom_total = sum(t.pnl for t in mom)
    rev_total = sum(t.pnl for t in rev)
    assert mom_total + rev_total < 0, "costs, never a free lunch, separate the mirrors"


def test_ladder_is_monotone_in_sample_size(flat_market):
    events = build_events(flat_market, {})
    if not events:
        pytest.skip("fixture produced no events")
    trials = evaluate_strategy(_strategy("K40-NULL-ALWAYS-YES-H5"), events)
    counts = [len(apply_ladder(trials, k)) for k in range(0, len(GATE_ORDER) + 1)]
    assert counts == sorted(counts, reverse=True)


def test_gate_ablation_covers_every_k():
    strategy = _strategy("K40-NULL-ALWAYS-YES-H5")
    rows = gate_ladder_ablation([], ladder=strategy.ladder)
    assert [r["gates_required"] for r in rows] == list(range(len(strategy.ladder) + 1))


def test_leave_one_out_reports_every_ladder_gate():
    strategy = _strategy("K40-MOM-JUMP-H5")
    rows = leave_one_out([], ladder=strategy.ladder)
    assert {r["dropped_gate"] for r in rows} == set(strategy.ladder)


def test_walk_forward_never_shuffles():
    trials = [_trial(ts=100 + i, pnl=1.0 if i % 2 else -1.0) for i in range(10)]
    walk = walk_forward(trials, train_frac=0.6, n_boot=50)
    assert walk["in_sample"]["n_trades"] == 6
    assert walk["out_of_sample"]["n_trades"] == 4
    assert walk["cut_ts"] == 106.0


def test_direction_null_prices_the_exact_mirror():
    """The null must be priced from the book, and stay inside [mirror, actual]."""
    trials = [_trial(ts=i, pnl=-0.01) for i in range(40)]
    out = null_controls(trials, [t.as_row() for t in trials], draws=60, seed=7)
    assert out["direction_null"]["actual"] == pytest.approx(-0.01)
    # the mirror of a 0.49/0.51 book loses more than the original, so the
    # randomised portfolio mean must sit between the two exact outcomes
    assert out["direction_null"]["null_mean"] <= out["direction_null"]["actual"] + 1e-9
    assert set(out) == {"direction_null", "selection_null"}


def test_maker_execution_needs_tape_evidence(jump_market):
    events = build_events(jump_market, {})
    if not events:
        pytest.skip("fixture produced no events")
    taker = evaluate_strategy(_strategy("K40-MAKER-MOM-H5",
                                       execution_mode="taker"), events)
    maker = evaluate_strategy(_strategy("K40-MAKER-MOM-H5",
                                        execution_mode="maker"), events)
    assert len(maker) <= len(taker)
    if maker:
        # maker entries are never worse than the taker ask
        assert min(t.entry for t in maker) <= max(t.entry for t in taker)


def _trial(ts: float, pnl: float, side: str = "yes", mask: int = 0) -> Trial:
    return Trial(
        event_id=f"E{ts}", ticker="KTEST", category="NBA", ts=ts, side=side,
        entry=0.5, exit=0.5 + pnl, pnl=pnl, cost=0.5, fee=0.01, mask=mask,
        hold_s=10.0, exit_reason="horizon_h5",
        yes_bid=0.49, yes_ask=0.51, exit_yes_bid=0.49, exit_yes_ask=0.52,
    )


# ---------------------------------------------------------------------------
# metrics
# ---------------------------------------------------------------------------
def test_max_drawdown_is_tracked_on_the_equity_curve():
    dd_usd, dd_pct = M.max_drawdown([(1.0, 1.0), (-3.0, 1.0), (1.0, 1.0)])
    assert dd_usd == pytest.approx(-3.0)
    assert dd_pct < 0


def test_summary_reports_roi_on_deployed_capital():
    rows = [
        {"pnl": 0.20, "cost": 0.50, "ts": 1},
        {"pnl": -0.10, "cost": 0.50, "ts": 2},
    ]
    s = M.summarize(rows, n_boot=100)
    assert s.n_trades == 2
    assert s.total_net_usd == pytest.approx(0.10)
    assert s.roi == pytest.approx(0.10 / 1.00)
    assert s.win_rate == 0.5


def test_summary_of_nothing_is_safe():
    s = M.summarize([])
    assert s.n_trades == 0 and s.roi == 0.0 and s.p_value == 1.0


def test_bonferroni_adjustment_cannot_exceed_one():
    assert M.adjust_p(0.03, 10) == pytest.approx(0.3)
    assert M.adjust_p(0.5, 100) == 1.0


# ---------------------------------------------------------------------------
# calibration
# ---------------------------------------------------------------------------
def test_wilson_interval_brackets_the_proportion():
    lo, hi = CAL.wilson_interval(7, 10)
    assert lo < 0.7 < hi
    assert CAL.wilson_interval(0, 0) == (0.0, 0.0)
    # never escapes [0, 1]
    lo, hi = CAL.wilson_interval(10, 10)
    assert 0.0 <= lo <= hi <= 1.0


def test_clustered_decisions_collapse_to_one_event():
    events = [
        make_event(event_id="A#1", ticker="KEV-1-A", ts=1.0, yes_ask=0.60, settle_outcome="yes"),
        make_event(event_id="A#2", ticker="KEV-1-A", ts=2.0, yes_ask=0.60, settle_outcome="yes"),
        make_event(event_id="B#1", ticker="KEV-1-B", ts=1.0, yes_ask=0.40, settle_outcome="no"),
    ]
    points = CAL.event_level_points(events)
    assert len(points) == 1  # both tickers belong to event KEV-1
    assert points[0].ts == 1.0


def test_verdict_requires_enough_independent_events():
    rows = [{"bucket": "0.00-0.05", "n_events": 2, "mean_yes_ask": 0.02,
             "realised_yes_rate": 0.0}]
    verdict = CAL.bias_summary(rows)["verdict"]
    assert verdict.startswith("insufficient independent events")


# ---------------------------------------------------------------------------
# strategies & sweeps
# ---------------------------------------------------------------------------
def test_roster_contains_mirror_pairs_and_controls():
    roster = build_roster()
    sids = {s.sid for s in roster}
    assert "K40-MOM-JUMP-H5" in sids and "K40-REV-JUMP-H5" in sids
    assert sum(1 for s in roster if s.family == "control") >= 3
    assert all(s.version for s in roster)


def test_signal_is_a_pure_function_of_the_event():
    event = make_event(delta_usd=0.10)
    assert signal_side("jump_continuation", (0.05,), event) == "yes"
    assert signal_side("jump_reversion", (0.05,), event) == "no"
    assert signal_side("jump_continuation", (0.50,), event) is None
    assert signal_side("always_yes", (), event) == "yes"
    # deterministic pseudo-random side
    assert signal_side("random_side", (7,), event) == signal_side("random_side", (7,), event)


def test_flow_fade_is_the_opposite_of_flow_follow():
    event = make_event(flow_imbalance=0.9)
    assert signal_side("flow_follow", (0.3,), event) == "yes"
    assert signal_side("flow_fade", (0.3,), event) == "no"


def test_sweeps_count_only_applicable_configurations():
    flow = ROSTER_BY_SID["K40-FLOW-FOLLOW-H5"]
    jump = ROSTER_BY_SID["K40-MOM-JUMP-H5"]
    assert SW.n_configurations(flow) < SW.n_configurations(jump)


# ---------------------------------------------------------------------------
# pre-registration
# ---------------------------------------------------------------------------
def test_prereg_digest_is_stable_and_sensitive():
    roster = build_roster()
    a = PR.build(roster, "session")
    b = PR.build(roster, "session")
    assert a.digest == b.digest  # timestamp excluded from the hash
    changed = roster[:]
    changed[0] = changed[0].with_overrides(gates_required=changed[0].gates_required + 1)
    assert PR.build(changed, "session").digest != a.digest


def test_prereg_verify_detects_tampering(tmp_path):
    roster = build_roster()
    prereg = PR.build(roster, "session")
    PR.PREREG_DIR = tmp_path  # type: ignore[misc]
    try:
        path = PR.write(prereg)
        assert PR.verify(path)["intact"] is True
        data = path.read_text()
        path.write_text(data.replace('"gates_required": 0', '"gates_required": 9', 1))
        assert PR.verify(path)["intact"] is False
    finally:
        import importlib
        importlib.reload(PR)


# ---------------------------------------------------------------------------
# archive helpers
# ---------------------------------------------------------------------------
def test_iso_parsing_and_prefix():
    assert iso_to_epoch("2026-12-25T21:12:23Z") == iso_to_epoch("2026-12-25T21:12:23+00:00")
    assert iso_to_epoch("nonsense") is None
    assert iso_to_epoch(None) is None
    assert series_prefix("KXNBAGAME-26DEC29MILOKC-OKC") == "KXNBAGAME"


def test_duplicate_quotes_collapse():
    quotes = [(1000, 0.4, 0.5), (1000, 0.4, 0.5), (1001, 0.4, 0.5)]
    series = make_series("KDUP-1", quotes)
    series.sort_and_dedupe()
    assert len(series.quotes) == 2


# ---------------------------------------------------------------------------
# fixtures local to this module (a shared conftest would import the package)
# ---------------------------------------------------------------------------
@pytest.fixture(name="flat_market")
def _fixture_flat_market():
    return build_flat_market()


@pytest.fixture(name="jump_market")
def _fixture_jump_market():
    return build_jump_market()


@pytest.fixture(name="settlement_market")
def _fixture_settlement_market():
    return build_settlement_market()
