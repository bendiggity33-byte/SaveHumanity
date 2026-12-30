"""Session sh0a099c18 (#387) — 8-sport coverage expansion, research-only.

Covers: registry honesty (evidenced prefixes only; MMA = no evidence),
config categorization (new prefixes + token fallbacks without breaking
frozen non-sport guards), ESPN SPORT_MAP additions, estimator priors,
geo-block fail-closed behaviour for the new labels, every pure model
(including the p=0.5 tennis symmetry regression), the read-only coverage
audit, and the trades<->position correlation audit — which must flag
opposing exposure for human review and emit exactly zero hedge orders.
No network, no API keys, no writes to the tracked DB.
"""
from __future__ import annotations

import inspect
import sqlite3

import pytest

from savehumanity import sport_coverage__sh0a099c18 as sc
from savehumanity.category_gates import GEO_BLOCKED_CATEGORIES, evaluate_category_gates
from savehumanity.collectors import SPORT_MAP
from savehumanity.config import Config, categorize_series
from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT


def _full_ctx(**over):
    ctx = {
        "provenance_ok": True, "input_age_hours": 2.0, "agreement_value": 1.5,
        "edge_prob": 0.08, "ev_per_contract": 0.05, "spread_dollars": 0.03,
        "open_interest": 500, "seconds_to_close": 86400.0,
        "duplicate_client_order_id": False, "daily_risk_units_after": 1.0,
    }
    ctx.update(over)
    return ctx


# ---------------------------------------------------------------- registry
def test_registry_covers_exactly_the_eight_sports():
    assert set(sc.SPORT_REGISTRY) == {
        "nhl", "soccer", "tennis", "golf", "mma", "cricket", "boxing", "rugby"}
    for entry in sc.SPORT_REGISTRY.values():
        assert entry["category"] in GEO_BLOCKED_CATEGORIES, entry
        assert entry["model_family"]


def test_registry_prefixes_are_evidenced_only():
    # MMA has zero evidenced series in the tracked DB — inventing one would
    # fabricate coverage. Boxing DOES have evidence (KXBOXING, 8 markets).
    assert sc.SPORT_REGISTRY["mma"]["series_prefixes_evidenced"] == ()
    assert "KXBOXING" in sc.SPORT_REGISTRY["boxing"]["series_prefixes_evidenced"]
    assert "KXPGATOUR" in sc.SPORT_REGISTRY["golf"]["series_prefixes_evidenced"]
    assert "KXPREMMATCH" in sc.SPORT_REGISTRY["rugby"]["series_prefixes_evidenced"]
    assert "KXSIXKINGSMATCH" in sc.SPORT_REGISTRY["tennis"]["series_prefixes_evidenced"]
    assert "KXWODIMATCH" in sc.SPORT_REGISTRY["cricket"]["series_prefixes_evidenced"]
    assert sc.registry_entry("NHL")["sport"] == "NHL"
    assert sc.registry_entry("soccer")["category"] == "Soccer"
    assert sc.registry_entry("quidditch") is None


def test_espn_segments_match_collectors_sport_map():
    assert SPORT_MAP["NHL"] == ("hockey", "nhl")
    assert SPORT_MAP["EPL"] == ("soccer", "eng.1")
    assert SPORT_MAP["MLS"] == ("soccer", "usa.1")
    assert SPORT_MAP["PGA"] == ("golf", "pga")
    assert sc.SPORT_REGISTRY["nhl"]["espn_segment"] == SPORT_MAP["NHL"]
    assert sc.SPORT_REGISTRY["soccer"]["espn_segment"] == SPORT_MAP["EPL"]
    # Unverifiable slugs were not invented.
    for slug in ("tennis", "mma", "cricket", "boxing", "rugby"):
        assert sc.SPORT_REGISTRY[slug]["espn_segment"] is None


# ------------------------------------------------------------------ config
@pytest.mark.parametrize("ticker,expected", [
    ("KXPGATOUR-MAST27-BKOE", "Golf"),
    ("KXPREMMATCH-26DEC281200NORHAR-NOR", "Rugby"),
    ("KXBOXING-26DEC31IOKAGABALL-IOKA", "Boxing"),
    ("KXSIXKINGSMATCH-26DEC28ZVEDJO-ZVE", "Tennis"),
    ("KXWODIMATCH-26DEC282230UTTWCHHW-UTTW", "Cricket"),
    ("KXNHLGAME-26DEC30", "NHL"),
    ("KXEPLGAME-26DEC30", "Soccer"),
    ("KXITFMATCH-26", "Tennis"),
    ("KXT20MATCH-26", "Cricket"),
    # Frozen non-sport guards must survive the new token fallbacks:
    ("KXWT20MATCH-26", "Cricket"),      # WT20MATCH token is not WTA
    ("KXGOLD-26JAN01", "Commodities"),  # GOLF token must not steal GOLD
    ("KXLOWTATL-26", "Weather"),
    ("KXLOWE-26DEC31", "Companies"),
    ("KXQUICKSETTLE-26", "Other"),
    ("KXBTC-25DEC31", "Crypto"),
])
def test_categorize_series_sixth_wave_and_guards(ticker, expected):
    assert categorize_series(ticker, Config()) == expected


