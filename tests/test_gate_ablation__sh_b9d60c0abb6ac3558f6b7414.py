"""Regression tests for the isolated arena/4650fc18 paper research harness."""
from __future__ import annotations

import json
import re

import pytest

from arena_4650fc18.gate_ablation__sh_bcdd8bbdd69a1f699fa10976 import (
    HARD_GATES,
    chronological_folds,
    evaluate_policy,
    load_records,
    policy_decision,
    prepare_record,
    prepare_records,
    records_from_sqlite,
    render_markdown,
    run_ablation,
    write_report,
)

GATES = [
    "FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
    "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS",
]


def gate_rows(failed=()):
    return [{"gate_name": name, "passed": name not in failed} for name in GATES]


def record(index, *, ts=None, failed=(), outcome=True, verified=True,
           decision="BET", side="yes", source="SYNTHETIC_TEST"):
    return {
        "record_id": f"synthetic-{index}",
        "ts": float(index if ts is None else ts),
        "strategy_id": "SYNTHETIC-ONLY",
        "event_type": "Synthetic",
        "side": side,
        "model_prob": 0.60,
        "market_prob": 0.50,
        "price_usd": 0.50,
        "contracts": 10,
        "decision": decision,
        "outcome_yes": outcome,
        "outcome_verified": verified,
        "settled_pick": verified,
        "is_pick": True,
        "provenance_ok": "PROVENANCE" not in failed,
        "source": source,
        "gates": gate_rows(failed),
    }


def test_policy_requires_complete_distinct_gates_and_hard_gates():
    complete = prepare_record(record(1))
    assert policy_decision(complete)["decision"] == "BET"

    nine = prepare_record(record(2))
    nine["gates"] = nine["gates"][:-1]
    assert policy_decision(nine)["decision"] == "REJECT"
    assert not policy_decision(nine)["complete"]

    duplicate = prepare_record(record(3))
    duplicate["gates"][-1] = duplicate["gates"][0]
    assert not policy_decision(duplicate)["complete"]

    no_provenance = prepare_record(record(4, failed=("PROVENANCE", "LIQUIDITY")))
    decision = policy_decision(no_provenance)
    assert decision["decision"] == "REJECT"
    assert not decision["hard_ok"]

    seven_passes = prepare_record(record(5, failed=("EDGE_EV", "AGREEMENT", "LIQUIDITY")))
    assert policy_decision(seven_passes)["n_pass"] == 7
    assert policy_decision(seven_passes)["decision"] == "REJECT"


def test_single_gate_ablation_drops_only_non_hard_gate():
    row = prepare_record(record(1, failed=("EDGE_EV", "AGREEMENT", "LIQUIDITY")))
    assert policy_decision(row)["decision"] == "REJECT"
    # Dropping LIQUIDITY leaves 7/9 = 77.8%, while both hard gates remain.
    variant = policy_decision(row, ablate="LIQUIDITY")
    assert variant["decision"] == "BET"
    assert variant["n_evaluated"] == 9
    assert variant["hard_ok"]
    for hard in HARD_GATES:
        with pytest.raises(ValueError):
            policy_decision(row, ablate=hard)
    # Dropping a gate that was not present cannot manufacture completeness.
    assert not policy_decision(row, ablate="NOT_A_GATE")["complete"]


def test_no_side_outcome_is_inverted_exactly_once_and_pnl_is_transparent():
    row = prepare_record(record(1, side="no", outcome=False), fee_rate=0.07)
    audit = evaluate_policy([row], policy="test")[0]
    # NO wins when YES loses.  Gross = 10 * (1 - .5) = 5; approximate fee=.175.
    assert audit["outcome_side"] is True
    assert audit["pnl_usd"] == pytest.approx(4.825)
    assert audit["pnl_source"] == "counterfactual_formula_approx_fees"

    losing = prepare_record(record(2, side="no", outcome=True), fee_rate=0.07)
    audit = evaluate_policy([losing], policy="test")[0]
    assert audit["outcome_side"] is False
    assert audit["pnl_usd"] == pytest.approx(-5.175)


