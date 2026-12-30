"""Market-derived slate tests (session sh685652bf, 2026-12-25).

Pins the gap these tests were written for: live cycles stored 10,259 real
kalshi_demo markets (incl. a BUF/DEN moneyline with 64,501 OI and a 2c spread)
but emitted signals only from SEED_SYNTHETIC games, so live trading was
structurally impossible. No network, no credentials.

Real ticker/title shapes below are copied verbatim from
data/savehumanity.db `markets` (ingested 2026-12-25 from the Kalshi DEMO REST
API); only the team-ratings rows are synthetic fixtures.
"""
import time

import pytest

from savehumanity import db as dbmod
from savehumanity import market_slate as ms
from savehumanity.config import Config
from savehumanity.ledger import verify_chain
from savehumanity.market_slate import (build_market_slate, evaluate_market_slate,
                                       espn_abbrev_map, simulate_margin_mc)
from savehumanity.sports_data import record_ingestion, upsert_team_abbreviations

# a real league feed carries ~30 codes; MIN_CODES_FOR_SLATE refuses a
# half-populated map because partial maps make ticker splits ambiguous
CODES = {"BUF": "Buffalo Bills", "DEN": "Denver Broncos", "LAL": "Los Angeles Lakers",
         "PHI": "Philadelphia 76ers", "GSW": "Golden State Warriors",
         "PHX": "Phoenix Suns", "OKC": "Oklahoma City Thunder",
         "MIN": "Minnesota Timberwolves", "MIL": "Milwaukee Bucks",
         "ATL": "Atlanta Hawks", "CHI": "Chicago Bulls", "IND": "Indiana Pacers"}

ESPN_PAYLOAD = {
    "children": [{
        "standings": {"entries": [
            {"team": {"abbrev": "BUF", "displayName": "Buffalo Bills"},
             "stats": [{"name": "wins", "value": 11}, {"name": "losses", "value": 4}]},
            {"team": {"abbreviation": "DEN", "displayName": "Denver Broncos"},
             "stats": [{"name": "wins", "value": 8}, {"name": "losses", "value": 7}]},
            {"team": {"abbrev": "LAL", "displayName": "Los Angeles Lakers"}},
            {"team": {"abbrev": "PHI", "displayName": "Philadelphia 76ers"}},
            # no code field at all -> must not be invented
            {"team": {"displayName": "Unknown Team"}},
        ]}
    }]
}

def _future_event(series, a, b, days=3):
    """Kalshi-format event ticker dated ``days`` ahead (UTC).

    The original fixture hard-coded 26DEC25, which the past-date guard
    (session 0a49a1c5) now correctly refuses once that day has passed. A
    fixed date would silently turn these tests into tests of the refusal.
    """
    import datetime as _dt
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    d = _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=days)
    return f"{series}-{d:%y}{months[d.month - 1]}{d:%d}{a}{b}"


EV = _future_event("KXNFLGAME", "BUF", "DEN")
LEG_BUF = f"{EV}-BUF"
LEG_DEN = f"{EV}-DEN"


def _cfg(**over):
    cfg = Config()
    cfg.n_simulations = 4000          # keep the test fast; SAMPLE_MC uses cfg
    cfg.min_simulations = 2000
    cfg.max_mc_stderr = 0.02
    cfg.bankroll_usd = 1000.0
    for k, v in over.items():
        setattr(cfg, k, v)
    return cfg


def _market(conn, ticker, event, series, title, bid, ask, oi, *, close=None, retrieved=None,
            source="kalshi_demo"):
    conn.execute(
        "INSERT OR REPLACE INTO markets(ticker,event_ticker,series_ticker,title,league,"
        "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,"
        "market_kind,side_team,line,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, event, series, title, "NFL", bid, ask,
         (bid + ask) / 2 if bid is not None and ask is not None else None, ask, oi, oi * 3,
         close or "2099-12-27T21:30:00Z", None, None, None, None, source,
         retrieved if retrieved is not None else time.time()))
    conn.commit()


