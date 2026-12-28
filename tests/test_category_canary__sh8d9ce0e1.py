"""Offline tests for the D1 eligibility canary (session arena/8d9ce0e1).

No network. A fake client records every call so the tests can prove what would and would not be sent.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from savehumanity import category_canary__sh8d9ce0e1 as canary
from savehumanity.kalshi_client import GeoRestrictedError, KalshiError

from datetime import datetime, timezone
NOW = datetime(2026, 12, 28, 6, 0, 0, tzinfo=timezone.utc).timestamp()  # fixed clock
CLOSE_FAR = "2026-12-29T18:00:00Z"   # well beyond the 2h lead
CLOSE_NEAR = "2026-12-28T07:00:00Z"  # 1h after NOW: inside the 2h lead


def _mk(ticker, bid, ask, close=CLOSE_FAR, status="active", **kw):
    m = {"ticker": ticker, "status": status, "yes_bid_dollars": bid, "yes_ask_dollars": ask,
         "close_time": close, "title": "t"}
    m.update(kw)
    return m


class FakeClient:
    def __init__(self, markets=None, resting=None, place_exc=None, cancel_reduced="1.00",
                 order_id="ord-1", exch=None):
        self.base_url = "https://demo-api.kalshi.co/trade-api/v2"
        self.markets = markets if markets is not None else []
        self.resting = resting or []
        self.place_exc = place_exc
        self.cancel_reduced = cancel_reduced
        self.order_id = order_id
        self.exch = exch or {"trading_active": True, "exchange_active": True}
        self.placed = []
        self.cancels = []

    def request(self, method, path, body=None, signed=True):
        if method == "GET" and path == "/exchange/status":
            return dict(self.exch)
        if method == "DELETE":
            self.cancels.append(path)
            return {"order_id": self.order_id, "reduced_by": self.cancel_reduced}
        raise AssertionError(f"unexpected request {method} {path}")

    def get_orders(self, *, status="resting"):
        return {"orders": list(self.resting)}

    def get_markets(self, **kw):
        return {"markets": list(self.markets)}

    def place_order(self, **kw):
        self.placed.append(kw)
        if self.place_exc:
            raise self.place_exc
        return {"order": {"order_id": self.order_id}}


@pytest.fixture
def paths(tmp_path):
    # Copy the real prereg + seal so the seal check runs on real bytes; ledger/evidence go to tmp.
    prereg_src = canary.PREREG_PATH.read_bytes()
    prereg = tmp_path / "prereg.json"
    prereg.write_bytes(prereg_src)
    seal = tmp_path / "seal.json"
    seal.write_text(canary.SEAL_PATH.read_text())
    return {"prereg_path": prereg, "seal_path": seal,
            "ledger_path": tmp_path / "ledger.jsonl", "evidence_path": tmp_path / "evidence.json"}


# ---- prereg seal -----------------------------------------------------------
def test_real_prereg_matches_seal():
    info = canary.verify_prereg_seal()
    assert info["strategy_id"] == canary.STRATEGY_ID
    seal = json.loads(canary.SEAL_PATH.read_text())
    assert seal["sha256"] == info["prereg_sha256"]


def test_tampered_prereg_is_refused(paths):
    paths["prereg_path"].write_text(paths["prereg_path"].read_text() + " ")
    with pytest.raises(canary.CanaryRefused, match="hash mismatch"):
        canary.verify_prereg_seal(paths["prereg_path"], paths["seal_path"])


def test_run_refused_on_tampered_prereg_sends_nothing(paths):
    paths["prereg_path"].write_text("{}")
    c = FakeClient(markets=[_mk("KXINXU-A", "0.40", "0.42")])
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "refused"
    assert c.placed == [] and c.cancels == []


# ---- selection -------------------------------------------------------------
def test_selection_picks_narrowest_spread_in_allowed_series():
    ms = [
        _mk("KXINXU-WIDE", "0.30", "0.40"),                      # spread too wide
        _mk("KXFED-X", "0.40", "0.41"),                          # not allowed series
        _mk("KXINXU-B", "0.50", "0.52"),                         # spread 0.02
        _mk("KXINXU-A", "0.60", "0.61"),                         # spread 0.01 <- winner
        _mk("KXINXU-NEAR", "0.60", "0.61", close=CLOSE_NEAR),    # too close to close
        _mk("KXINXU-LOCK", "0.50", "0.50"),                      # locked, not two-sided
        _mk("KXINXU-CLOSED", "0.60", "0.61", status="closed"),   # not open
    ]
    sel = canary.select_market(ms, NOW)
    assert sel["ticker"] == "KXINXU-A"
    assert sel["yes_bid_dollars"] == "0.60"
    assert sel["candidates_considered"] == 2


def test_selection_none_when_nothing_qualifies():
    assert canary.select_market([_mk("KXFED-1", "0.4", "0.41")], NOW) is None


def test_selection_tie_break_is_deterministic():
    ms = [_mk("KXINXU-Z", "0.40", "0.41", close="2026-12-29T20:00:00Z"),
          _mk("KXINXU-Y", "0.40", "0.41", close="2026-12-29T19:00:00Z")]
    assert canary.select_market(ms, NOW)["ticker"] == "KXINXU-Y"  # earlier close wins


# ---- ledger ----------------------------------------------------------------
def test_ledger_chain_roundtrip_and_tamper_detection(tmp_path):
    p = tmp_path / "l.jsonl"
    canary.append_event("a", {"x": 1}, p)
    canary.append_event("b", {"x": 2}, p)
    assert [r["event"] for r in canary.read_ledger(p)] == ["a", "b"]
    lines = p.read_text().splitlines()
    row = json.loads(lines[0]); row["data"]["x"] = 99
    p.write_text(json.dumps(row) + "\n" + lines[1] + "\n")
    with pytest.raises(canary.CanaryRefused):
        canary.read_ledger(p)


def test_unknown_attempt_blocks_later_runs():
    rows = [{"event": "order_attempt", "data": {"attempt_id": "x1"}}]
    with pytest.raises(canary.CanaryRefused, match="unknown state"):
        canary.check_ledger_allows_run(rows)
    rows.append({"event": "order_result", "data": {"attempt_id": "x1", "accepted": False}})
    canary.check_ledger_allows_run(rows)  # resolved attempt no longer blocks


def test_accepted_canary_is_one_shot():
    rows = [{"event": "order_attempt", "data": {"attempt_id": "x1"}},
            {"event": "order_result", "data": {"attempt_id": "x1", "accepted": True}}]
    with pytest.raises(canary.CanaryRefused, match="exhausted"):
        canary.check_ledger_allows_run(rows)


def test_client_order_id_is_deterministic_and_prefixed():
    a = canary.client_order_id_for("KXINXU-A", "2026-12-28")
    assert a == canary.client_order_id_for("KXINXU-A", "2026-12-28")
    assert a.startswith("sh8d9ce0e1-canary-") and len(a) == len("sh8d9ce0e1-canary-") + 12


# ---- run paths -------------------------------------------------------------
OPEN_MARKETS = [_mk("KXINXU-A", "0.60", "0.61")]


def test_dry_run_sends_no_order(paths):
    c = FakeClient(markets=OPEN_MARKETS)
    rec = canary.run(c, mode="dry-run", now_s=NOW, **paths)
    assert rec["status"] == "dry_run_ok"
    assert c.placed == [] and c.cancels == []
    assert rec["order_plan"]["yes_price_dollars"] == "0.60"
    assert rec["order_plan"]["count"] == 1


def test_live_pass_places_once_then_cancels_by_ticker(paths):
    c = FakeClient(markets=OPEN_MARKETS)
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "pass"
    assert len(c.placed) == 1
    assert c.placed[0]["ticker"] == "KXINXU-A" and c.placed[0]["count"] == 1
    assert c.placed[0]["yes_price_dollars"] == Decimal("0.60")
    assert c.cancels == ["/portfolio/events/orders/ord-1?market_ticker=KXINXU-A"]
    events = [r["event"] for r in canary.read_ledger(paths["ledger_path"])]
    assert events == ["order_attempt", "order_result", "cancel_result"]


def test_second_live_run_is_refused_after_acceptance(paths):
    canary.run(FakeClient(markets=OPEN_MARKETS), mode="live", now_s=NOW, **paths)
    c2 = FakeClient(markets=OPEN_MARKETS)
    rec = canary.run(c2, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "refused"
    assert c2.placed == []


def test_geo_403_is_recorded_not_retried(paths):
    c = FakeClient(markets=OPEN_MARKETS, place_exc=GeoRestrictedError("HTTP 403 (geo-restricted)"))
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "rejected_geo"
    assert len(c.placed) == 1 and c.cancels == []
    events = [r["event"] for r in canary.read_ledger(paths["ledger_path"])]
    assert events == ["order_attempt", "order_result_geo_rejected"]


def test_create_error_is_not_retried(paths):
    c = FakeClient(markets=OPEN_MARKETS, place_exc=KalshiError("HTTP 500"))
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "error"
    assert len(c.placed) == 1


def test_existing_resting_order_on_ticker_refuses(paths):
    c = FakeClient(markets=OPEN_MARKETS, resting=[{"ticker": "KXINXU-A", "order_id": "z"}])
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "refused"
    assert c.placed == []


def test_unknown_prior_attempt_refuses_before_any_call(paths):
    canary.append_event("order_attempt", {"attempt_id": "orphan"}, paths["ledger_path"])
    c = FakeClient(markets=OPEN_MARKETS)
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "refused" and "unknown state" in rec["note"]
    assert c.placed == [] and c.cancels == []


def test_no_eligible_market_sends_nothing(paths):
    c = FakeClient(markets=[_mk("KXFED-1", "0.4", "0.41")])
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "no_eligible_market"
    assert c.placed == []


def test_cancel_without_reduced_by_is_inconclusive(paths):
    c = FakeClient(markets=OPEN_MARKETS, cancel_reduced="0.00")
    rec = canary.run(c, mode="live", now_s=NOW, **paths)
    assert rec["status"] == "inconclusive"


# ---- safety guards in the module source ------------------------------------
def test_module_has_no_sports_or_other_series_in_allow_list():
    assert canary.ALLOWED_SERIES == ("KXINXU",)


def test_module_never_references_production_host():
    src = Path(canary.__file__).read_text()
    assert "api.elections.kalshi.com" not in src
    assert "api.kalshi.com" not in src
