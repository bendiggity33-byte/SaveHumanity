"""Regression (session arena/454d39a0, 2026-12-30): the actual-demo ROI headline
must count only exchange-confirmed P&L. Before this fix a closed trade whose exit
sell was never shown filled (committed DB ids 1, 2, 11, 21, 24) was headlined as
"actual demo ROI", mixing unconfirmed P&L into an actual figure.

Offline: temp DB only. No network, no credentials.
"""
import unittest
import tempfile
from pathlib import Path

from savehumanity import db as dbmod
from savehumanity import roi_rank__sh6cae3694 as roi_rank


def _make_db(path, closed_exit_reason):
    conn = dbmod.connect(path)
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,entry_reason,placed_at,kalshi_order_id,source,pnl_usd,settled_at,exit_reason,"
        "filled_contracts,fill_basis) VALUES('c1','KXT-1','yes',10,0.60,1,'S','closed','t',1,"
        "'oid-1','kalshi_demo',-1.25,2,?,NULL,NULL)", (closed_exit_reason,))
    conn.commit()
    conn.close()


class ActualHeadlineExcludesUnconfirmed(unittest.TestCase):
    def test_unconfirmed_exit_is_excluded_from_actual_headline(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "u.db"
            _make_db(p, "THESIS_INVALIDATED (legacy exit, no fill check)")
            payload = roi_rank.compute(p, None)
            h = payload["headline"]
            self.assertEqual(h["recorded_trades_n"], 0)
            self.assertEqual(h["unconfirmed_recorded_trades_n"], 1)
            self.assertAlmostEqual(h["unconfirmed_recorded_pnl_usd"], -1.25)
            self.assertIsNone(h["recorded_roi_pct"])

    def test_confirmed_exit_is_included(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.db"
            _make_db(p, "STOP (exit confirmed filled 10 @ 0.45, fee 0.00)")
            payload = roi_rank.compute(p, None)
            h = payload["headline"]
            self.assertEqual(h["recorded_trades_n"], 1)
            self.assertEqual(h["unconfirmed_recorded_trades_n"], 0)
            self.assertAlmostEqual(h["recorded_pnl_usd"], -1.25)


if __name__ == "__main__":
    unittest.main()