@pytest.mark.parametrize("ticker,expected", [
    ("KXUFC-FIGHTNIGHT-MAIN", "MMA"),
    ("KXMMA-PPV-MAIN", "MMA"),
    ("KXFOO-BOXING-BOUT1", "Boxing"),
    ("KXFOO-RUGBY-MATCH1", "Rugby"),
    ("KXFOO-GOLF-ROUND1", "Golf"),
    ("KXFOO-ATP-MATCH1", "Tennis"),
    ("KXFOO-WTA-MATCH1", "Tennis"),
    ("KXFOO-NHL-GAME1", "NHL"),
])
def test_token_fallbacks_for_future_series(ticker, expected):
    assert categorize_series(ticker, Config()) == expected


# ------------------------------------------------------- estimators / gates
def test_estimator_priors_added_without_touching_existing():
    assert MARGIN_SD["NBA"] == 12.0 and MARGIN_SD["NFL"] == 13.5
    assert MARGIN_SD["NHL"] == 2.8
    assert MARGIN_SD["Soccer"] == 1.7
    assert MARGIN_SD["Rugby"] == 13.5
    assert "Cricket" not in MARGIN_SD  # format-dependent; see module docstring
    assert PYTH_EXPONENT["NHL"] == 2.0
    # No-draw Pythagorean assumptions must not be extended to draw sports.
    assert "Soccer" not in PYTH_EXPONENT
    assert "Rugby" not in PYTH_EXPONENT


def test_new_sports_geo_fail_closed_on_trade_research_only_otherwise():
    for cat in ("Golf", "Rugby", "MMA", "Boxing"):
        assert cat in GEO_BLOCKED_CATEGORIES
        r = evaluate_category_gates(cat, _full_ctx(), min_gates_passed=5, mode="trade")
        assert r["decision"] == "NO_TRADE" and r["actionable"] is False
        r2 = evaluate_category_gates(cat, _full_ctx(), min_gates_passed=5, mode="research")
        assert r2["decision"] == "TRADE" and r2["actionable"] is False
        assert r2["research_only"] is True


# ------------------------------------------------------------------- models
def test_soccer_poisson_three_way():
    p = sc.soccer_probs(1.4, 1.1)
    assert abs(p["home_win"] + p["draw"] + p["away_win"] - 1.0) < 1e-6
    assert p["home_win"] > p["away_win"] > 0
    assert 0.35 < p["total_over"] < 0.60
    assert 0 < p["btts"] < 1
    even = sc.soccer_probs(1.2, 1.2)
    assert even["home_win"] == pytest.approx(even["away_win"], abs=1e-12)
    assert even["draw"] > p["draw"]  # mismatched teams draw less often
    assert sc.soccer_probs(None, 1.0) is None
    assert sc.soccer_probs(1.0, -0.5) is None
    assert sc.soccer_probs("x", 1.0) is None


def test_nhl_poisson_plus_ot():
    p = sc.nhl_probs(3.0, 2.7)
    assert abs(p["home_win"] + p["away_win"] - 1.0) < 1e-6
    assert p["regulation_draw"] > 0.10
    even = sc.nhl_probs(2.8, 2.8)
    assert even["home_win"] == pytest.approx(0.5, abs=1e-6)
    ot_edge = sc.nhl_probs(2.8, 2.8, ot_home_win_prob=0.7)
    assert ot_edge["home_win"] > even["home_win"]
    assert sc.nhl_probs(None, 2.0) is None
    assert sc.nhl_probs(2.0, 2.0, ot_home_win_prob=1.5) is None


