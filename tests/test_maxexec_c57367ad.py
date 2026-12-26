"""Session sh_c57367ad — gate rule, staking tiers, ledger, backtest hygiene."""
import json
from datetime import datetime, timezone

import pytest

from savehumanity import maxexec_c57367ad as mx


def full_pass_ctx(**over):
    now = datetime.now(timezone.utc)
    ctx = {
        "retrieved_at_iso": now.isoformat(),
        "provenance_ok": True,
        "edge": 0.10,
        "ev_per_contract": 0.05,
        "estimator_disagreement": 0.02,
        "luck_z_home": 0.5,
        "luck_z_away": -0.4,
        "injury_status_known": True,
        "rest_diff_days": 1,
        "travel_miles_diff": 100.0,
        "spread_dollars": 0.02,
        "open_interest": 500,
        "market_prob_is_real": True,
        "demo_only_confirmed": True,
        "duplicate_client_order_id": False,
        "daily_risk_units_after": 1.0,
    }
    ctx.update(over)
    return ctx


def test_ten_passing_gates_allow_trade():
    ev = mx.evaluate_event_gates(full_pass_ctx())
    assert ev["session_decision"]["passed_gates"] == 10
    assert ev["session_decision"]["decision"] == "TRADE"


def test_seven_passing_gates_block_trade_even_without_hard_fail():
    ev = mx.evaluate_event_gates(full_pass_ctx(edge=0.0, ev_per_contract=-0.01,
                                               estimator_disagreement=0.50))
    d = ev["session_decision"]
    assert d["passed_gates"] == 7
    assert d["decision"] == "NO_TRADE"


def test_eight_of_ten_allowed_but_hard_provenance_fail_blocks():
    # exactly 8 pass, but G02 fails -> hard block
    ev = mx.evaluate_event_gates(full_pass_ctx(provenance_ok=False, edge=0.0))
    d = ev["session_decision"]
    assert d["passed_gates"] == 8
    assert d["hard_gates_ok"] is False
    assert d["decision"] == "NO_TRADE"


def test_na_counts_against_denominator():
    ctx = full_pass_ctx()
    del ctx["edge"], ctx["estimator_disagreement"]
    ev = mx.evaluate_event_gates(ctx)
    d = ev["session_decision"]
    assert d["passed_gates"] == 8
    # G03/G05 are NA: 8 PASS of 10 total meets >=75% of ten, hard gates OK
    assert d["decision"] == "TRADE"
    ctx2 = full_pass_ctx()
    del ctx2["edge"], ctx2["estimator_disagreement"], ctx2["luck_z_home"]
    ev2 = mx.evaluate_event_gates(ctx2)
    assert ev2["session_decision"]["decision"] == "NO_TRADE"


def test_duplicate_order_refused_without_credentials():
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        ledger = mx.Ledger(Path(td) / "led.jsonl")
        ledger.append("EXECUTION", {"client_order_id": "sh-dup-1"})
        res = mx.try_place_demo_order(ticker="KXTEST-1", side_yes=True, price=0.5,
                                      contracts=10, client_order_id="sh-dup-1",
                                      ledger=ledger)
        assert res["status"] == "DUPLICATE_REFUSED"


def test_paper_execution_never_labeled_placed(monkeypatch):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        ledger = mx.Ledger(Path(td) / "led.jsonl")
        res = mx.try_place_demo_order(ticker="KXTEST-1", side_yes=True, price=0.5,
                                      contracts=10, client_order_id="sh-paper-1",
                                      ledger=ledger)
        assert res["status"] == "PAPER_NOT_PLACED"


def test_ledger_tamper_detection(tmp_path):
    ledger = mx.Ledger(tmp_path / "led.jsonl")
    ledger.append("A", {"x": 1})
    ledger.append("B", {"y": 2})
    assert ledger.verify()["ok"] is True
    lines = (tmp_path / "led.jsonl").read_text().splitlines()
    lines[0] = lines[0].replace('"x": 1', '"x": 999')
    (tmp_path / "led.jsonl").write_text("\n".join(lines) + "\n")
    reloaded = mx.Ledger(tmp_path / "led.jsonl")
    assert reloaded.verify()["ok"] is False


