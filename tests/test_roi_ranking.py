"""Tests for savehumanity/roi_ranking.py (session arena/d9bb90e2-savehumanity).

Pure-function tests use hand-computed economics; payload tests use
synthetic in-memory rows in the exact shape build_payload consumes; one
smoke test runs the real CLI against the committed DB into tmp_path and
checks the --verify round-trip (skipped if the DB is absent).
"""
import csv
import json
from pathlib import Path

import pytest

from savehumanity import roi_ranking as roi

REPO_DB = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
GATE_KEYS_10 = ["provenance", "risk_limits", "agreement", "edge_ev",
                "edge_vs_market", "freshness", "injury_risk", "liquidity",
                "luck_band", "sample_mc"]


def _gates(passed: int, hard_pass: bool = True):
    """10-gate dict with `passed` True; hard gates pass unless hard_pass=False
    (then provenance fails and one other gate passes to keep the count)."""
    gates = {k: False for k in GATE_KEYS_10}
    order = ["risk_limits"] + [k for k in GATE_KEYS_10 if k not in ("risk_limits", "provenance")]
    if hard_pass:
        gates["provenance"] = True
        for k in order[: max(0, passed - 1)]:
            gates[k] = True
    else:
        for k in order[:passed]:
            gates[k] = True
    return gates


def _sig(i, *, ticker=None, side="yes", strategy="S1", price=0.50, model=0.55,
         win=True, decision="BET", game=None, gates_passed=9, hard_pass=True,
         ts=None, league="NBA"):
    return {
        "id": i, "ts": 1_700_000_000.0 + i if ts is None else ts,
        "ticker": ticker or f"T{i}", "side": side, "strategy_id": strategy,
        "decision": decision, "game_id": game or f"G{i}", "league": league,
        "model_prob": model, "market_prob": price, "price_usd": price,
        "win": win, "gates": _gates(gates_passed, hard_pass),
        "source": "S1_kalshi_resolution", "evidence_ts": 1_700_100_000.0 + i,
    }


def _loaded(rows, *, signals_total=None):
    enriched = [roi.enrich(dict(r), 0.07) for r in rows]
    return {
        "settled_raw": enriched,
        "demo_trades": [],
        "coverage_counts": {"seed_excluded": 0, "settled": len(enriched)},
        "signals_total": signals_total if signals_total is not None else len(rows),
        "inputs_for_hash": {"signals": [[r["id"]] for r in rows]},
    }


def _payload(rows, **kw):
    args = dict(db_path=Path("data/savehumanity.db"), finals_db_path=None,
                fee_rate=0.07, min_ranked_n=30, min_ranked_games=15,
                generated_at="2026-01-01T00:00:00Z",
                command="python -m savehumanity.roi_ranking")
    args.update(kw)
    return roi.build_payload(_loaded(rows), **args)


# ---------------------------------------------------------------- economics

def test_economics_win_and_loss_hand_computed():
    w = roi.signal_economics(True, 0.50, 0.07)
    assert w["fee_pc"] == pytest.approx(0.07 * 0.25)
    assert w["net_pc"] == pytest.approx(0.5 - 0.0175)
    assert w["roi"] == pytest.approx(0.4825 / 0.5)
    l = roi.signal_economics(False, 0.50, 0.07)
    assert l["net_pc"] == pytest.approx(-0.5175)
    assert l["roi"] == pytest.approx(-1.035)
    # gross + fee identity
    assert w["gross_pc"] - w["fee_pc"] == pytest.approx(w["net_pc"])


def test_economics_rejects_bad_price():
    for bad in (0.0, 1.0, -0.1, 1.5):
        with pytest.raises(ValueError):
            roi.signal_economics(True, bad, 0.07)


def test_enrich_claimed_ev_uses_same_fee():
    r = roi.enrich(_sig(1, price=0.40, model=0.55), 0.07)
    # claimed EV = p - price - 0.07*price*(1-price)
    assert r["claimed_ev_pc"] == pytest.approx(0.55 - 0.40 - 0.07 * 0.4 * 0.6, abs=1e-6)
    assert r["edge_prob"] == pytest.approx(0.15)
    assert (r["gates_passed"], r["gates_total"]) == (9, 10)


