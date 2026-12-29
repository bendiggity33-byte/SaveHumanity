from savehumanity.roi_analysis import (
    _rank, cluster_bootstrap_roi, collapse_configurations, summarize,
)


def bet(signal_id, ticker, win, cost, pnl):
    return {"signal_id": signal_id, "ticker": ticker, "strategy_id": "S", "ts": signal_id,
            "side": "yes", "win": win, "contracts": 1, "price": cost, "units": 1,
            "tier": "High", "cost_usd": cost, "net_pnl_usd": pnl}


def test_roi_formula_and_small_sample_label():
    row = summarize("x", [bet(1, "A", True, .4, .6), bet(2, "B", False, .5, -.5)],
                    kind="test", stable=True, significant=True)
    assert row["roi_pct"] == 11.11
    assert row["net_pnl_usd"] == .1
    assert row["status"] == "TOO_SMALL"
    assert row["n_independent_tickers"] == 2


def test_bootstrap_clusters_repeated_tickers():
    rows = [bet(1, "A", True, .5, .5), bet(2, "A", True, .5, .5),
            bet(3, "B", False, .5, -.5)]
    lo, hi = cluster_bootstrap_roi(rows, samples=300, seed=7)
    assert lo is not None and hi is not None
    assert lo <= 0 <= hi


def test_equivalent_configurations_collapsed():
    bets = [bet(1, "A", True, .5, .5)]
    configs = [
        {"config": "k5", "description": "a", "bets": bets, "stable": False,
         "significant_bonferroni": False},
        {"config": "k6", "description": "b", "bets": bets, "stable": False,
         "significant_bonferroni": False},
    ]
    rows = collapse_configurations(configs)
    assert len(rows) == 1
    assert rows[0]["equivalent_config_count"] == 2
    assert rows[0]["equivalent_configs"] == ["k5", "k6"]


def test_evidence_status_ranks_before_roi():
    weak = {"name": "lucky", "status": "TOO_SMALL", "n_independent_tickers": 1,
            "roi_ci95_cluster_pct": [100, 100], "roi_pct": 100}
    strong = {"name": "tested", "status": "NOT_SIGNIFICANT", "n_independent_tickers": 40,
              "roi_ci95_cluster_pct": [-2, 8], "roi_pct": 3}
    ranked = _rank([weak, strong])
    assert ranked[0]["name"] == "tested"
    assert [x["rank"] for x in ranked] == [1, 2]
