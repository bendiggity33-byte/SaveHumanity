"""Offline tests for the read-only fills fee check (sh22b68fa5, S31).

No network. A fake client records every request so the GET-only guarantee
is tested rather than assumed.
"""
import json
import sqlite3
from decimal import Decimal

import pytest

import savehumanity.fills_fee_check__sh22b68fa5 as ff


def _fill(**kw):
    base = {"fill_id": "f1", "order_id": "o1", "ticker": "KXNBAGAME-X", "action": "buy",
            "outcome_side": "yes", "is_taker": True, "count_fp": "100.00",
            "yes_price_dollars": "0.5000", "no_price_dollars": "0.5000",
            "fee_cost": "1.7500", "created_time": "2026-12-28T00:00:00Z",
            "subaccount_number": 7}
    base.update(kw)
    return base


def test_taker_fill_matches_official_centicent():
    r = ff.compare_fill(_fill())
    assert r["comparison"] == "TAKER_MATCH"
    assert r["fee_predicted_official"] == "1.7500"


def test_taker_round_up_example_matches():
    r = ff.compare_fill(_fill(count_fp="7.00", yes_price_dollars="0.3300", fee_cost="0.1084"))
    assert r["comparison"] == "TAKER_MATCH"


def test_one_centicent_below_ceiling_is_its_own_class_not_a_match():
    # Real demo fill (run 52246127649): 9 @ 0.36 -> raw 0.145152, ceiling 0.1452,
    # observed 0.1451 (floor). Exact-match must NOT absorb this.
    r = ff.compare_fill(_fill(count_fp="9.00", yes_price_dollars="0.3600", fee_cost="0.1451"))
    assert r["comparison"] == "TAKER_ONE_CENTICENT_BELOW"
    assert r["delta_vs_official"] == "-0.0001"
    assert r["matches_centicent"] is False


def test_one_centicent_above_ceiling_is_a_mismatch():
    r = ff.compare_fill(_fill(count_fp="9.00", yes_price_dollars="0.3600", fee_cost="0.1453"))
    assert r["comparison"] == "TAKER_MISMATCH"


def test_taker_mismatch_is_flagged():
    r = ff.compare_fill(_fill(fee_cost="0.2000"))
    assert r["comparison"] == "TAKER_MISMATCH"
    assert r["matches_centicent"] is False


def test_whole_cent_table_convention_is_accepted_but_labelled():
    # PDF prints whole cents: 100 @ $0.05 -> printed $0.34; formula 0.3325
    r = ff.compare_fill(_fill(count_fp="100.00", yes_price_dollars="0.0500", fee_cost="0.34"))
    assert r["comparison"] == "TAKER_MATCH_WHOLE_CENT"


def test_no_side_fee_is_computed_on_the_no_price():
    r = ff.compare_fill(_fill(outcome_side="no", yes_price_dollars="0.6000",
                              no_price_dollars="0.4000", count_fp="100.00",
                              fee_cost="1.6800"))
    # 0.07*100*0.40*0.60 = 1.68 (the NO price, not the YES price)
    assert r["price_dollars"] == "0.4000"
    assert r["comparison"] == "TAKER_MATCH"


def test_maker_zero_fee_is_consistent_with_default_multiplier_zero():
    r = ff.compare_fill(_fill(is_taker=False, fee_cost="0.0000"))
    assert r["comparison"] == "MAKER_FEE_ZERO"


def test_maker_nonzero_fee_reports_implied_multiplier():
    r = ff.compare_fill(_fill(is_taker=False, fee_cost="0.4375"))
    assert r["comparison"] == "MAKER_FEE_NONZERO"
    assert Decimal(r["implied_maker_multiplier"]) == Decimal("1.0000")


def test_zero_count_is_uncheckable_not_a_pass():
    r = ff.compare_fill(_fill(count_fp="0.00"))
    assert r["comparison"] == "UNCHECKABLE"


def test_sanitized_output_drops_subaccount_and_balances():
    r = ff.compare_fill(_fill())
    assert "subaccount_number" not in json.dumps(r)
    assert "balance" not in json.dumps(r).lower()


def test_summary_counts_roles_and_outcomes():
    rows = [ff.compare_fill(_fill()), ff.compare_fill(_fill(is_taker=False, fee_cost="0")),
            ff.compare_fill(_fill(fee_cost="0.2"))]
    s = ff.summarise(rows)
    assert s["n_fills"] == 3 and s["n_taker"] == 2 and s["n_maker"] == 1
    assert s["by_comparison"]["TAKER_MISMATCH"] == 1


class _FakeClient:
    def __init__(self, pages):
        self.pages = list(pages)
        self.calls = []

    def request(self, method, path, body=None, signed=True):
        self.calls.append((method, path, body))
        return self.pages.pop(0)


def test_fetch_fills_follows_cursor_and_only_issues_get():
    client = _FakeClient([{"fills": [_fill(fill_id="a")], "cursor": "c2"},
                          {"fills": [_fill(fill_id="b")], "cursor": ""}])
    fills = ff.fetch_fills(client)
    assert [f["fill_id"] for f in fills] == ["a", "b"]
    assert all(m == "GET" for m, _, _ in client.calls)
    assert client.calls[1][1].endswith("&cursor=c2")
    assert all("/portfolio/orders" not in p and "/events/orders" not in p
               for _, p, _ in client.calls)


def test_get_choke_point_refuses_nothing_but_uses_request_get():
    client = _FakeClient([{"fills": []}])
    ff._get(client, "/portfolio/fills?limit=1")
    assert client.calls == [("GET", "/portfolio/fills?limit=1", None)]


def test_db_linkage_counts_orders_with_and_without_fills(tmp_path):
    db = tmp_path / "x.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE trades (kalshi_order_id TEXT, source TEXT)")
    con.executemany("INSERT INTO trades VALUES (?,?)",
                    [("o1", "kalshi_demo"), ("o2", "kalshi_demo"), ("o3", "seed")])
    con.commit()
    con.close()
    link = ff.link_db_orders(db, [{"order_id": "o1"}])
    assert link == {"db_present": True, "db_demo_order_ids": 2,
                    "db_orders_with_fills": 1, "db_orders_without_fills": 1}


def test_main_without_secrets_writes_status_and_fetches_nothing(tmp_path, monkeypatch):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    monkeypatch.setattr(ff, "OUT_DIR", tmp_path)
    assert ff.main() == 0
    doc = json.loads((tmp_path / ff.OUT_NAME).read_text())
    assert doc["status"] == "SECRETS_ABSENT"