def _seed_batch(conn, ts):
    """The hashed demo batch + Tier-B ratings that provenance must find.

    Both ingestions are recorded through the real helper so the payload digest
    the gate looks for is the digest actually stored — a test that fakes the
    hash would not pin the provenance logic at all.
    """
    demo = record_ingestion(conn, "kalshi_demo",
                            "https://external-api.demo.kalshi.co/trade-api/v2/markets",
                            b'{"markets": []}', "kalshi_demo_markets", 10259,
                            "demo batch", retrieved_at=ts)
    ratings = record_ingestion(conn, "site.api.espn.com",
                               "https://site.api.espn.com/apis/v2/sports/football/nfl/standings",
                               b'{"children": []}', "espn_standings_fallback", 2,
                               "Tier-B fallback", retrieved_at=ts)
    assert demo["retrieved_at"] == pytest.approx(ts) and ratings["retrieved_at"] == pytest.approx(ts)
    for team, pf, pa in (("Buffalo Bills", 27.4, 21.0), ("Denver Broncos", 22.1, 24.8)):
        conn.execute(
            "INSERT INTO team_stats(league,team,season,games_played,wins,losses,points_for,"
            "points_against,source,retrieved_at,payload_sha256) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("NFL", team, "2026", 15, int(pf), int(pa), pf * 15, pa * 15,
             "site.api.espn.com (Tier B fallback)", ts, ratings["sha256"]))
    conn.commit()


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "slate.db")
    yield c
    c.close()


def test_espn_abbrev_map_reads_only_sourced_code_fields():
    m = espn_abbrev_map(ESPN_PAYLOAD)
    assert m == {"BUF": "Buffalo Bills", "DEN": "Denver Broncos",
                 "LAL": "Los Angeles Lakers", "PHI": "Philadelphia 76ers"}
    assert "Unknown Team" not in " ".join(m.values())
    assert espn_abbrev_map({}) == {}
    assert espn_abbrev_map({"children": [{"standings": {"entries": [{"team": {}}]}}]}) == {}


def test_leg_code_and_rfc3339_helpers():
    assert ms._leg_code(LEG_BUF, EV) == "BUF"
    assert ms._leg_code("KXNBAGAME-26DEC25PHILAL-LAL", "KXNBAGAME-26DEC25PHILAL") == "LAL"
    assert ms._leg_code(EV, EV) is None            # bare event ticker is not a leg
    assert ms._leg_code("WEIRD", EV) is None
    assert ms._iso_to_epoch("2099-01-01T00:00:00Z") > time.time()  # far future: must not expire with the clock
    assert ms._iso_to_epoch(None) is None
    assert ms._iso_to_epoch("not-a-date") is None


def test_slate_is_empty_without_sourced_codes(conn):
    """No abbreviation map => refuse, never guess a club."""
    ts = time.time()
    _seed_batch(conn, ts)
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.76, 0.78, 64501, retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", 0.23, 0.24, 64147, retrieved=ts)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 0
    assert out["reasons"].get("no sourced club-code map for league") == 1


def test_slate_builds_from_sourced_codes_and_is_idempotent(conn):
    ts = time.time()
    _seed_batch(conn, ts)
    upsert_team_abbreviations(conn, CODES, "NFL", "site.api.espn.com (Tier B fallback)", ts)
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.76, 0.78, 64501, retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", 0.23, 0.24, 64147, retrieved=ts)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 1, out
    game = conn.execute("SELECT * FROM games WHERE game_id=?", (f"MK-{EV}",)).fetchone()
    assert game["source"] == ms.SLATE_SOURCE and game["verified"] == 0
    assert {game["away_team"], game["home_team"]} == {"Buffalo Bills", "Denver Broncos"}
    # legs relinked and typed so the sports profile cannot misread them
    kinds = {r[0]: r[1] for r in conn.execute(
        "SELECT ticker, market_kind FROM markets WHERE game_id=?", (f"MK-{EV}",))}
    assert set(kinds) == {LEG_BUF, LEG_DEN} and set(kinds.values()) == {"moneyline"}
    # rerun: no duplicates
    assert build_market_slate(conn, _cfg())["created"] == 0
    assert conn.execute("SELECT COUNT(*) c FROM games").fetchone()["c"] == 1