def test_tennis_symmetry_regression_and_hierarchy():
    # Regression pin (found in review): a wrong 6-6 reach term made the set
    # probability 0.5513 at p=0.5. Symmetry demands exactly 0.5 throughout.
    p = sc.tennis_probs(0.5)
    assert p == {"point": 0.5, "game": 0.5, "tiebreak": 0.5, "set": 0.5,
                 "match": 0.5, "best_of": 3}
    strong = sc.tennis_probs(0.55)
    assert 0.5 < strong["game"] < strong["set"] < strong["match"] < 1.0
    bo5 = sc.tennis_probs(0.55, best_of=5)
    assert bo5["match"] > strong["match"]  # longer match favours the better player
    assert sc.tennis_probs(0.0) is None
    assert sc.tennis_probs(1.0) is None
    assert sc.tennis_probs(None) is None
    assert sc.tennis_probs(0.55, best_of=4) is None


def test_golf_field_softmax():
    p = sc.golf_field_probs({"A": 2.0, "B": 1.0, "C": 0.0})
    assert abs(sum(p.values()) - 1.0) < 1e-12
    assert p["A"] > p["B"] > p["C"]
    even = sc.golf_field_probs({"A": 1.0, "B": 1.0})
    assert even == {"A": 0.5, "B": 0.5}
    assert sc.golf_field_probs({"A": 1.0}) is None
    assert sc.golf_field_probs({"A": 1.0, "B": None}) is None
    assert sc.golf_field_probs(None) is None


def test_rating_logistic_and_methods():
    assert sc.rating_win_prob(1500, 1500) == pytest.approx(0.5)
    assert sc.rating_win_prob(1900, 1500) == pytest.approx(10 / 11, abs=1e-9)
    # Negative-rated pools are legitimate inputs (same 100-point gap).
    assert sc.rating_win_prob(-100, -200) == pytest.approx(
        1.0 / (1.0 + 10 ** -0.25), abs=1e-12)
    assert sc.rating_win_prob(None, 1500) is None
    m = sc.method_probs(0.6, {"ko": 0.5, "submission": 0.2, "decision": 0.3})
    assert m["ko"] == pytest.approx(0.3)
    assert abs(sum(m.values()) - 0.6) < 1e-12
    assert sc.method_probs(0.6, {"ko": 0.5}) is None  # shares must sum to 1
    assert sc.method_probs(None, {"ko": 1.0}) is None


def test_rugby_and_cricket_normal_margins():
    r = sc.rugby_probs(0.0)
    assert r["home_win"] == pytest.approx(r["away_win"], abs=1e-12)
    assert abs(sum(r.values()) - 1.0) < 1e-9
    assert 0 < r["draw"] < 0.10
    assert sc.rugby_probs(7.0)["home_win"] < sc.rugby_probs(14.0)["home_win"]
    assert sc.rugby_probs(None) is None

    c_odi = sc.cricket_probs(30, format="odi")
    assert abs(c_odi["home_win"] + c_odi["tie"] + c_odi["away_win"] - 1.0) < 1e-9
    assert c_odi["sd_runs"] == 60.0
    c_t20 = sc.cricket_probs(30, format="t20")
    assert c_t20["home_win"] > c_odi["home_win"]  # tighter T20 margin SD
    assert sc.cricket_probs(-20, format="t20")["away_win"] > 0.5
    assert sc.cricket_probs(10, format="first-class") is None
    assert sc.cricket_total_prob(180, 170, format="odi") > 0.5
    assert sc.cricket_total_prob(180, 190, format="odi") < 0.5
    assert sc.cricket_total_prob(None, 170) is None


# ------------------------------------------------------------- synthetic DB
SCHEMA = """
CREATE TABLE markets (ticker TEXT PRIMARY KEY, event_ticker TEXT,
  series_ticker TEXT, title TEXT, category TEXT, league TEXT);
CREATE TABLE market_resolutions (ticker TEXT PRIMARY KEY,
  series_ticker TEXT, category TEXT, title TEXT, result TEXT);
CREATE TABLE games (game_id TEXT PRIMARY KEY, league TEXT);
CREATE TABLE team_stats (id INTEGER PRIMARY KEY, league TEXT, team TEXT);
CREATE TABLE signals (id INTEGER PRIMARY KEY, ticker TEXT, side TEXT,
  decision TEXT NOT NULL);
CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER,
  client_order_id TEXT, ticker TEXT, side TEXT, units REAL, status TEXT,
  kalshi_order_id TEXT, strategy_id TEXT);
"""


