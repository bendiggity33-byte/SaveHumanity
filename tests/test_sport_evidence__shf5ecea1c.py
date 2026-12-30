"""8-sport evidence audit tests (session shf5ecea1c, claim #403).

Temp DBs only; the committed DB is never read for counts that could drift
when parallel sessions land. Structure/status invariants are asserted on
seeded rows.
"""
import hashlib

from savehumanity import db as dbmod
from savehumanity.sport_evidence__shf5ecea1c import (
    TARGET_SPORTS, audit_sport_evidence,
)


def _seed(tmp_path):
    path = tmp_path / "evidence.db"
    conn = dbmod.connect(path)
    mk = ("INSERT INTO markets (ticker,event_ticker,series_ticker,title,category) "
          "VALUES (?,?,?,?,?)")
    # NHL: 1 binary event, correctly stored
    for tk in ("KXNHLGAME-27JAN01FLANSH-FLA", "KXNHLGAME-27JAN01FLANSH-NSH"):
        conn.execute(mk, (tk, "KXNHLGAME-27JAN01FLANSH", "KXNHLGAME", "x wins", "NHL"))
    # Soccer: 1 three-way event incl -TIE, stored Soccer
    ev = "KXBUNDESLIGAGAME-27JAN01FCBBVB"
    for tk in (f"{ev}-FCB", f"{ev}-BVB", f"{ev}-TIE"):
        conn.execute(mk, (tk, ev, "KXBUNDESLIGAGAME", "x", "Soccer"))
    # Golf: single stored leg, stored Other (miscategorized today)
    conn.execute(mk, ("KXPGATOUR-MAST27-BKOE", "KXPGATOUR-MAST27",
                      "KXPGATOUR", "Brooks Koepka wins", "Other"))
    conn.execute("INSERT INTO market_resolutions (ticker,series_ticker,result) "
                 "VALUES (?,?,?)", ("KXNHLGAME-27JAN01FLANSH-FLA", "KXNHLGAME", "yes"))
    conn.execute("INSERT INTO games (game_id,league,date,away_team,home_team) "
                 "VALUES (?,?,?,?,?)", ("g1", "NBA", "2026-12-29", "A", "B"))
    conn.commit(); conn.close()
    return path


def test_audit_statuses_and_structures(tmp_path):
    path = _seed(tmp_path)
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    conn = dbmod.connect_readonly(path)
    try:
        report = audit_sport_evidence(conn)
    finally:
        conn.close()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before

    sports = report["sports"]
    assert set(sports) == set(TARGET_SPORTS) == {
        "NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby"}

    nhl = sports["NHL"]
    assert nhl["status"] == "EVIDENCED"
    assert nhl["series"][0]["structure"] == "BINARY_PAIR_AS_STORED"
    assert nhl["series"][0]["legs_per_event"] == {"2": 1}
    assert nhl["series"][0]["resolutions"] == 1
    assert nhl["series"][0]["config_category"] == "NHL"
    assert nhl["totals"]["miscategorized_series"] == []

    soccer = sports["Soccer"]
    assert soccer["status"] == "EVIDENCED"
    s0 = next(s for s in soccer["series"] if s["series"] == "KXBUNDESLIGAGAME")
    assert s0["structure"] == "THREE_WAY_WITH_TIE_LEG"
    assert s0["tie_legs"] == 1 and s0["legs_per_event"] == {"3": 1}
    # unevidenced overlay series report zero rows, not errors
    assert next(s for s in soccer["series"]
                if s["series"] == "KXSERIECGAME")["markets"] == 0

    golf = sports["Golf"]
    assert golf["status"] == "PARTIAL_SINGLE_LEG_AS_STORED"
    assert golf["series"][0]["structure"] == "SINGLE_LEG_AS_STORED_UNKNOWN"
    assert golf["totals"]["miscategorized_series"] == ["KXPGATOUR"]
    # KXPGATOUR is now mapped in config (arena/145520e3 wave), so it is no
    # longer reported as "stored rows still classify as Other". Older stored
    # rows keep category='Other' until re-categorized; the mapping is current.
    assert golf["totals"]["config_mapped_to_other_now"] == []

    for empty in ("MMA", "Tennis", "Cricket", "Boxing", "Rugby"):
        assert sports[empty]["status"] == "NO_EVIDENCED_MARKETS", empty
    assert set(report["unevidenced_sports"]) == {
        "MMA", "Tennis", "Cricket", "Boxing", "Rugby"}
    assert report["orders_placed"] == 0
    # games rows exist only for legacy leagues -- honest zero for new sports
    assert sports["NHL"]["totals"]["games_rows"] == 0


def test_overlay_guards_known_traps():
    # config longest-prefix must keep KXGOLD=Commodities and the frozen
    # KXQUICKSETTLE=Other comedy series out of the new sport labels.
    from savehumanity.config import Config, categorize_series
    cfg = Config()
    assert categorize_series("KXGOLD-27JAN01", cfg) == "Commodities"
    assert categorize_series("KXQUICKSETTLE-27JAN01", cfg) == "Other"
    # already-mapped evidenced prefixes classify today. Golf was the last
    # gap when this test was written; arena/145520e3 subsequently mapped
    # KXPGATOUR -> Golf in config.series_categories, so it classifies now.
    assert categorize_series("KXNHLGAME-27JAN01AAA", cfg) == "NHL"
    assert categorize_series("KXT20MATCH-27JAN01AAA", cfg) == "Cricket"
    assert categorize_series("KXPGATOUR-MAST27-BKOE", cfg) == "Golf"
    # The traps above still hold: sport labels must not swallow them.
    assert categorize_series("KXBOXING-27JAN01AAA", cfg) == "Boxing"
    assert categorize_series("KXPREMMATCH-27JAN01AAA", cfg) == "Rugby"


def test_empty_db_reports_all_unevidenced(tmp_path):
    path = tmp_path / "empty.db"
    conn = dbmod.connect(path); conn.close()
    conn = dbmod.connect_readonly(path)
    try:
        report = audit_sport_evidence(conn)
    finally:
        conn.close()
    assert set(report["unevidenced_sports"]) == set(TARGET_SPORTS)
    assert all(s["totals"]["markets"] == 0 for s in report["sports"].values())
