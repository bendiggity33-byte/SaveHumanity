"""Dashboard: projection and bet surfaces separated, escapes content, no secrets."""
import re

from sh_arena8804f45e.dashboard import render


def state():
    return {
        "slate_date": "2026-12-25", "mode": "degraded", "unit_dollars": 100,
        "gate_threshold": 0.75, "gate_threshold_passed": "8 of 10",
        "connection": {"auth_status": "unavailable", "auth_ok": False,
                       "auth_detail": "TLS EOF"},
        "ledger": {"ok": True, "head": "abc", "length": 3},
        "verified_trades": 0, "unverified_trades": 2, "gate_pass_count": 2,
        "events": [{"label": "MIA @ BOS", "league": "NBA", "price_cents": 59,
                    "fair_home_pct": "74.8%", "est_a_margin": 8.1,
                    "est_b_margin": 6.4, "disagreement": 1.7, "blend_margin": 7.3,
                    "category": "NBA", "model_prob": 0.748}],
        "trades": [{"ticker": "T1", "event_label": "MIA @ BOS", "side": "yes",
                    "price_cents": 53, "units": 3.0, "gates_passed": 8,
                    "gates_total": 10, "edge": 0.218, "result": None,
                    "pnl_units": 0.0, "execution_status": "paper_unverified",
                    "entry_reason": "r", "gate_decision": "TRADE",
                    "market_conditions": "m", "exit_rule": "hold", "lesson": "l",
                    "model_prob": 0.748}],
        "rejections": [{"ticker": "X", "why": "gates", "concerns": "c"}],
        "bets": [{"ticker": "T1", "side": "yes", "price_cents": 53, "units": 3.0,
                  "gates_passed": 8, "gates_total": 10, "edge": 0.218,
                  "status": "paper_unverified"}],
        "gates_log": [{"event": "e", "passed": 8, "total": 10, "ratio": 0.8,
                       "decision": "TRADE", "failed": ["G02"]}],
        "gate_definitions": [{"id": "G01", "name": "n", "threshold": "t"}],
        "perf_live": [], "perf_synthetic": [], "rank_trade_type": [],
        "rank_event_type": [], "best_trades": [],
        "questions": ["Q1?"], "suggestions": [], "change_log": ["c1"],
        "price_time": [], "time_price_summary": {}, "jumps": [], "resolutions": [],
        "weather": [], "weather_news": [],
        "injuries": {"revision_time": "2026-12-25T08:15:00Z",
                     "retrieval_time": "2026-12-25T09:00:00Z", "stale": True,
                     "status": "fixture", "status_changes": {}, "team_impact": {}},
        "injury_archive": [("p.pdf", "abc123")],
        "luck_rows": [], "rest_rows": [], "parlays": [], "blended_priors": [],
        "limitations": ["L1"], "flagged": [{"item": "I", "why": "W",
                                            "source": "https://s"}],
    }


def test_projection_and_bet_are_separate_sections():
    html = render(state())
    assert 'id="t-proj"' in html and 'id="t-bet"' in html
    proj = html.split('id="t-proj"')[1].split("</section>")[0]
    bet = html.split('id="t-bet"')[1].split("</section>")[0]
    assert "Projection surface" in proj and "Bet surface" not in proj
    assert "Bet surface" in bet and "Projection surface" not in bet
    # the bet panel must not leak the projection table and vice versa
    assert "Est A margin" in proj and "Est A margin" not in bet
    assert "Gated content" in bet


def test_demo_only_badge_and_ledger_state_present():
    html = render(state())
    assert "DEMO ONLY" in html
    assert "Ledger chain: verified" in html


def test_injury_banner_shows_both_timestamps():
    html = render(state())
    inj = html.split('id="t-inj"')[1].split("</section>")[0]
    assert "2026-12-25T08:15:00Z" in inj and "2026-12-25T09:00:00Z" in inj
    assert "STALE" in inj


def test_flagged_items_rendered_with_source_links():
    html = render(state())
    assert 'href="https://s"' in html and "Flagged for Review" in html


def test_no_unrendered_placeholders():
    html = render(state())
    assert "{'" not in html and "None<" not in html
    assert html.count("<section") == html.count("</section>")


def test_content_is_html_escaped():
    s = state()
    s["flagged"] = [{"item": "<script>alert(1)</script>", "why": "w"}]
    html = render(s)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