# ------------------------------------------------------------------- dedup

def test_dedup_keeps_earliest_per_leg_and_strategy():
    rows = [
        _sig(5, ticker="T", ts=200.0),
        _sig(3, ticker="T", ts=100.0),          # earliest -> kept
        _sig(4, ticker="T", ts=100.0),          # same ts, higher id -> dropped
        _sig(6, ticker="T", strategy="S2"),     # different strategy -> kept
        _sig(7, ticker="U"),                    # different leg -> kept
    ]
    kept = roi.dedup_signals(rows)
    assert [r["id"] for r in kept] == [3, 6, 7] or {r["id"] for r in kept} == {3, 6, 7}
    assert roi.dedup_signals(rows[::-1]) == kept  # order-independent


# -------------------------------------------------------------- summarize

def test_summarize_hand_computed():
    rows = [roi.enrich(_sig(1, win=True), 0.07), roi.enrich(_sig(2, win=False), 0.07)]
    m = roi.summarize_group("g", rows)
    assert m["n_settled_deduped"] == 2 and m["wins"] == 1
    assert m["win_rate"] == pytest.approx(0.5)
    assert m["cost_usd_1contract_each"] == pytest.approx(1.0)
    assert m["net_usd_1contract_each"] == pytest.approx(0.4825 - 0.5175)
    assert m["roi_net_pct"] == pytest.approx(-3.5)
    assert m["confidence"] == "MICRO"
    assert m["win_rate_ci95"][0] < 0.5 < m["win_rate_ci95"][1]


def test_confidence_tiers_respect_games_breadth():
    assert roi.confidence_label(0, 0) == "NO_EVIDENCE"
    assert roi.confidence_label(9, 9) == "MICRO"
    assert roi.confidence_label(10, 10) == "PROVISIONAL"
    assert roi.confidence_label(30, 14) == "PROVISIONAL"   # count ok, games short
    assert roi.confidence_label(30, 15) == "RANKED"
    assert roi.confidence_label(29, 29) == "PROVISIONAL"


def test_wilson_ci_bounds():
    lo, hi = roi.wilson_ci(0, 10)
    assert lo == 0.0 and 0.2 < hi < 0.4
    lo, hi = roi.wilson_ci(10, 10)
    assert 0.6 < lo < 0.8 and hi == 1.0
    assert roi.wilson_ci(0, 0) == (None, None)


def test_ranked_group_beats_lucky_micro_group():
    ranked_rows = [roi.enrich(_sig(i, game=f"G{i % 15}", win=(i % 2 == 0)), 0.07)
                   for i in range(30)]                       # ROI ~ slightly negative, RANKED
    micro_rows = [roi.enrich(_sig(100, price=0.10, model=0.20, win=True), 0.07)]  # +~800% luck
    ranked = roi.rank_groups({"steady": ranked_rows, "lucky_penny": micro_rows})
    assert [r["group"] for r in ranked] == ["steady", "lucky_penny"]
    assert ranked[0]["confidence"] == "RANKED" and ranked[0]["roi_rank"] == 1
    assert ranked[1]["roi_net_pct"] > 100


# ------------------------------------------------------------------ buckets

def test_bucket_boundaries():
    assert roi.price_bucket(0.09) == "<$0.10" and roi.price_bucket(0.10) == "$0.10-0.30"
    assert roi.price_bucket(0.30) == "$0.30-0.50" and roi.price_bucket(0.70) == ">$0.70"
    assert roi.edge_bucket(-0.01) == "edge<0" and roi.edge_bucket(0.0) == "edge 0-0.03"
    assert roi.edge_bucket(0.03) == "edge 0.03-0.10" and roi.edge_bucket(0.10) == "edge>0.10"
    assert roi.edge_bucket(None) == "unknown" and roi.model_bucket(None) == "unknown"


# --------------------------------------------------------------- gate sweep