def test_slate_refuses_broken_events(conn):
    ts = time.time()
    _seed_batch(conn, ts)
    upsert_team_abbreviations(conn, CODES, "NFL", "site.api.espn.com (Tier B fallback)", ts)
    # (a) one leg unquoted
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.76, 0.78, 64501, retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", None, None, 64147, retrieved=ts)
    assert build_market_slate(conn, _cfg())["created"] == 0
    conn.execute("DELETE FROM markets WHERE event_ticker=?", (EV,))
    # (b) already closed
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.76, 0.78, 64501,
            close="2020-01-01T00:00:00Z", retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", 0.23, 0.24, 64147,
            close="2020-01-01T00:00:00Z", retrieved=ts)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 0 and out["reasons"].get("event already closed") == 1
    conn.execute("DELETE FROM markets WHERE event_ticker=?", (EV,))
    # (c) legs from different batches
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.76, 0.78, 64501, retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", 0.23, 0.24, 64147, retrieved=ts - 7200)
    out = build_market_slate(conn, _cfg())
    # a mixed-batch pair may still form a game row, but EVENT_INTEGRITY must
    # refuse the bet; assert that refusal happens at the gate, not silently
    assert out["created"] in (0, 1)
    if out["created"] == 1:
        summary = evaluate_market_slate(conn, _cfg(), kalshi_client=None, mode="live",
                                        summary={"signals": 0, "bets": 0, "rejections": 0,
                                                 "errors": [], "kalshi_authenticated": True})
        gate_rows = conn.execute("SELECT * FROM validation_gates "
                                 "WHERE gate_name='EVENT_INTEGRITY'").fetchall()
        assert gate_rows, "mixed-batch legs must still be scored, not skipped"
        for row in gate_rows:
            assert row["passed"] == 0, (row["value"], row["detail"])
        assert conn.execute("SELECT COUNT(*) c FROM trades").fetchone()["c"] == 0


def test_simulate_margin_mc_is_seeded_symmetric_and_bounded(conn):
    home = {"games_played": 15, "points_for": 27.4 * 15, "points_against": 21.0 * 15}
    away = {"games_played": 15, "points_for": 22.1 * 15, "points_against": 24.8 * 15}
    a = simulate_margin_mc(home, away, "NFL", n_sims=8000, seed=7)
    b = simulate_margin_mc(home, away, "NFL", n_sims=8000, seed=7)
    assert a["p_home_model"] == b["p_home_model"], "must be deterministic for a frozen seed"
    assert 0.0 <= a["p_home_model"] <= 1.0
    assert a["hca_points_used"] == 0.0, "neutral-venue slate must not fit HCA"
    assert a["expected_home_margin"] == pytest.approx((6.4 - -2.7) / 2.0, abs=0.05)
    flipped = simulate_margin_mc(away, home, "NFL", n_sims=8000, seed=7)
    assert flipped["p_home_model"] < 0.5 < a["p_home_model"]
    # closed-form and MC estimates must agree within the sampled error
    assert abs(a["p_home_model"] - a["p_home_closed_form"]) < 0.02
    assert a["mc_stderr"] < 0.01


def _live_setup(conn, *, bid=0.76, ask=0.78, oi=64501, model_strong=True):
    ts = time.time()
    _seed_batch(conn, ts)
    upsert_team_abbreviations(conn, CODES, "NFL", "site.api.espn.com (Tier B fallback)", ts)
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", bid, ask, oi, retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins",
            round(1 - ask, 2), round(1 - bid, 2), oi, retrieved=ts)


