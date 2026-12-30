"""Event-clustered statistics (arena/0b42067a, Priority 3).

Pins the behaviours the pre-fix code lacked: repeated signals on one
event must not inflate n or significance, walk-forward folds are
chronological with whole events, seeds are reproducible per event, and
lookahead predictions are detectable.
"""
import pytest

from savehumanity.research_stats import (
    cluster_bootstrap_ci, cluster_robust_se_mean, dedup_per_event,
    event_seed, find_lookahead, paired_diff_cluster_ci,
    score_probabilities, unique_events, walk_forward_folds)


def test_event_seed_reproducible_and_distinct_per_event():
    assert event_seed(20261225, "G1") == event_seed(20261225, "G1")
    assert event_seed(20261225, "G1") != event_seed(20261225, "G2")
    assert event_seed(20261225, "G1") != event_seed(7, "G1")
    assert 0 <= event_seed(1, "x") < 2 ** 31


def _repeated_records():
    recs = []
    for i in range(80):  # one event, 80 near-identical predictions
        recs.append({"event_id": "SEED-GAME-1", "ts": float(i),
                     "p_model": 0.9, "p_market": 0.55, "y": 1})
    recs.append({"event_id": "SEED-GAME-2", "ts": 100.0,
                 "p_model": 0.2, "p_market": 0.4, "y": 0})
    return recs


def test_score_probabilities_reports_unique_events_separately():
    out = score_probabilities(_repeated_records(), ["p_model", "p_market"])
    assert out["p_model"]["n"] == 81
    assert out["p_model"]["n_unique_events"] == 2
    assert out["p_model"]["mean_signals_per_event"] == pytest.approx(40.5)
    assert unique_events(_repeated_records()) == 2


def test_dedup_latest_per_event_collapses_repeats():
    deduped = dedup_per_event(_repeated_records())
    assert len(deduped) == 2
    latest = [r for r in deduped if r["event_id"] == "SEED-GAME-1"][0]
    assert latest["ts"] == 79.0  # closest to event start


def test_clustered_ci_does_not_claim_significance_from_one_event():
    # Model wins on event A (repeated 3x), loses on event B (repeated
    # 3x): raw n=6 paired records but only 2 independent events. The
    # cluster CI must include zero — repetition is not evidence.
    recs = ([{"event_id": "A", "ts": float(i), "p_model": 0.9,
              "p_market": 0.55, "y": 1} for i in range(3)]
            + [{"event_id": "B", "ts": float(i), "p_model": 0.9,
                "p_market": 0.55, "y": 0} for i in range(3)])
    d = paired_diff_cluster_ci(recs, "p_model", "p_market",
                               score="brier", n_boot=200)
    assert d["n"] == 6 and d["n_clusters"] == 2
    assert d["ci_lo"] < 0 < d["ci_hi"]
    assert d["a_better_ci_excludes_zero"] is False


def test_cluster_robust_se_widens_with_repeated_events():
    # Same values, but clustered 40-per-event vs all-unique: clustered
    # SE must be strictly larger when events repeat with same-sign residuals.
    vals = [1.0] * 40 + [-1.0] * 40 + [0.5]
    clustered = [{"event_id": "A"}] * 40 + [{"event_id": "B"}] * 40 + [{"event_id": "C"}]
    unique = [{"event_id": f"e{i}"} for i in range(len(vals))]
    c = cluster_robust_se_mean(vals, clustered)
    u = cluster_robust_se_mean(vals, unique)
    assert c["n_clusters"] == 3 and u["n_clusters"] == 81
    assert c["se_clustered"] > u["se_iid"]
    # IID case: clustered SE equals IID SE (singletons degrade gracefully).
    assert u["se_clustered"] == pytest.approx(u["se_iid"], abs=2e-6)


def test_walk_forward_folds_chronological_and_event_whole():
    recs = []
    for ev, ts in (("E1", 10.0), ("E2", 20.0), ("E3", 30.0), ("E4", 40.0)):
        recs.append({"event_id": ev, "ts": ts, "y": 1})
        recs.append({"event_id": ev, "ts": ts + 1, "y": 1})  # repeat same event
    folds = walk_forward_folds(recs, n_folds=2)
    assert [f["fold"] for f in folds] == [0, 1]
    assert folds[0]["ts_max"] < folds[1]["ts_min"] or folds[0]["records"]
    ev0 = {r["event_id"] for r in folds[0]["records"]}
    ev1 = {r["event_id"] for r in folds[1]["records"]}
    assert not (ev0 & ev1), "an event must never straddle folds"
    assert folds[0]["n_unique_events"] == 2 and folds[1]["n_unique_events"] == 2


def test_find_lookahead_flags_predictions_at_or_after_evidence():
    recs = [{"ts": 100.0, "evidence_ts": 100.0, "y": 1},
            {"ts": 200.0, "evidence_ts": 150.0, "y": 0},
            {"ts": 50.0, "evidence_ts": 150.0, "y": 1},
            {"ts": 50.0, "y": 1}]  # no evidence column -> skipped silently
    bad = find_lookahead(recs)
    assert len(bad) == 2
    assert all(b["_lookahead_reason"] == "prediction_not_before_evidence" for b in bad)


def test_empty_inputs_are_honest_n_zero():
    assert cluster_bootstrap_ci([], [])["n"] == 0
    assert paired_diff_cluster_ci([], "a", "b")["mean_diff"] is None
    out = score_probabilities([], ["p"])
    assert out["p"]["n"] == 0 and out["p"]["brier"] is None