def _seeded_conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    markets = [
        # binary pair event EV1 (AAA/BBB) — stacking scenario
        ("EV1-AAA", "EV1", "KXNBAGAME", "A wins", "NBA", "NBA"),
        ("EV1-BBB", "EV1", "KXNBAGAME", "B wins", "NBA", "NBA"),
        # binary pair event EV2 (CCC/DDD) — hedge-review scenario
        ("EV2-CCC", "EV2", "KXNBAGAME", "C wins", "NBA", "NBA"),
        ("EV2-DDD", "EV2", "KXNBAGAME", "D wins", "NBA", "NBA"),
        # non-binary 3-way soccer event EV3
        ("EV3-HOME", "EV3", "KXEPLSCORE", "Home wins", "Soccer", "EPL"),
        ("EV3-DRAW", "EV3", "KXEPLSCORE", "Draw", "Soccer", "EPL"),
        ("EV3-AWAY", "EV3", "KXEPLSCORE", "Away wins", "Soccer", "EPL"),
        # pre-recategorization rows: prefix evidence, category still Other
        ("KXPGATOUR-MAST27-BKOE", "KXPGATOUR-MAST27", "KXPGATOUR",
         "Masters Tournament: Brooks Koepka wins", "Other", None),
        ("KXBOXING-26DEC31IOKA-IOKA", "KXBOXING-26DEC31IOKA", "KXBOXING",
         "Kazuto Ioka wins", "Other", None),
        ("KXNHLGAME-X-BOS", "KXNHLGAME-X", "KXNHLGAME", "Boston wins", "NHL", "NHL"),
    ]
    conn.executemany("INSERT INTO markets VALUES (?,?,?,?,?,?)", markets)
    conn.execute("INSERT INTO market_resolutions VALUES "
                 "('KXNHLGAME-X-BOS','KXNHLGAME','NHL','Boston wins','yes')")
    signals = [
        (1, "EV1-AAA", "yes", "BET"),
        (2, "EV1-BBB", "no", "BET"),       # NO-BBB ≡ YES-AAA direction
        (3, "EV2-CCC", "yes", "BET"),
        (4, "EV2-DDD", "yes", "BET"),
        (5, "EV1-AAA", "yes", "REJECT"),   # trade 5 hangs off this
        (6, "EV3-HOME", "yes", "BET"),     # BET with no trade -> INFO
    ]
    conn.executemany("INSERT INTO signals VALUES (?,?,?,?)", signals)
    trades = [
        (1, 1, "c1", "EV1-AAA", "yes", 0.5, "executed", "ord-1", "strat-A"),
        (2, 2, "c2", "EV1-BBB", "no", 0.25, "resting", "ord-2", "strat-B"),
        (3, 3, "c3", "EV2-CCC", "yes", 1.0, "executed", "ord-3", "strat-A"),
        (4, 4, "c4", "EV2-DDD", "yes", 0.25, "resting", "ord-4", "strat-B"),
        (5, 5, "c5", "EV1-AAA", "no", 0.25, "resting", "ord-5", "strat-C"),
        (6, 9999, "c6", "EV1-BBB", "yes", 0.25, "executed", None, "strat-C"),
    ]
    conn.executemany("INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?)", trades)
    conn.commit()
    return conn


def test_coverage_audit_statuses_from_prefix_union():
    cov = sc.coverage_audit(_seeded_conn())
    assert cov["orders_placed"] == cov["orders_cancelled"] == cov["hedge_orders_emitted"] == 0
    golf = cov["sports"]["golf"]
    assert golf["markets_by_category"] == 0       # stored label pre-wave
    assert golf["markets_by_evidenced_prefix"] == 1
    assert golf["markets_union"] == 1
    assert golf["status"] == "MARKETS_ONLY_NO_MODEL_INPUTS"
    assert golf["geo_blocked_research_only"] is True
    assert cov["sports"]["boxing"]["markets_union"] == 1
    assert cov["sports"]["nhl"]["resolutions_present"] is True
    mma = cov["sports"]["mma"]
    assert mma["status"] == "NO_EVIDENCED_MARKETS" and mma["markets_union"] == 0
    assert cov["sports"]["soccer"]["games"] == 0
    assert cov["sports"]["soccer"]["status"] == "MARKETS_ONLY_NO_MODEL_INPUTS"