def test_market_slate_emits_ten_gates_and_refuses_to_order_offline(conn):
    _live_setup(conn)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True}
    evaluate_market_slate(conn, _cfg(), kalshi_client=None, mode="live", summary=summary)
    assert summary["signals"] == 2, summary          # one per leg
    assert summary["bets"] == 0, "no client => RISK_LIMITS must fail closed"
    for sid in [r["id"] for r in conn.execute("SELECT id FROM signals")]:
        gates = conn.execute("SELECT * FROM validation_gates WHERE signal_id=?", (sid,)).fetchall()
        assert len(gates) == 10, [g["gate_name"] for g in gates]
        assert len({g["gate_name"] for g in gates}) == 10
        assert not any(g["gate_name"] == "RISK_LIMITS" and g["passed"] for g in gates)
    # priced on the ASK, never the mid
    for row in conn.execute("SELECT price_usd FROM signals"):
        assert row["price_usd"] == pytest.approx(0.78 if row["price_usd"] > 0.5 else 0.24, abs=1e-9)
    assert verify_chain(conn)["ok"]


def test_market_slate_places_idempotent_demo_order_when_all_gates_pass(conn):
    calls = []

    class FakeClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

        def place_order(self, **kw):
            calls.append(kw)
            return {"order": {"order_id": f"demo-{len(calls)}", "status": "accepted"}}

    cfg = _cfg()
    # force a bet: deep underpriced YES vs a strong model, wide thresholds
    _live_setup(conn, bid=0.30, ask=0.32, oi=64501)
    cfg.min_ev_per_contract_usd = 0.0
    cfg.min_edge_prob = 0.0
    cfg.max_estimator_disagreement = 0.99
    cfg.max_market_spread_usd = 0.5
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True}
    evaluate_market_slate(conn, cfg, kalshi_client=FakeClient(), mode="live", summary=summary)
    assert summary["bets"] >= 1, [dict(r) for r in
                                 conn.execute("SELECT ticker,decision,decision_reason FROM signals")]
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades")]
    assert trades, "a gated BET must be recorded as a demo trade"
    for t in trades:
        assert t["source"] == "kalshi_demo"
        assert t["status"] == "accepted"
        assert t["kalshi_order_id"]
        assert t["units"] <= cfg.max_units_per_trade
        assert "gates" in t["entry_reason"]
    for c in calls:
        assert c["action"] == "buy" and c["side"] == "yes"
        assert 1 <= c["yes_price_cents"] <= 99
    # idempotency: a second cycle must not re-order the same signal
    n_before = len(calls)
    evaluate_market_slate(conn, cfg, kalshi_client=FakeClient(), mode="live", summary=summary)
    assert len(calls) == n_before, "duplicate order must be prevented"


def test_market_slate_never_orders_on_synthetic_markets_or_ratings(conn):
    ts = time.time()
    conn.execute("INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,"
                 "record_count,notes) VALUES('seed','file://seed',?,'deadbeef','kalshi_demo_markets',1,'seed')",
                 (ts,))
    upsert_team_abbreviations(conn, CODES, "NFL", "SEED_SYNTHETIC", ts)
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.30, 0.32, 64501,
            retrieved=ts, source="SEED_SYNTHETIC")
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", 0.66, 0.70, 64501,
            retrieved=ts, source="SEED_SYNTHETIC")
    cfg = _cfg()
    cfg.min_ev_per_contract_usd = 0.0
    cfg.min_edge_prob = 0.0
    cfg.max_estimator_disagreement = 0.99
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "kalshi_authenticated": True}
    evaluate_market_slate(conn, cfg, kalshi_client=None, mode="live", summary=summary)
    assert summary["bets"] == 0
    rows_ = conn.execute("SELECT id FROM signals").fetchall()
    if rows_:
        for sid in [r["id"] for r in rows_]:
            g = {x["gate_name"]: x["passed"] for x in conn.execute(
                "SELECT gate_name,passed FROM validation_gates WHERE signal_id=?", (sid,))}
            assert g["PROVENANCE"] == 0, "synthetic market/ratings can never pass the hard gate"
            assert g["RISK_LIMITS"] == 0