def test_walk_forward_folds_are_chronological_and_exclude_missing_timestamps():
    missing = record(99)
    missing["ts"] = None
    rows = prepare_records([record(i, ts=i) for i in range(1, 9)] + [missing])
    folds = chronological_folds(rows, min_train=4, fold_size=2)
    assert len(folds) == 2
    seen_test = []
    for fold in folds:
        assert fold["train_end_ts"] < fold["test_start_ts"]
        assert all(row["ts"] is not None for row in fold["test"])
        seen_test.extend(row["record_id"] for row in fold["test"])
    assert "synthetic-99" not in seen_test
    assert seen_test == ["synthetic-5", "synthetic-6", "synthetic-7", "synthetic-8"]


def test_insufficient_sample_never_promotes_a_threshold_and_preserves_input_hash(tmp_path):
    rows = [record(i) for i in range(1, 4)]
    result = run_ablation(rows, min_settled=100, source="synthetic-test")
    assert result["status"] == "INSUFFICIENT_SAMPLE"
    assert result["recommendations"] == []
    assert result["live_execution"] is False
    assert result["preregistration"]["input_sha256"] == result["input"]["input_sha256"]
    assert "Insufficient evidence" in render_markdown(result)

    paths = write_report(result, tmp_path)
    for path in paths.values():
        assert re.search(r"__sh_[0-9a-f]{24}\.", path) or re.search(r"__sh-[0-9a-f]{24}\.", path)
    spec = json.loads((tmp_path / paths["preregistration"].split("/")[-1]).read_text())
    assert spec["paper_only"] is True
    assert spec["input_sha256"] == result["input"]["input_sha256"]


def test_completed_paper_run_uses_two_held_out_folds_and_is_json_serializable():
    rows = [record(i, failed=("LIQUIDITY",) if i % 3 == 0 else ()) for i in range(1, 9)]
    result = run_ablation(rows, min_settled=4, min_train=4, fold_size=2,
                          source="synthetic-test")
    assert result["status"] == "COMPLETED_PAPER_ONLY"
    assert len(result["folds"]) == 2
    assert result["baseline"]["n_records"] == 4  # only held-out test rows
    assert result["live_execution"] is False
    assert all(row["gate_name"] not in HARD_GATES for row in result["ablations"])
    assert result["preregistration"]["paper_only"] is True
    json.dumps(result)
    assert "No orders were placed" in render_markdown(result)


def test_invalid_probabilities_are_not_silently_used():
    row = prepare_record(record(1))
    row["model_prob"] = 1.2
    # Re-prepare through the public normalizer, as an adapter would.
    raw = dict(row, model_prob=1.2)
    normalized = prepare_record(raw)
    assert normalized["model_prob"] is None
    assert "model_prob" in normalized["invalid_probability_fields"]


def test_sqlite_adapter_does_not_turn_closed_early_exit_into_settled_pick(tmp_path):
    from savehumanity.db import connect

    path = tmp_path / "canonical.db"
    conn = connect(path)
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,source,verified) "
                 "VALUES('g1','NBA','2026-01-01','Away','Home','final',90,100,'OFFICIAL_TEST',1)")
    conn.execute("INSERT INTO markets(ticker,title,category,league,market_kind,side_team,source) "
                 "VALUES('t1','Home wins','NBA','NBA','moneyline','Home','kalshi_demo')")
    conn.execute("INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,decision) "
                 "VALUES(1,1,'g1','t1','s','yes',.6,.5,.5,'REJECT')")
    conn.execute("INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,price_usd,strategy_id,status,pnl_usd) "
                 "VALUES(1,1,'c1','t1','yes',10,.5,'s','closed',-1.25)")
    conn.commit()
    conn.close()

    rows = records_from_sqlite(path)
    assert len(rows) == 1
    assert rows[0]["outcome_yes"] is True  # official final can inform research
    assert rows[0]["settled_pick"] is False  # closed early exit is not settlement
    assert rows[0]["pnl_usd"] == -1.25  # raw value remains visible for audit
    normalized = prepare_record(rows[0])
    audit = evaluate_policy([normalized])[0]
    assert audit["pnl_source"] != "recorded_verified_pnl"


def test_jsonl_loader_preserves_rows(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text("\n".join(json.dumps(record(i)) for i in range(2)) + "\n")
    assert len(load_records(path)) == 2
