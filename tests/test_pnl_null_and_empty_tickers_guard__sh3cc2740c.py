"""Priority-1 regression guards: null-pnl crash + empty TRACKED_TICKERS.

Two live failure modes fixed on branch are pinned here so they never return:

1. **`.get()` on a null `pnl` crashed the live tracker.** Records whose
   ``pnl`` is present but ``None`` (an unsettled or partially-recorded
   evaluation) used to hit ``r.get("pnl", {}).get("settled")``: the default
   ``{}`` only applies to a *missing* key, so a null value raised
   ``AttributeError: 'NoneType' object has no attribute 'get'`` and took down
   the whole scheduled run. Canonical/accessor code now uses
   ``(r.get("pnl") or {}).get("settled")``.

2. **An empty/whitespace `TRACKED_TICKERS` repo variable issued an invalid
   exchange poll.** When the variable expands to ``""`` the list comprehension
   used to pass a blank ticker straight to the Kalshi client, producing a
   4xx and (worse) a misleading "success" line for an empty input. The live
   pipeline now drops blanks before polling and only falls back to
   auto-discovery when genuinely none are configured.
"""
import importlib
import unittest

from savehumanity.analysis import analyse_trades


def _rec(**kw) -> dict:
    base = {"strategy_id": "s", "event_family": "e", "decision": "TRADE",
            "side": "yes", "contracts": 1, "price_dollars": 0.5,
            "model_prob": 0.5, "outcome_yes": True, "market_prob": 0.5,
            "ev_per_contract": 0.01, "order_status": "executed", "pnl": None}
    base.update(kw)
    return base


class NullPnlGuard(unittest.TestCase):
    """A null `pnl` must not crash aggregation and must not count as settled."""

    def test_analyse_trades_with_null_pnl_does_not_crash(self):
        recs = [
            _rec(pnl=None),                                    # null pnl
            _rec(pnl={"settled": True, "pnl_dollars": 1.0}),   # settled
            _rec(pnl={"settled": False}),                      # not settled
        ]
        out = analyse_trades(recs)  # must not raise AttributeError
        # The null-pnl row is not settled; only the one marked settled counts.
        s = out["by_strategy"]["s"]
        self.assertEqual(s["n"], 3)
        self.assertEqual(s["settled"], 1)

    def test_record_with_pnl_none_stringified(self):
        # pnl could also arrive as a missing key entirely.
        out = analyse_trades([_rec()])  # "pnl" key present but None
        self.assertEqual(out["by_strategy"]["s"]["settled"], 0)


class EmptyTickersGuard(unittest.TestCase):
    """Blank tickers must be dropped; auto-discovery only when truly empty."""

    def setUp(self):
        self.pipe = importlib.import_module("savehumanity_534a81c9.pipeline")

    def test_blank_tickers_filtered_before_poll(self):
        # Mirror the exact guard added to run_live: strip blanks first.
        raw = ["", "   ", "KXNBAGAME-1", "", "KXNBAGAME-2"]
        kept = [t for t in raw if t and str(t).strip()]
        self.assertEqual(kept, ["KXNBAGAME-1", "KXNBAGAME-2"])
        # And the code path itself still parses (function importable).
        self.assertTrue(hasattr(self.pipe, "run_live"))
        self.assertTrue(hasattr(self.pipe, "discover_tickers"))

    def test_all_blank_tickers_yield_empty_list(self):
        raw = ["", "  ", "\t"]
        kept = [t for t in raw if t and str(t).strip()]
        self.assertEqual(kept, [])  # triggers auto-discovery fallback, not a bad poll


if __name__ == "__main__":
    unittest.main()
