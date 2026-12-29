import json
from datetime import datetime, timedelta, timezone

import pytest

from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.pipeline import run_pipeline
from savehumanity.price_tracker import record_tick
from savehumanity.sports_data import record_ingestion
from savehumanity.validation import MARKET_PROFILE_GATES
from savehumanity.prospective_replay__sh5424acfa import (
    READ_URL, SPEC, capture, epoch, fetch_outcome, load_state, render, score, targets,
)


def test_failed_and_partial_polls_never_refresh_cached_prices(tmp_path):
    path = tmp_path / "test.db"
    artifact = tmp_path / "artifacts"
    future = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    row = {"ticker": "KXTEST-1", "yes_bid": 35, "yes_ask": 40, "close_time": future}

    def run(transport):
        return run_pipeline("collect", path, Config(), KalshiClient(transport=transport), artifact)

    assert run(MockKalshiTransport(markets={"KXTEST-1": row}))["price_ticks_recorded"] == 1
    changed = {**row, "ticker": "KXTEST-2", "yes_ask": 45}
    result = run(MockKalshiTransport(markets={"KXTEST-2": changed}))
    assert result["price_ticks_batch_rows"] == result["price_ticks_recorded"] == 1
    assert run(MockKalshiTransport(markets={"KXTEST-2": changed}))["price_ticks_deduped"] == 1
    result = run(lambda *_: (410, {}))
    assert result["errors"] and result["price_ticks_recorded"] == result["price_ticks_batch_rows"] == 0
    with connect(path) as conn:
        assert conn.execute("SELECT ticker FROM price_ticks ORDER BY id").fetchall()[0][0] == "KXTEST-1"
        assert conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0


def test_no_postclose_tick_and_no_cross_source_dedup(tmp_path):
    path = tmp_path / "test.db"
    old = {"ticker": "KXOLD", "yes_bid": 35, "yes_ask": 40, "close_time": "2020-01-01T00:00:00Z"}
    client = KalshiClient(transport=MockKalshiTransport(markets={"KXOLD": old}))
    result = run_pipeline("collect", path, Config(), client, tmp_path / "artifacts")
    assert result["price_ticks_skipped_no_preclose"] == 1
    assert result["price_ticks_recorded"] == 0
    with connect(path) as conn:
        record_tick(conn, "KXOLD", yes_bid=.30, yes_ask=.40, source="seed_synthetic", ts=1)
        data = record_tick(conn, "KXOLD", yes_bid=.30, yes_ask=.40, source="kalshi_demo", ts=2)
        assert not data.get("deduped")
        assert record_tick(conn, "KXOLD", yes_bid=.30, yes_ask=.40, source="kalshi_demo", ts=3)["deduped"]


GATES = MARKET_PROFILE_GATES


def test_capture_and_counterfactual_fee_roi(tmp_path):
    spec = json.loads(SPEC.read_text())
    t = epoch(spec["development_start"])
    close_time = datetime.fromtimestamp(t + 900, timezone.utc).isoformat()
    with connect(tmp_path / "case.db") as conn:
        conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,source) VALUES(?,?,?,?,?,?)",
                     ("g", "NBA", "2026-12-29", "A", "B", "kalshi_demo_event_ticker"))
        for ticker, side in (("KXGAME-B", "no"), ("KXGAME-A", "yes")):
            conn.execute("INSERT INTO markets(ticker,event_ticker,market_kind,close_time,source) VALUES(?,?,?,?,?)",
                         (ticker, "KXGAME", "moneyline", close_time, "kalshi_demo"))
            sid = conn.execute("INSERT INTO signals(ts,game_id,ticker,model_prob,side,decision) VALUES(?,?,?,?,?,?)",
                               (t + 5, "g", ticker, .80, side, "REJECT")).lastrowid
            conn.executemany("INSERT INTO validation_gates(signal_id,gate_name,passed) VALUES(?,?,?)",
                             [(sid, g, int(g != "risk_limits")) for g in GATES])
            record_tick(conn, ticker, yes_bid=.40, yes_ask=.50, ts=t + 7)
        state = load_state(tmp_path / "none.json", "test")
        assert capture(conn, state, spec, t + 10) == {"missing_pre_signal_book": 2}
        record_tick(conn, "KXGAME-B", yes_bid=.40, yes_ask=.50, ts=t + 3)
        record_tick(conn, "KXGAME-A", yes_bid=.40, yes_ask=.50, ts=t + 3)
        # Change-point timestamps without a matching poll receipt cannot be used.
        assert capture(conn, state, spec, t + 10) == {"missing_pre_signal_book": 2}
        record_ingestion(conn, "kalshi_demo", READ_URL, b"{}", "kalshi_demo_markets", 2,
                         retrieved_at=t + 3)
        assert capture(conn, state, spec, t + 10) == {"captured": 1, "event_already_captured": 1}
        assert state["predictions"]["KXGAME"]["ticker"] == "KXGAME-B"
        assert targets(conn, state, t + 901)[0] == "KXGAME-B"
    picks = list(state["predictions"].values())
    outcome = {"result": "no", "close_epoch": t + 900, "settled_at": t + 1000, "retrieved_at": t + 1100}
    state["outcomes"]["KXGAME-B"] = outcome
    assert score(picks, state, spec, t + 1001)["scored"] == 0
    result = score(picks, state, spec, t + 1150)
    primary = next(v for v in result["variants"] if v["gates"] == 8 and v["net_ev_usd"] == .03)
    assert primary["net_pnl_usd"] == pytest.approx(1 - .60 - .0168)
    assert primary["net_roi_pct"] == pytest.approx(100 * .3832 / .6168)
    assert result["variants"][-1]["eligible"] == 0
    assert result["model"]["brier"] == pytest.approx(.04)
    assert result["market"]["brier"] == pytest.approx(.2025)
    outcome["close_epoch"] -= 200  # Earlier actual close than the listing is normal.
    assert score(picks, state, spec, t + 1150)["scored"] == 1
    outcome["close_epoch"] = t + 8  # Already closed at capture; cannot score.
    assert score(picks, state, spec, t + 1150)["scored"] == 0
    assert "Scoring withheld" in render(spec, state, "test", t + 1150, {}, {})


