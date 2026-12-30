"""Regression tests for gate-threshold evaluation (session be3d297b, Priority 6).

Hermetic: hand-built signal rows. Checks the arithmetic of the 75% rule (8/10, not 7/10),
that cutoffs are monotone in n, that the chronological split is by signal time, and that the
report never presents an in-sample result as validated.
"""
import pytest

from savehumanity import gate_threshold as G


def _row(sid, passed, total=10, win=True, ts="2026-12-01T00:00:00Z", price=0.5):
    fee = G.signal_roi.fee_per_contract(price)
    pnl = round((1 - price) - fee, 6) if win else round(-price - fee, 6)
    return {"signal_id": sid, "gates_passed": passed, "gates_total": total, "signal_ts": ts,
            "stake_usd": round(price + fee, 6), "pnl_usd": pnl, "price_usd": price, "won": win,
            "evidence_ts": 1.0}


@pytest.mark.parametrize("fraction,total,expected", [
    (0.75, 10, 8),    # 7.5 -> 8 gates: a rule of 75% of 10 is NOT satisfied by 7 gates
    (0.5, 10, 5),
    (1.0, 10, 10),
    (0.75, 8, 6),     # exact multiple: 6/8 = 0.75 passes
    (0.75, 4, 3),
])
def test_need_rounds_up_so_seventy_five_percent_of_ten_is_eight(fraction, total, expected):
    assert G._need(fraction, total) == expected


def test_seven_of_ten_does_not_clear_the_configured_rule():
    rows = [_row(i, 7) for i in range(10)]
    res = G.evaluate(rows)
    assert res["configured_rule"]["min_gates"] == 8
    assert res["configured_rule"]["n"] == 0


def test_cutoff_counts_are_monotone_non_increasing():
    rows = [_row(i, p) for i, p in enumerate([6, 6, 7, 8, 8, 9, 10, 5, 7, 8])]
    res = G.evaluate(rows)
    ns = [c["all"]["n"] for c in res["cutoffs"]]
    assert ns == sorted(ns, reverse=True)
    assert ns[0] == len(rows)


def test_chronological_split_uses_signal_time_not_input_order():
    late = [_row(1, 8, ts="2026-12-20T00:00:00Z", win=False),
            _row(2, 8, ts="2026-12-21T00:00:00Z", win=False)]
    early = [_row(3, 8, ts="2026-12-01T00:00:00Z", win=True),
             _row(4, 8, ts="2026-12-02T00:00:00Z", win=True)]
    res = G.evaluate(late + early)  # deliberately shuffled
    assert res["chronological_split"]["early_n"] == 2
    e = next(c for c in res["cutoffs"] if c["min_gates"] == 8)["early_half"]
    assert e["wins"] == 2 and e["n"] == 2


def test_configured_result_matches_manual_sum():
    rows = [_row(1, 8, win=True), _row(2, 9, win=False), _row(3, 7, win=True)]
    res = G.evaluate(rows)
    c = res["configured_rule"]
    assert c["n"] == 2
    assert c["pnl_usd"] == pytest.approx(rows[0]["pnl_usd"] + rows[1]["pnl_usd"], abs=1e-6)


def test_every_result_carries_in_sample_limits():
    res = G.evaluate([_row(1, 8)])
    text = " ".join(res["limits"]).lower()
    assert "in-sample" in text
    assert "pseudo-holdout" in text
    md = G.render_md({**res, "payload_sha256": "x" * 64})
    assert "not out-of-sample validated" in md.lower()


def test_empty_input_is_reported_not_fabricated():
    res = G.evaluate([])
    assert res["n_resolved"] == 0
    assert res["cutoffs"] == []
    assert res["verdict"] == "NO RESOLVED SIGNALS"


def test_real_store_evaluation_is_reproducible():
    import pytest as _p
    from pathlib import Path
    db = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
    if not db.exists():
        _p.skip("real store absent")
    a = G.build(db)
    b = G.build(db)
    assert a["payload_sha256"] == b["payload_sha256"]