def test_gate_sweep_gate_count_only_and_bonferroni():
    rows = []
    for i in range(6):
        rows.append(_sig(i, gates_passed=10, win=True))
    for i in range(6, 12):
        rows.append(_sig(i, gates_passed=6, win=False))
    enriched = [roi.enrich(r, 0.07) for r in rows]
    raw = enriched  # sweep takes enriched rows (gates dict preserved by enrich copy)
    sweep = roi.run_gate_sweep(enriched, raw, 0.07)
    by_k = {s["required_passes"]: s for s in sweep}
    assert by_k[5]["n_settled_deduped"] == 12 and by_k[10]["n_settled_deduped"] == 6
    assert by_k[5]["bonferroni_alpha_6"] == pytest.approx(0.05 / 6, abs=1e-6)
    assert by_k[10]["roi_net_pct"] > by_k[5]["roi_net_pct"]


# ------------------------------------------------------------------- payload

def test_build_payload_ranking_baselines_and_hash_stability():
    rows = [_sig(i, strategy="steady", game=f"G{i % 15}", win=(i % 3 != 0)) for i in range(30)]
    rows += [_sig(50, strategy="lucky", price=0.10, model=0.20, win=True)]
    rows += [_sig(51, ticker="T50", strategy="lucky", price=0.10, model=0.20, win=True, ts=5.0)]
    p1 = _payload(rows)
    p2 = _payload(rows, generated_at="2030-01-01T00:00:00Z")  # timestamp must not affect hash
    assert p1["meta"]["payload_sha256"] == p2["meta"]["payload_sha256"]
    assert roi.payload_sha256(p1) == p1["meta"]["payload_sha256"]
    strats = p1["rankings"]["by_strategy_roi_ranked"]
    assert strats[0]["group"] == "steady" and strats[0]["confidence"] == "RANKED"
    assert p1["coverage"]["settled_deduped_signals"] == 31
    assert p1["baselines"]["ALL_deduped"]["n_settled_deduped"] == 31
    md = roi.render_markdown(p1)
    assert "## Bottom line (60 seconds)" in md and "How to reproduce" in md
    assert "Best RANKED strategy by ROI" in md
    csv_rows = list(csv.DictReader(roi.render_csv(p1).splitlines()))
    assert len(csv_rows) == 31
    rois = [float(r["roi_pct"]) for r in csv_rows]
    assert rois == sorted(rois, reverse=True)


def test_build_payload_empty_no_settled():
    p = _payload([])
    assert p["coverage"]["settled_deduped_signals"] == 0
    assert p["baselines"]["ALL_deduped"]["roi_net_pct"] is None
    assert "No settled signals at all" in roi.render_markdown(p)


# ------------------------------------------------------------ real DB smoke

@pytest.mark.skipif(not REPO_DB.exists(), reason="canonical DB not present")
def test_cli_roundtrip_and_verify_on_committed_db(tmp_path):
    out = tmp_path / "reports"
    assert roi.main(["--out-dir", str(out)]) == 0
    md = (out / "ROI_RANKING.md").read_text()
    assert "ROI RANKING" in md and "How to reproduce" in md
    payload = json.loads((out / "roi_ranking.json").read_text())
    assert roi.payload_sha256(payload) == payload["meta"]["payload_sha256"]
    assert payload["coverage"]["settled_deduped_signals"] >= 1
    assert payload["coverage"]["settled_deduped_signals"] <= payload["coverage"]["settled_raw_signals"]
    with open(out / "roi_signals.csv") as fh:
        assert len(list(csv.DictReader(fh))) == payload["coverage"]["settled_deduped_signals"]
    # --verify passes on unchanged DB, fails after tampering with committed JSON
    assert roi.main(["--out-dir", str(out), "--verify"]) == 0
    tampered = json.loads((out / "roi_ranking.json").read_text())
    tampered["baselines"]["ALL_deduped"]["roi_net_pct"] = 999.0
    (out / "roi_ranking.json").write_text(json.dumps(tampered))
    assert roi.main(["--out-dir", str(out), "--verify"]) == 1
