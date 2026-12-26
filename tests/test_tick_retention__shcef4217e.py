"""Price-tick retention tests (session cef4217e).

The committed DB is 85 MB / 573k ticks and LIMITATIONS records a real incident
where crossing GitHub's 100 MB limit declined a push and forced an unrecorded
emergency prune. Retention must therefore be designed and auditable:
  * keep the newest N quoted ticks and a small sample of unquoted (empty-book)
    ticks per ticker - the states the current fix cares about;
  * dry run by default;
  * record what was removed as a hash manifest on the hash chain;
  * be idempotent.
"""
from savehumanity.db import connect
from savehumanity.ledger import verify_chain
from savehumanity.retention import apply_retention, plan_retention


def _db(tmp_path):
    conn = connect(tmp_path / "t.db")
    for i in range(10):
        conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,"
                     "source) VALUES('A',?,NULL,0.4,0.44,0.42,'test')", (float(i),))
    for i in range(10):
        conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,"
                     "source) VALUES('B',?,NULL,0.0,0.0,NULL,'test')", (float(i),))
    conn.commit()
    return conn


def test_plan_is_read_only(tmp_path):
    conn = _db(tmp_path)
    plan = plan_retention(conn, keep_quoted=4, keep_unquoted=2)
    assert plan["rows_before"] == 20
    assert plan["rows_kept"] == 6
    assert plan["rows_deleted"] == 14
    assert plan["deleted_quoted"] == 6 and plan["deleted_unquoted"] == 8
    assert conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0] == 20


def test_apply_keeps_newest_and_manifests(tmp_path):
    conn = _db(tmp_path)
    res = apply_retention(conn, keep_quoted=4, keep_unquoted=2, vacuum=False)
    assert res["applied"] == 14 and res["rows_after"] == 6
    a = [r["ts"] for r in conn.execute("SELECT ts FROM price_ticks WHERE ticker='A' ORDER BY ts")]
    b = [r["ts"] for r in conn.execute("SELECT ts FROM price_ticks WHERE ticker='B' ORDER BY ts")]
    assert a == [6.0, 7.0, 8.0, 9.0], "newest quoted ticks kept"
    assert b == [8.0, 9.0], "unquoted empties sampled, not all kept"
    assert len(res["archive_sha256"]) == 64
    assert verify_chain(conn)["ok"]
    kinds = [r["kind"] for r in conn.execute("SELECT kind FROM ledger")]
    assert kinds.count("tick_retention") == 1


def test_apply_is_idempotent(tmp_path):
    conn = _db(tmp_path)
    apply_retention(conn, keep_quoted=4, keep_unquoted=2, vacuum=False)
    again = apply_retention(conn, keep_quoted=4, keep_unquoted=2, vacuum=False)
    assert again["applied"] == 0
    assert conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0] == 6


def test_no_deletion_when_under_window(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO price_ticks(ticker,ts,yes_mid,source) VALUES('Z',1.0,0.5,'test')")
    conn.commit()
    res = apply_retention(conn, vacuum=False)
    assert res["applied"] == 0 and res["rows_after"] == 1