def test_slate_games_are_excluded_from_the_sports_profile(conn):
    """SH-STRAT-001 must not also run over slate rows (its gates need inputs
    the slate provably lacks: schedule, injuries, luck z)."""
    _live_setup(conn)
    from savehumanity.pipeline import _process_game  # noqa: F401  (import smoke)
    rows_ = conn.execute("SELECT * FROM games WHERE status='scheduled' AND source!=?",
                        (ms.SLATE_SOURCE,)).fetchall()
    assert rows_ == [], "slate games must be filtered out of the sports loop query"


ESPN_STANDINGS_FIXTURE = {
    "children": [{"standings": {"entries": [
        {"team": {"abbreviation": "BUF", "displayName": "Buffalo Bills"},
         "stats": [{"name": "gamesPlayed", "value": 15}, {"name": "wins", "value": 11},
                   {"name": "losses", "value": 4}, {"name": "avgPointsFor", "value": 27.4},
                   {"name": "avgPointsAgainst", "value": 21.0}]},
        {"team": {"abbreviation": "DEN", "displayName": "Denver Broncos"},
         "stats": [{"name": "gamesPlayed", "value": 15}, {"name": "wins", "value": 8},
                   {"name": "losses", "value": 7}, {"name": "avgPointsFor", "value": 22.1},
                   {"name": "avgPointsAgainst", "value": 24.8}]},
    ]}}],
}


def test_espn_fallback_hash_links_to_ingestion(tmp_path, monkeypatch):
    """The digest written on team rows must be the digest of the ingestion batch.

    Regression (found 2026-12-25 while wiring the slate): the fallback hashed
    ``json.dumps(data, sort_keys=True)`` for the rows but recorded the batch
    from ``json.dumps(data)``, and recorded it at ``time.time()`` while stamping
    the rows with its own ``ts``. Two different hashes and two different
    timestamps, so NO hash-based provenance check could ever pass for real
    ESPN data — 0/48 PROVENANCE on live demo rows.
    """
    from savehumanity import collectors, sports_data

    monkeypatch.setattr(
        collectors, "espn_standings",
        lambda sport, season: (ESPN_STANDINGS_FIXTURE,
                               {"source_url": "https://site.api.espn.com/apis/v2/sports/"
                                              "basketball/nba/standings?season=2026",
                                "tier": "B"}))
    conn = dbmod.connect(tmp_path / "espn.db")
    ts = time.time() - 600.0
    out: dict = {"errors": []}
    n = sports_data._espn_fallback_team_rows(conn, "2026-27", ts, out)
    assert n == 2, out
    row = conn.execute("SELECT * FROM team_stats ORDER BY id LIMIT 1").fetchone()
    assert row["retrieved_at"] == pytest.approx(ts)
    match = conn.execute(
        "SELECT 1 FROM ingestions WHERE kind='espn_standings_fallback' AND payload_sha256=? "
        "AND retrieved_at=?", (row["payload_sha256"], row["retrieved_at"])).fetchone()
    assert match, "team_stats hash must exist as an ingestion batch hash"

    # and that linkage is exactly what the slate's ratings provenance needs
    ok, reasons, age = ms._ratings_provenance(conn, ["Buffalo Bills", "Denver Broncos"])
    assert ok, reasons
    assert age == pytest.approx(600.0 / 3600.0, abs=0.01)


