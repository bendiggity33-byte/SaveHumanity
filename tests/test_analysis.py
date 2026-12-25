"""Report content: evidence classes separated, rankings, questions, weather."""
from sh_arena8804f45e import analysis


def trade(kind, result="win", pnl=0.5, strat="SIM-FULLGAME-ML", edge=0.06):
    return {"ticker": f"T-{kind}-{result}-{pnl}", "event_label": "A @ B",
            "strategy_id": strat, "market_type": "moneyline", "side": "yes",
            "price_cents": 55, "units": 1.0, "gates_passed": 8, "gates_total": 10,
            "gate_decision": "TRADE", "model_prob": 0.61, "edge": edge,
            "entry_reason": "because", "result": result, "pnl_units": pnl,
            "execution_status": kind, "exit_rule": "hold",
            "market_conditions": "demo book", "lesson": "x",
            "gate_detail": {"failed": []}}


def state():
    trades = [trade("backtest_synthetic"), trade("backtest_synthetic", "loss", -0.4),
              trade("paper_unverified", "win", 0.5)]
    return {"slate_date": "2026-12-25", "mode": "degraded", "unit_dollars": 100,
            "gate_threshold": 0.75, "trades": trades,
            "events": [{"category": "NBA", "label": "A @ B", "model_prob": 0.61,
                        "result": "win", "traded": True, "pnl_units": 0.5}],
            "strategy_perf": [], "perf_live": [], "perf_synthetic": [],
            "perf": [], "rejections": [{"ticker": "X", "why": "gates", "concerns": "c"}],
            "questions": ["Q1?"], "suggestions": [], "limitations": ["L1"],
            "flagged": [{"item": "I", "why": "W", "source": "https://s"}],
            "weather": [{"market": "W", "price": 58, "prob": 0.64, "edge": 0.06,
                         "gates_passed": 9, "gates_total": 10, "decision": "TRADE",
                         "forecast": "41F", "revision_delta": 2.5,
                         "ensemble_spread": 2.1}],
            "weather_news": [{"title": "n", "url": "https://w"}],
            "rho_used": 0.11, "verified_trades": 0, "unverified_trades": 1,
            "gate_pass_count": 1, "gates_log": []}


def test_report_separates_evidence_classes():
    s = analysis.trade_analysis_report(state())
    assert "demo_verified" in s and "paper_unverified" in s
    assert "backtest_synthetic" in s
    assert "NOT evidence" in s
    assert "Live-surface P&amp;L" not in s          # markdown, not HTML
    assert "Live-surface P&L (units)" in s


def test_report_contains_required_sections():
    s = analysis.trade_analysis_report(state())
    for heading in ["How to read this report", "Headline", "Strategy performance",
                    "Every trade", "Reasoning per trade", "rejected",
                    "Ranking tables", "Correlation", "Weather markets deep-dive",
                    "Questions to answer", "Suggestions", "Limitations",
                    "Flagged for Review"]:
        assert heading.lower() in s.lower(), heading


def test_questions_are_actionable_and_unique():
    qs = analysis.questions_to_improve({"gates_log": [{"failed": ["G02", "G02"]}],
                                        "unverified_trades": 3})
    assert len(qs) >= 10
    assert any("G02" in q for q in qs)
    assert any("paper-unverified" in q for q in qs)
    assert len(set(qs)) == len(qs)


def test_rankings_sort_by_roi_and_brier():
    trades = [trade("backtest_synthetic", "win", 1.0, strat="A"),
              trade("backtest_synthetic", "loss", -1.0, strat="B")]
    rows = analysis.rank_by_trade_type(trades)
    assert rows[0]["strategy_id"] == "A" and rows[0]["roi"] > rows[-1]["roi"]
    evs = [{"category": "NBA", "model_prob": 0.9, "result": "win"},
           {"category": "NFL", "model_prob": 0.5, "result": "loss"}]
    r = analysis.rank_by_event_type(evs)
    assert r[0]["category"] == "NBA"      # lower brier first


def test_pearson_bounds():
    assert analysis.pearson([1, 2, 3], [2, 4, 6]) == 1.0
    assert analysis.pearson([1, 2], [1, 2]) is None
    assert analysis.pearson([1, 2, 3], [3, 2, 1]) == -1.0


def test_price_time_report_fields():
    st = {"slate_date": "2026-12-25",
          "price_time": [{"market": "M", "type": "crypto", "league": "crypto",
                          "price_usd": 0.47, "ts": 1766620800, "hours": 0.0,
                          "volume": 10}],
          "time_price_summary": {"K": {"n": 5, "span_hours": 4, "slope_cents_per_hour": 1.2,
                                       "slope_z": 2.0, "resid_sd_cents": 0.4,
                                       "range_cents": [40, 47]}},
          "jumps": [{"ticker": "K", "delta_cents": 12, "from_ts": 1, "to_ts": 2,
                     "news_search": "https://news.google.com/search?q=x",
                     "news_check": "unverified_search_url"}]}
    s = analysis.price_time_report(st)
    assert "$0.47" in s and "1766620800" in s and "news.google.com" in s
