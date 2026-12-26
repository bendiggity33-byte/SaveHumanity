"""Category re-cut tests (session cef4217e).

``markets.category`` is derived from the frozen rule table
(``Config.series_categories`` + ``categorize_series``). After the mapping was
extended, 10,686 stored demo markets were still labelled "Other" because the
refresh only happens on a live upsert — which cannot run without egress.
``savehumanity.categories`` re-cuts the derived column offline, and must:
  * be a no-op in dry-run;
  * never downgrade a specific stored category to "Other";
  * be idempotent;
  * log the change on the hash chain.
"""
from savehumanity.categories import apply_recut, plan_recut
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.ledger import verify_chain


def _market(conn, ticker, series, category):
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,source,"
        "retrieved_at) VALUES(?,?,?,?,?,NULL,'kalshi_demo',?)",
        (ticker, series, series, "t", category, 1.0))
    conn.commit()


def _db(tmp_path):
    conn = connect(tmp_path / "t.db")
    _market(conn, "KXXRP-26DEC26-1", "KXXRP", "Other")           # -> Crypto
    _market(conn, "KXRAIN-26DEC27-NYC", "KXRAIN", "Other")       # -> Weather
    _market(conn, "KXUNKNOWN-1", "KXUNKNOWN", "Other")           # stays Other
    _market(conn, "KXNBA-1", "KXNBA", "NBA")                     # already right
    # a stored SPECIFIC category the rules would map elsewhere must not be
    # clobbered: rules win only where they add information, and this fixture
    # proves the "Other" guard
    _market(conn, "KXWEIRD-1", "KXWEIRD", "Culture")             # stays Culture
    return conn


def test_dry_run_changes_nothing(tmp_path):
    conn = _db(tmp_path)
    plan = plan_recut(conn, Config())
    assert plan["changed"] == 2
    assert {r["to"] for r in plan["matrix"]} == {"Crypto", "Weather"}
    cats = {r["ticker"]: r["category"] for r in conn.execute("SELECT * FROM markets")}
    assert cats["KXXRP-26DEC26-1"] == "Other", "dry-run must not write"
    assert cats["KXUNKNOWN-1"] == "Other"


def test_recut_applies_and_is_idempotent(tmp_path):
    conn = _db(tmp_path)
    res = apply_recut(conn, Config())
    assert res["applied"] == 2
    cats = {r["ticker"]: r["category"] for r in conn.execute("SELECT * FROM markets")}
    assert cats["KXXRP-26DEC26-1"] == "Crypto"
    assert cats["KXRAIN-26DEC27-NYC"] == "Weather"
    assert cats["KXUNKNOWN-1"] == "Other", "unmapped stays unmapped"
    assert cats["KXNBA-1"] == "NBA"
    assert cats["KXWEIRD-1"] == "Culture", "specific stored category never downgraded"
    second = apply_recut(conn, Config())
    assert second["applied"] == 0 and second["changed"] == 0
    kinds = [r["kind"] for r in conn.execute("SELECT kind FROM ledger")]
    assert kinds.count("category_recut") == 1
    assert verify_chain(conn)["ok"]


def test_recut_records_research_log(tmp_path):
    conn = _db(tmp_path)
    apply_recut(conn, Config())
    row = conn.execute("SELECT * FROM research_log WHERE topic='category mapping'").fetchone()
    assert row is not None and "Re-cut" in row["finding"]