def test_exact_ticker_final_only_and_redirects_never_followed():
    class Response:
        status_code = 200
        content = b"wire-payload"
        m = {"ticker": "KXABC", "result": "yes", "status": "finalized",
             "close_time": "2026-12-28T01:00:00Z", "settlement_ts": "2026-12-28T01:10:00Z"}

        def json(self):
            return {"market": self.m}

    response = Response()

    def get(url, **kwargs):
        assert url == READ_URL + "KXABC"
        assert kwargs["allow_redirects"] is False
        return response

    now = epoch("2026-12-29T01:00:00Z")
    status, evidence = fetch_outcome(get, "KXABC", known_at=now)
    assert status == "ok" and evidence["source_url"] == READ_URL + "KXABC" and len(evidence["payload_sha256"]) == 64
    response.m["ticker"] = "KXDIFFERENT"
    assert fetch_outcome(get, "KXABC", known_at=now) == ("ticker_mismatch", None)
    response.status_code = 302
    assert fetch_outcome(get, "KXABC", known_at=now) == ("http_302", None)
    with pytest.raises(ValueError):
        fetch_outcome(get, "../../portfolio/orders")


def test_frozen_protocol_change_refused(tmp_path):
    path = tmp_path / "state.json"
    path.write_text(json.dumps({"spec_sha256": "other"}))
    with pytest.raises(ValueError, match="Frozen"):
        load_state(path, "current")


def test_unchanged_snapshot_is_eligible_without_new_change_point(tmp_path):
    from savehumanity.prospective_replay__sh5424acfa import point_in_time_book

    with connect(tmp_path / "snapshot.db") as conn:
        conn.execute("INSERT INTO markets(ticker,source,retrieved_at,yes_bid,yes_ask) VALUES(?,?,?,?,?)",
                     ("KXGAME-B", "kalshi_demo", 50, .45, .46))
        record_ingestion(conn, "kalshi_demo", READ_URL, b"{}", "kalshi_demo_markets", 1, retrieved_at=50)
        assert conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0] == 0
        assert point_in_time_book(conn, "KXGAME-B", 49, 30) is None
        assert point_in_time_book(conn, "KXGAME-B", 85, 30) is None
        obs = point_in_time_book(conn, "KXGAME-B", 55, 30)
        assert obs["ts"] == 50 and obs["id"] is None and len(obs["payload_sha256"]) == 64


def test_live_exit_never_closes_locally_or_sells_on_a_cached_quote(tmp_path):
    from savehumanity.exits import apply_exit, evaluate_open_exits

    future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)
    with connect(tmp_path / "exit.db") as conn:
        conn.execute("""INSERT INTO markets(ticker,source,retrieved_at,yes_bid,yes_ask,close_time)
                      VALUES('KXEXIT','kalshi_demo',50,.21,.22,?)""", (future,))
        trade_id = conn.execute("""INSERT INTO trades(ticker,status,side,contracts,price_usd,source)
                                   VALUES('KXEXIT','executed','yes',2,.55,'kalshi_demo')""").lastrowid
        assert apply_exit(conn, {"id": trade_id}, {"rule": "STOP_LOSS"},
                          current_held_price=.21, mode="live") is None
        assert evaluate_open_exits(conn, Config(), mode="live", client=client, market_batch_ts=60) == []
        assert all(m != "POST" for m, *_ in transport.calls)
        assert conn.execute("SELECT status,pnl_usd FROM trades").fetchone()[:] == ("executed", None)