def _series_map(rows):
    return {"KXTEST-1": {"series": rows, "category": "Crypto", "title": "t",
                         "series_ticker": "KXTEST"}}


def test_backtest_no_lookahead_and_direction():
    # jump +0.30 at i=1, then drifts up: momentum profits, reversion loses
    rows = [(0.0, 0.40, 0.42, 0.38), (10.0, 0.70, 0.72, 0.68),
            (20.0, 0.75, None, None), (30.0, 0.80, None, None), (40.0, 0.85, None, None),
            (50.0, 0.90, None, None), (60.0, 0.92, None, None)]
    mom = mx.backtest_sharp_move(_series_map(rows), mode="momentum", hold=5)
    rev = mx.backtest_sharp_move(_series_map(rows), mode="reversion", hold=5)
    assert len(mom) == 1 and len(rev) == 1
    assert mom[0]["pnl_per_contract"] > rev[0]["pnl_per_contract"]
    # entry must be the post-jump observation (ts=10), never future info
    assert mom[0]["entry_ts"] == 10.0


def test_backtest_require_quote_filters_unquoted_jumps():
    rows = [(0.0, 0.50, None, None), (10.0, 0.80, None, None),
            (20.0, 0.90, None, None), (30.0, 0.95, None, None)]
    out = mx.backtest_sharp_move(_series_map(rows), mode="momentum", hold=2,
                                 require_quote=True)
    assert out == []


def test_sharp_move_detection_threshold():
    rows = [(0.0, 0.50, 0.51, 0.49), (10.0, 0.59, None, None), (20.0, 0.70, None, None)]
    moves = mx.detect_sharp_moves(_series_map(rows), threshold=0.10)
    assert len(moves) == 1 and moves[0]["delta"] == pytest.approx(0.11)


def test_seed_slate_session_run(tmp_path):
    # tiny run against the real seed file copied into a tmp root layout
    import shutil
    from pathlib import Path
    root = Path(tmp_path)
    (root / "data").mkdir()
    shutil.copy("data/seed_slate.json", root / "data" / "seed_slate.json")
    run = mx.run_session(root, n_sims=200)
    moneylines = [s for s in run["sports"]]
    assert len(moneylines) == 4  # prop markets excluded from game simulator
    for s in moneylines:
        assert 0 <= s["disagreement"] <= 1
        assert s["decision"] in ("TRADE", "NO_TRADE")
        assert s["gates"]["session_decision"]["passed_gates"] <= 10
        # synthetic seed: provenance hard gate must block live trading
        assert s["decision"] == "NO_TRADE"
    assert run["ledger"]["ok"] is True
    assert (root / "strategies" / f"prereg_{mx.SESSION}_sim_edge_1unit.json").exists()
    assert (root / "reports" / f"{mx.SESSION}_TRADE_ANALYSIS_STRATEGY_RESEARCH.md").exists()
    parlays = run["parlays"]["parlays"]
    assert parlays and parlays[0]["naive_prob"] > 0
    # regression: hit condition must not be inverted — with rho>0 and all
    # legs "over", the copula joint must be >= naive product (Slepian),
    # not far below it (the run-1 bug gave 0.057 vs naive 0.095).
    assert parlays[0]["copula_prob"] >= parlays[0]["naive_prob"] * 0.9


def test_prereg_frozen_before_bets_and_hash_logged(tmp_path):
    from pathlib import Path
    root = Path(tmp_path)
    (root / "data").mkdir()
    ledger = mx.Ledger(root / "data" / f"{mx.SESSION}_ledger.jsonl")
    p = mx.freeze_preregistration(root, ledger)
    spec = json.loads(p.read_text())
    assert spec["gate_rule"]["min_passed_of_10"] == 8
    assert spec["sizing"]["system"] == "standardized_1_unit_confidence"
    assert any(e["kind"] == "PREREGISTRATION_FROZEN" for e in ledger.entries)
    # freezing again must not duplicate the ledger entry or change the file
    before = p.read_text()
    mx.freeze_preregistration(root, ledger)
    assert p.read_text() == before
    assert sum(1 for e in ledger.entries if e["kind"] == "PREREGISTRATION_FROZEN") == 1
