"""Regression tests for cross-league identity and fail-closed settlement.

Session arena/24f09b77 (issue #312).  All fixtures are synthetic and all
ledgers are temporary; these tests perform no network calls and no orders.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import core_config_sh2f3f3f38fcdcc938f as C
import core_engine_sh2869bdc8f33819f97 as ENG
import core_sports_data_sh2affa59498d889357 as SPORTS


def _event(league="NFL", event_id="E-NFL-1", home="DEN", away="BUF",
           date="2026-12-27T21:25:00Z", status="STATUS_FINAL",
           home_score="24", away_score="20", home_lines=None, away_lines=None,
           home_winner=True, away_winner=False):
    return {
        "event_id": event_id,
        "league": league,
        "date": date,
        "status": status,
        "home": {
            "abbr": home,
            "displayName": f"{home} Home",
            "score": home_score,
            "linescores": [float(home_score)] if home_lines is None else home_lines,
            "winner": home_winner,
        },
        "away": {
            "abbr": away,
            "displayName": f"{away} Away",
            "score": away_score,
            "linescores": [float(away_score)] if away_lines is None else away_lines,
            "winner": away_winner,
        },
    }


def _result(event):
    return {
        "event_id": event["event_id"],
        "league": event["league"],
        "date": event["date"],
        "status": event["status"],
        "home": event["home"]["abbr"],
        "away": event["away"]["abbr"],
        "home_score": event["home"]["score"],
        "away_score": event["away"]["score"],
        "home_quarters": event["home"]["linescores"],
        "away_quarters": event["away"]["linescores"],
        "home_winner": event["home"].get("winner"),
        "away_winner": event["away"].get("winner"),
        "source": "ESPN public scoreboard",
        "source_tier": "Tier-B",
    }


def _engine(tmp_path, monkeypatch):
    monkeypatch.setattr(ENG, "LEDGER_PATH", str(tmp_path / "ledger.jsonl"))
    return ENG.Engine(dry_run=True)


def _trade_payload(event, cid="cid-1"):
    from core_identity_sh24f09b77 import LEAGUE_SERIES
    series = LEAGUE_SERIES[event["league"]]
    date_code = datetime.fromisoformat(event["date"].replace("Z", "+00:00")).strftime("%y%b%d").upper()
    event_ticker = (f"{series}-{date_code}{event['away']['abbr'].upper()}"
                    f"{event['home']['abbr'].upper()}")
    return {
        "event": f"{event['away']['abbr']} @ {event['home']['abbr']}",
        "event_type": event["league"],
        "event_id": event["event_id"],
        "league": event["league"],
        "event_date": event["date"],
        "home": event["home"]["abbr"],
        "away": event["away"]["abbr"],
        "side": "yes_home",
        "ticker": event_ticker + "-" + event["home"]["abbr"].upper(),
        "market_event_ticker": event_ticker,
        "market_series_ticker": series,
        "client_order_id": cid,
        "entry_price_usd": 0.40,
        "p_model": 0.60,
        "p_market": 0.40,
        "status": "placed",
    }


def test_results_feed_preserves_each_events_league():
    events = [_event(), _event(league="NBA", event_id="E-NBA-1", home="BOS", away="NYK")]
    rows = SPORTS.fetch_results_feed(None, events)
    assert [r["league"] for r in rows] == ["NFL", "NBA"]
    assert [r["event_id"] for r in rows] == ["E-NFL-1", "E-NBA-1"]
    assert all(r["status"] == "STATUS_FINAL" for r in rows)
    assert all(r["source_tier"] == "Tier-B" for r in rows)


def test_results_feed_rejects_expected_league_mismatch():
    with pytest.raises(ValueError, match="league"):
        SPORTS.fetch_results_feed("NBA", [_event(league="NFL")])


def test_collect_sports_scopes_results_and_diffs_by_league(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    nba = _event(league="NBA", event_id="E-NBA-1", home="DEN", away="BOS")
    nfl = _event(league="NFL", event_id="E-NFL-1", home="DEN", away="BUF")
    monkeypatch.setattr(C, "LEAGUES", {"NBA": ("basketball", "nba"), "NFL": ("football", "nfl")})
    monkeypatch.setattr(SPORTS, "fetch_scoreboard", lambda league: ([nba if league == "NBA" else nfl], {"source_url": league, "ok": True}))
    monkeypatch.setattr(SPORTS, "fetch_standings_diff", lambda league: (
        {"DEN": {"diff_per_game": 1.0 if league == "NBA" else 9.0, "win_pct": 0.5, "games_played": 10}},
        {"source_url": league, "ok": True},
    ))

    events, diffs = engine.collect_sports()

    assert {e["event_id"] for e in events} == {"E-NBA-1", "E-NFL-1"}
    assert diffs["NBA"]["DEN"]["diff_per_game"] == 1.0
    assert diffs["NFL"]["DEN"]["diff_per_game"] == 9.0
    assert {r["league"] for r in engine.state["results_feed"]} == {"NBA", "NFL"}
    assert engine.state["team_diffs"] == diffs


def test_rest_features_and_team_history_are_league_scoped(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    prior_nba = _event(league="NBA", event_id="OLD-NBA", home="DEN", away="BOS", date="2026-12-26T00:00:00Z")
    prior_nfl = _event(league="NFL", event_id="OLD-NFL", home="DEN", away="BUF", date="2026-12-20T00:00:00Z")
    current = _event(league="NFL", event_id="NEW-NFL", home="DEN", away="BUF", date="2026-12-27T00:00:00Z", status="STATUS_SCHEDULED")
    events = [prior_nba, prior_nfl, current]

    rest = SPORTS.rest_features(events, "DEN", current["date"], league="NFL")
    assert rest["rest_days"] == 7

    engine.state["results_feed"] = [_result(prior_nba), _result(prior_nfl)]
    history = engine._team_history("DEN", "NFL")
    assert len(history) == 1
    assert history[0]["event_id"] == "OLD-NFL"


def test_measured_home_win_rate_uses_only_the_same_league():
    from core_identity_sh24f09b77 import measured_home_win_rate
    events = [
        _event(league="NBA", event_id="N1", home_winner=True, away_winner=False),
        _event(league="NBA", event_id="N2", home_score="20", away_score="24",
               home_lines=[20], away_lines=[24], home_winner=False, away_winner=True),
        _event(league="NFL", event_id="F1", home_winner=True, away_winner=False),
        _event(league="NFL", event_id="F2", home_winner=True, away_winner=False),
        _event(league="NFL", event_id="F3", home_winner=True, away_winner=False),
    ]
    assert measured_home_win_rate(events, "NBA") == pytest.approx(0.5)
    assert measured_home_win_rate(events, "NFL") == pytest.approx(1.0)
    assert measured_home_win_rate(events, "NCAAF") is None


def _market(ticker, event_ticker, title, series="KXNBAGAME"):
    return {
        "ticker": ticker,
        "event_ticker": event_ticker,
        "series_ticker": series,
        "title": title,
        "yes_bid_dollars": "0.4000",
        "yes_ask_dollars": "0.4200",
    }


def test_market_match_selects_only_verified_home_moneyline():
    from core_identity_sh24f09b77 import find_home_market
    event = _event(league="NBA", event_id="ESPN-1", home="OKC", away="MIL", date="2026-12-29T02:00:00Z", status="STATUS_SCHEDULED")
    event_ticker = "KXNBAGAME-26DEC29MILOKC"
    away = _market(event_ticker + "-MIL", event_ticker, "Milwaukee wins")
    home = _market(event_ticker + "-OKC", event_ticker, "Oklahoma City wins")

    matched = find_home_market(event, [away, home])
    assert matched["market"] is home
    assert matched["yes_side"] == "home"
    assert matched["reason"] == "ok"


def test_market_match_fails_closed_on_wrong_league_date_side_or_ambiguity():
    from core_identity_sh24f09b77 import find_home_market
    event = _event(league="NBA", event_id="ESPN-1", home="OKC", away="MIL", date="2026-12-29T02:00:00Z", status="STATUS_SCHEDULED")
    event_ticker = "KXNBAGAME-26DEC29MILOKC"
    home = _market(event_ticker + "-OKC", event_ticker, "Oklahoma City wins")

    wrong_league = _market("KXNFLGAME-26DEC29MILOKC-OKC", "KXNFLGAME-26DEC29MILOKC", "Oklahoma City wins", "KXNFLGAME")
    assert find_home_market(event, [wrong_league])["market"] is None
    wrong_date = _market("KXNBAGAME-26DEC28MILOKC-OKC", "KXNBAGAME-26DEC28MILOKC", "Oklahoma City wins")
    assert find_home_market(event, [wrong_date])["market"] is None
    prop = _market(event_ticker + "-OKC", event_ticker, "Oklahoma City total points over 220.5")
    assert find_home_market(event, [prop])["market"] is None
    other_home = _market(event_ticker + "-OKC-2", event_ticker, "Oklahoma City wins")
    assert find_home_market(event, [other_home])["market"] is None
    # Repeated valid home records are ambiguous even when their ticker matches.
    duplicate = dict(home)
    ambiguous = find_home_market(event, [home, duplicate])
    assert ambiguous["market"] is None
    assert ambiguous["reason"] == "ambiguous_home_market"


def test_final_validation_uses_numeric_scores_and_checks_linescores():
    from core_identity_sh24f09b77 import validate_final_result
    event = _event(home_score="100", away_score="99", home_lines=[100], away_lines=[99])
    valid = validate_final_result(_result(event))
    assert valid["ok"] is True
    assert valid["winner"] == "home"

    bad = _result(event)
    bad["home_quarters"] = [99]
    invalid = validate_final_result(bad)
    assert invalid["ok"] is False
    assert invalid["linescore_status"] == "mismatch"

    tie_event = _event(home_score="20", away_score="20", home_lines=[20], away_lines=[20], home_winner=False, away_winner=False)
    tie = validate_final_result(_result(tie_event))
    assert tie["ok"] is True
    assert tie["winner"] == "tie"


def test_settlement_matches_exact_event_and_is_idempotent(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    nfl = _event(league="NFL", event_id="E-NFL-1", home="DEN", away="BUF")
    nba = _event(league="NBA", event_id="E-NBA-1", home="DEN", away="BUF", home_score="99", away_score="100", home_winner=False, away_winner=True)
    engine.state["results_feed"] = [_result(nba), _result(nfl)]
    payload = _trade_payload(nfl)
    engine.ledger.append("trade", payload)
    engine.state["trades"] = [dict(payload)]

    engine.settle()
    engine.settle()

    settlements = engine.ledger.entries("settlement")
    assert len(settlements) == 1
    body = settlements[0]["payload"]
    assert body["event_id"] == "E-NFL-1"
    assert body["league"] == "NFL"
    assert body["outcome_yes"] == 1
    assert body["client_order_id"] == "cid-1"
    assert engine.state["trades"][0]["status"] == "settled"
    assert engine.ledger.verify()[0] is True


def test_settlement_refuses_legacy_ambiguous_tie_and_bad_linescore(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    final = _event()
    engine.state["results_feed"] = [_result(final)]

    legacy = _trade_payload(final, "cid-legacy")
    del legacy["event_id"]
    engine.ledger.append("trade", legacy)

    tie_event = _event(event_id="E-TIE", home_score="20", away_score="20", home_lines=[20], away_lines=[20], home_winner=False, away_winner=False)
    engine.state["results_feed"].append(_result(tie_event))
    engine.ledger.append("trade", _trade_payload(tie_event, "cid-tie"))

    bad_event = _event(event_id="E-BAD")
    bad_result = _result(bad_event)
    bad_result["away_quarters"] = [19]
    engine.state["results_feed"].append(bad_result)
    engine.ledger.append("trade", _trade_payload(bad_event, "cid-bad"))

    engine.settle()
    engine.settle()

    assert engine.ledger.entries("settlement") == []
    skips = engine.ledger.entries("settlement_skipped")
    assert len(skips) == 3
    reasons = {s["payload"]["reason"] for s in skips}
    assert "incomplete_trade_identity" in reasons
    assert "tie_requires_market_rules" in reasons
    assert any(reason.startswith("invalid_final") for reason in reasons)
    assert engine.ledger.verify()[0] is True


def test_snapshot_correction_never_mutates_source(tmp_path):
    from core_identity_sh24f09b77 import build_results_feed
    source = {"sports_events": [_event(), _event(league="NCAAF", event_id="E-NCAAF-1", home="UK", away="UGA")]}
    before = json.dumps(source, sort_keys=True)
    rows = build_results_feed(source["sports_events"])
    assert [r["league"] for r in rows] == ["NFL", "NCAAF"]
    assert json.dumps(source, sort_keys=True) == before


def _book(**changes):
    market = {
        "ticker": "KXNBAGAME-26DEC29MILOKC-OKC",
        "status": "active",
        "close_time": "2026-12-29T02:00:00Z",
        "yes_bid_dollars": "0.4000",
        "yes_ask_dollars": "0.4200",
    }
    market.update(changes)
    return market


def test_yes_book_uses_ask_and_supports_dollars_or_cents():
    from core_identity_sh24f09b77 import verify_yes_book
    now = datetime(2026, 12, 29, tzinfo=timezone.utc)
    dollars = verify_yes_book(_book(), now=now)
    assert dollars["ok"] is True
    assert dollars["price_usd"] == pytest.approx(0.42)
    assert dollars["bid_usd"] == pytest.approx(0.40)
    assert dollars["spread_usd"] == pytest.approx(0.02)

    cents = _book(yes_bid_dollars=None, yes_ask_dollars=None, yes_bid=40, yes_ask=42)
    assert verify_yes_book(cents, now=now)["price_usd"] == pytest.approx(0.42)
    both = _book(yes_bid=40, yes_ask=42)
    assert verify_yes_book(both, now=now)["ok"] is True


@pytest.mark.parametrize("changes,reason", [
    ({"yes_ask_dollars": None}, "one_sided_or_missing_book"),
    ({"yes_bid_dollars": None}, "one_sided_or_missing_book"),
    ({"yes_bid_dollars": "0.4300"}, "invalid_or_crossed_book"),
    ({"status": "closed"}, "market_not_open"),
    ({"status": "expired"}, "market_not_open"),
    ({"close_time": "2026-12-28T02:00:00Z"}, "market_closed_or_expired"),
    ({"close_time": None}, "missing_close_time"),
    ({"yes_bid": 41, "yes_ask": 42}, "inconsistent_price_representations"),
    ({"yes_bid_dollars": "NaN"}, "one_sided_or_missing_book"),
    ({"yes_bid": 40}, "one_sided_or_missing_book"),
])
def test_yes_book_fails_closed(changes, reason):
    from core_identity_sh24f09b77 import verify_yes_book
    result = verify_yes_book(_book(**changes),
                             now=datetime(2026, 12, 29, tzinfo=timezone.utc))
    assert result["ok"] is False
    assert result["reason"] == reason
    assert result["price_usd"] is None


def test_numeric_score_order_not_lexicographic():
    from core_identity_sh24f09b77 import match_final_for_trade
    event = _event(home_score="100", away_score="99", home_lines=[100], away_lines=[99])
    matched = match_final_for_trade(_trade_payload(event), [_result(event)])
    assert matched["ok"] is True
    assert matched["validation"]["winner"] == "home"


def test_settlement_refuses_wrong_market_leg(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    event = _event()
    payload = _trade_payload(event)
    payload["ticker"] = payload["market_event_ticker"] + "-" + event["away"]["abbr"]
    engine.state["results_feed"] = [_result(event)]
    engine.ledger.append("trade", payload)
    engine.settle()
    engine.settle()
    assert engine.ledger.entries("settlement") == []
    skips = engine.ledger.entries("settlement_skipped")
    assert len(skips) == 1
    assert skips[0]["payload"]["reason"] == "market_yes_side_mismatch"


def test_settlement_refuses_missing_linescores(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    event = _event()
    result = _result(event)
    result["home_quarters"] = []
    result["away_quarters"] = []
    engine.state["results_feed"] = [result]
    engine.ledger.append("trade", _trade_payload(event))
    engine.settle()
    assert engine.ledger.entries("settlement") == []
    skip = engine.ledger.entries("settlement_skipped")[0]["payload"]
    assert skip["reason"].startswith("invalid_final")
    assert "linescores" in skip["reason"]


def test_fractional_or_nonnumeric_scores_are_invalid():
    from core_identity_sh24f09b77 import validate_final_result
    for value in ("20.5", "not-a-score", float("nan"), True):
        event = _event(home_score=value, home_lines=[20])
        result = validate_final_result(_result(event))
        assert result["ok"] is False
        assert "invalid home_score" in result["errors"]


def test_duplicate_trade_identity_is_not_settled(tmp_path, monkeypatch):
    engine = _engine(tmp_path, monkeypatch)
    event = _event()
    engine.state["results_feed"] = [_result(event)]
    engine.ledger.append("trade", _trade_payload(event, "duplicate-cid"))
    engine.ledger.append("trade", _trade_payload(event, "duplicate-cid"))
    engine.settle()
    engine.settle()
    assert engine.ledger.entries("settlement") == []
    skips = engine.ledger.entries("settlement_skipped")
    assert len(skips) == 2
    assert {s["payload"]["reason"] for s in skips} == {"duplicate_trade_identity"}


def test_engine_order_metadata_uses_ask_and_settles_exact_event(tmp_path, monkeypatch):
    """Fake-client integration only: no network, credentials, or real orders."""
    import core_sizing_sh234d94aa92fd56538 as SIZING

    class FakeClient:
        def __init__(self):
            self.calls = []

        def place_order(self, *args, **kwargs):
            self.calls.append((args, kwargs))
            return {"order_id": "fake-demo-order"}

    event = _event(league="NBA", event_id="E-INTEGRATION", home="OKC", away="MIL",
                   date="2099-01-01T02:00:00Z", status="STATUS_SCHEDULED")
    event_ticker = "KXNBAGAME-99JAN01MILOKC"
    market = _market(event_ticker + "-OKC", event_ticker, "Oklahoma City wins")
    market.update({"status": "active", "close_time": "2099-01-01T02:00:00Z"})
    engine = _engine(tmp_path, monkeypatch)
    engine.dry_run = False
    engine.state.update({
        "sports_events": [event], "results_feed": [], "data_age_hours": 0.05,
        "sources": ["synthetic-test"], "injury_report_ok": True,
    })
    diffs = {"NBA": {
        "OKC": {"diff_per_game": 5.0, "win_pct": 0.6, "pts_per_game": 110.0},
        "MIL": {"diff_per_game": 2.0, "win_pct": 0.55, "pts_per_game": 108.0},
    }}
    client = FakeClient()
    monkeypatch.setattr(C, "trading_enabled", lambda: True)
    monkeypatch.setattr(ENG.GATES, "evaluate", lambda signal: [])
    monkeypatch.setattr(ENG.GATES, "decide", lambda gates: {
        "trade_allowed": True, "reasoning": "metadata integration fixture"})
    monkeypatch.setattr(SIZING, "size_trade", lambda *args: {"contracts": 1, "units": 1.0})
    monkeypatch.setattr(SIZING, "client_order_id", lambda *args: "cid-integration")

    trade = engine.evaluate_game(event, diffs, [market], client)

    assert trade["status"] == "placed"
    assert len(client.calls) == 1
    assert client.calls[0][1]["yes_price_cents"] == 42  # ask, never the 40-cent bid
    stored = engine.ledger.entries("trade")
    assert len(stored) == 1
    payload = stored[0]["payload"]
    assert payload["event_id"] == "E-INTEGRATION"
    assert payload["league"] == "NBA"
    assert payload["side"] == "yes_home"
    assert payload["entry_price_usd"] == pytest.approx(0.42)
    assert payload["market_event_ticker"] == event_ticker

    final = dict(event, status="STATUS_FINAL")
    engine.state["results_feed"] = [_result(final)]
    engine.settle()
    engine.settle()
    settlements = engine.ledger.entries("settlement")
    assert len(settlements) == 1
    assert settlements[0]["payload"]["outcome_yes"] == 1
    assert settlements[0]["payload"]["ticker"] == event_ticker + "-OKC"
    assert engine.state["trades"][0]["status"] == "settled"
    assert engine.ledger.verify()[0] is True


class LeagueIdentityWorkflowTests(unittest.TestCase):
    """unittest-discoverable smoke tests for .github/workflows/cycle.yml."""

    def test_mixed_league_results_and_book(self):
        from core_identity_sh24f09b77 import verify_yes_book
        rows = SPORTS.fetch_results_feed(None, [
            _event(), _event(league="NBA", event_id="E-NBA-1", home="BOS", away="NYK")])
        self.assertEqual([r["league"] for r in rows], ["NFL", "NBA"])
        book = verify_yes_book(
            _book(), now=datetime(2026, 12, 29, tzinfo=timezone.utc))
        self.assertTrue(book["ok"])
        self.assertAlmostEqual(book["price_usd"], 0.42)

    def test_exact_settlement_is_idempotent_under_unittest(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(ENG, "LEDGER_PATH", str(Path(tmp) / "ledger.jsonl")):
                engine = ENG.Engine(dry_run=True)
                event = _event()
                payload = _trade_payload(event)
                engine.ledger.append("trade", payload)
                engine.state["results_feed"] = [_result(event)]
                engine.state["trades"] = [dict(payload)]
                engine.settle()
                engine.settle()
                settlements = engine.ledger.entries("settlement")
                self.assertEqual(len(settlements), 1)
                self.assertEqual(settlements[0]["payload"]["event_id"], event["event_id"])
                self.assertTrue(engine.ledger.verify()[0])