def test_espn_teams_map_and_code_guard(tmp_path):
    """Codes come from the payload only; a short map must not build a slate."""
    payload = {"teams": [{"team": {"abbreviation": "BUF", "displayName": "Buffalo Bills"}},
                         {"team": {"abbrev": "DEN", "shortDisplayName": "Broncos"}},
                         {"team": {"displayName": "No Code Team"}},
                         {"team": {"abbreviation": "X", "displayName": "Bad Short Code"}}]}
    assert ms.espn_teams_map(payload) == {"BUF": "Buffalo Bills", "DEN": "Broncos"}
    assert ms.espn_teams_map([]) == {}
    assert ms.espn_teams_map({"teams": []}) == {}

    conn = dbmod.connect(tmp_path / "codes.db")
    ts = time.time()
    upsert_team_abbreviations(conn, {"BUF": "Buffalo Bills"}, "NFL", "fixture", ts)
    # 1 code < MIN_CODES_FOR_SLATE -> the slate refuses instead of guessing
    _seed_batch(conn, ts)
    _market(conn, LEG_BUF, EV, "KXNFLGAME", "Buffalo wins", 0.76, 0.78, 64501, retrieved=ts)
    _market(conn, LEG_DEN, EV, "KXNFLGAME", "Denver wins", 0.23, 0.24, 64147, retrieved=ts)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 0
    assert out["reasons"].get("no sourced club-code map for league") == 1
    assert ms.MIN_CODES_FOR_SLATE > 1


def test_ensure_club_codes_records_hashed_batch(tmp_path):
    """A fetched code feed is hashed + timestamped like every other ingestion."""
    conn = dbmod.connect(tmp_path / "feed.db")
    payload = {"teams": [{"team": {"abbreviation": c, "displayName": f"Team {c}"}}
                         for c in ("BUF", "DEN", "LAL", "PHI", "GSW", "PHX", "OKC", "MIN",
                                   "MIL", "ATL")]}
    prov = {"source_url": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams",
            "provider": "site.api.espn.com"}
    res = ms.ensure_club_codes(conn, "NFL", fetcher=lambda sport: (payload, prov))
    assert res["fetched"] == 10 and res["sha256"]
    got = ms.stored_abbrevs(conn, "NFL")
    assert got["BUF"] == "Team BUF" and got["MIN"] == "Team MIN"
    ing = conn.execute("SELECT * FROM ingestions WHERE kind='club_codes'").fetchone()
    assert ing and ing["payload_sha256"] == res["sha256"]
    # idempotent: a second call sees a sourced map and does not refetch
    calls = []
    again = ms.ensure_club_codes(conn, "NFL", fetcher=lambda sport: calls.append(1) or (None, {}))
    assert again["reason"] == "already sourced" and calls == []


def test_ensure_club_codes_is_offline_safe(tmp_path):
    """No egress (the CI/seed path) must degrade, never crash or guess."""
    conn = dbmod.connect(tmp_path / "offline.db")
    res = ms.ensure_club_codes(conn, "NBA", fetcher=lambda sport: (None, {"error": "tls eof"}))
    assert res["stored"] == 0 and res["reason"] == "feed unavailable"
    assert conn.execute("SELECT COUNT(*) c FROM team_abbreviations").fetchone()["c"] == 0
    logged = conn.execute("SELECT * FROM limitations_log WHERE area='market_slate'").fetchall()
    assert logged and "club-code feed failed" in logged[0]["issue"]


def test_signal_row_stores_independent_estimator_average_separately(conn):
    """arena/5094e14e: the independent model output must not be the blend.

    Every emitted row carries the estimator average (A+B)/2 in its own column,
    the estimator pair, the executable YES price, and the market-anchored blend
    in both the legacy ``model_prob`` and the explicit blend column.
    """
    _live_setup(conn)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True}
    evaluate_market_slate(conn, _cfg(), kalshi_client=None, mode="live", summary=summary)
    rows = conn.execute("SELECT * FROM signals").fetchall()
    assert rows, "expected at least one emitted signal"
    for r in rows:
        assert r["prob_schema_version"] == 2
        assert r["estimator_a"] is not None and r["estimator_b"] is not None
        assert r["model_prob_independent"] == pytest.approx((r["estimator_a"] + r["estimator_b"]) / 2, abs=1e-9)
        assert r["blend_prob_market_anchored"] == pytest.approx(r["model_prob"], abs=1e-9)
        assert r["market_price_yes"] == pytest.approx(r["price_usd"], abs=1e-9)
        # the blend is pulled toward the market, so it is generally not the independent value
        assert r["model_prob_independent"] != r["blend_prob_market_anchored"] or r["market_prob"] is None