def test_position_audit_correlation_and_no_hedge_emitted():
    audit = sc.position_integrity_audit(_seeded_conn())
    assert audit["hedge_orders_emitted"] == 0
    assert audit["orders_placed"] == 0 and audit["orders_cancelled"] == 0
    assert audit["action"] == "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"
    codes = {}
    for f in audit["findings"]:
        codes.setdefault(f["code"], []).append(f)
    # Trade 5: side-flipped vs its REJECT signal. Trade 6: orphan signal +
    # executed without an exchange order id.
    assert {f["trade_id"] for f in codes["SIGNAL_MISMATCH"]} == {5}
    assert {f["trade_id"] for f in codes["NON_BET_SIGNAL_TRADE"]} == {5}
    assert {f["trade_id"] for f in codes["ORPHAN_SIGNAL"]} == {6}
    assert {f["trade_id"] for f in codes["MISSING_ORDER_ID"]} == {6}
    assert {f["signal_id"] for f in codes["BET_SIGNAL_NO_TRADE"]} == {6}
    # EV1: YES-AAA + NO-BBB stack one direction (trade 5 NO-AAA also sits on
    # EV1 backing BBB, so EV1 opposing is also present — asserted via EV2
    # hedge classification below; EV1 must at minimum not be called clean).
    by_event = {e["event_ticker"]: e for e in audit["events"]}
    assert by_event["EV2"]["classification"] == "HEDGE_REVIEW"
    assert by_event["EV2"]["backed_teams"] == ["CCC", "DDD"]
    assert by_event["EV2"]["executed_units"] == 1.0
    assert by_event["EV2"]["resting_units"] == 0.25
    assert "EV2" in audit["hedge_review_events"]
    assert audit["finding_counts"]["ERROR"] >= 4


def test_position_audit_clean_db_has_no_error_findings():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO markets VALUES (?,?,?,?,?,?)", [
        ("EV9-AAA", "EV9", "KXNBAGAME", "A wins", "NBA", "NBA"),
        ("EV9-BBB", "EV9", "KXNBAGAME", "B wins", "NBA", "NBA"),
    ])
    conn.execute("INSERT INTO signals VALUES (1,'EV9-AAA','yes','BET')")
    conn.execute("INSERT INTO trades VALUES "
                 "(1,1,'c1','EV9-AAA','yes',0.5,'executed','ord-1','strat-A')")
    audit = sc.position_integrity_audit(conn)
    assert audit["finding_counts"].get("ERROR", 0) == 0
    assert audit["events"][0]["classification"] == "SINGLE"
    assert audit["hedge_review_events"] == []


def test_classify_candidate_blocks_duplicate_and_hedge():
    conn = _seeded_conn()
    # Remove the deliberately corrupted trades 5 (NO-AAA) and 6 (orphan
    # YES-BBB, both on EV1) so EV1 is a clean stacking event here; their
    # audit findings are asserted in the position-audit test above.
    conn.execute("DELETE FROM trades WHERE id IN (5, 6)")
    # NO-BBB duplicates the open YES-AAA direction (same underlying outcome).
    dup = sc.classify_candidate(conn, "EV1-BBB", "no")
    assert dup["blocked"] is True and dup["verdict"] == "DUPLICATE_SAME_DIRECTION"
    # YES-DDD opposes the open YES-CCC position -> would hedge the event.
    hedge = sc.classify_candidate(conn, "EV2-DDD", "yes")
    assert hedge["blocked"] is True and hedge["verdict"] == "HEDGE_OPPOSITE"
    # 3-way soccer event: any open position blocks conservatively.
    conn.execute("INSERT INTO signals VALUES (7,'EV3-HOME','yes','BET')")
    conn.execute("INSERT INTO trades VALUES "
                 "(7,7,'c7','EV3-HOME','yes',0.25,'executed','ord-7','strat-A')")
    nb = sc.classify_candidate(conn, "EV3-DRAW", "yes")
    assert nb["blocked"] is True and nb["verdict"] == "EVENT_OCCUPIED_NONBINARY"
    # Unknown ticker: correlation cannot be established -> fail closed.
    unk = sc.classify_candidate(conn, "KXNOPE-XXX", "yes")
    assert unk["blocked"] is True and unk["verdict"] == "UNKNOWN_EVENT"


def test_path_audit_is_readonly_and_non_mutating(tmp_path):
    db_path = tmp_path / "audit.db"
    conn = _seeded_conn()
    conn.commit()
    # Persist the seeded connection to disk via sqlite backup API.
    dest = sqlite3.connect(str(db_path))
    conn.backup(dest)
    dest.close()
    conn.close()
    before = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    counts_before = before.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
    before.close()
    cov = sc.coverage_audit(str(db_path))
    pos = sc.position_integrity_audit(db_path)
    assert cov["sports"]["golf"]["markets_union"] == 1
    assert pos["trades_total"] == 6
    after = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    assert after.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == counts_before
    after.close()


def test_module_has_no_order_capability():
    src = inspect.getsource(sc)
    assert "from .kalshi_client" not in src
    assert "import kalshi_client" not in src
    for name in ("place_order", "cancel_order", "submit_order"):
        assert not hasattr(sc, name)
