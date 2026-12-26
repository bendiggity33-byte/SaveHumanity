"""Exit wording + unmeasured-hold display (session cef4217e).

Two reporting defects that made correct numbers read as the wrong story:

1. `exits.evaluate_exit` printed BOTH `adverse=$x` and `gain=-$x`. On a winning
   exit the "adverse" term is negative ("adverse=-$0.11"), which reads as a loss
   on a gain. Only the signed move toward the held side is printed now, with a
   direction word.
2. With 0 measured counterfactual rows the dashboard printed
   "hold $0.00 (delta $0.00)" beside a realized loss. That reads as "holding
   would have broken even" when the hold side is simply UNMEASURED.
"""
import time

from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.dashboard import generate_dashboard
from savehumanity.exits import evaluate_exit


def test_favourable_exit_reports_signed_move_not_negative_adverse():
    cfg = Config()
    dec = evaluate_exit(cfg=cfg, entry_price=0.39, current_price=0.50, model_prob_now=0.10)
    assert dec["action"] == "EXIT" and dec["rule"] == "THESIS_INVALIDATED"
    assert dec["price_change_usd"] == 0.11 and dec["direction"] == "favourable"
    assert "move=+$0.11 favourable" in dec["reason"]
    assert "adverse=-" not in dec["reason"] and "gain=" not in dec["reason"]


def test_losing_exit_keeps_signed_move():
    dec = evaluate_exit(cfg=Config(), entry_price=0.50, current_price=0.20, model_prob_now=0.5)
    assert dec["rule"] == "HARD_STOP"
    assert dec["price_change_usd"] == -0.30 and dec["direction"] == "adverse"
    assert "move=-$0.30 adverse" in dec["reason"]
    # legacy fields preserved for stored rows / older consumers
    assert dec["adverse_usd"] == 0.30 and dec["gain_usd"] == -0.30


def test_unmeasured_hold_is_not_printed_as_zero(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute(
        "INSERT INTO trades(ticker,side,contracts,price_usd,units,strategy_id,category,league,"
        "status,outcome,exit_reason,pnl_usd,placed_at) VALUES('KX1','yes',25,0.50,0.25,'S','NBA',"
        "'NBA','closed','loss','HARD_STOP: test',-1.25,?)", (time.time(),))
    conn.commit()
    written = generate_dashboard(conn, Config(), tmp_path / "docs")
    html = (tmp_path / "docs" / written["trades.html"]).read_text() if isinstance(written, dict) \
        else ""
    if not html:
        html = (tmp_path / "docs" / "trades.html").read_text()
    assert "Hold side not yet measurable" in html
    assert "delta $0.00" not in html, "an unmeasured hold must never print as a $0.00 comparison"


def test_stored_legacy_reason_is_normalised_for_display_only():
    from savehumanity.reports import pretty_exit_reason
    legacy = ("THESIS_INVALIDATED: model EV at current price is negative; simulation no longer "
              "supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 "
              "EV_now=$-0.418)")
    shown = pretty_exit_reason(legacy)
    assert "move=+$0.11 favourable" in shown
    assert "adverse=$-" not in shown and "gain=" not in shown
    # the stored string is untouched; only the display copy changes
    assert "adverse=$-0.11" in legacy
    # idempotent, and new-format strings pass through unchanged
    assert pretty_exit_reason(shown) == shown
    new = "HARD_STOP: x (entry=$0.50 now=$0.20 move=-$0.30 adverse EV_now=$0.289)"
    assert pretty_exit_reason(new) == new
