"""Turn 8: store DB persistence (gitignore regression guard), settled-market
outcome joins for OOS scoring without lookahead rows, and sealed-pick
settlement selection."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.collectors.provenance import Provenance
from savehumanity.engine.weather_candidates import pending_settlements
from savehumanity.engine.weather_live import track_weather
from savehumanity.models import MarketQuote

PACK = Path(__file__).resolve().parent.parent


def _prov():
    return Provenance(source_url="https://api.weather.gov/gridpoints/LOT/1,1/forecast/hourly",
                      retrieved_at="2026-12-26T00:00:00Z", sha256="x", http_status=200, official=True)


def _market(**kw):
    base = dict(ticker="HIGHCHI-26DEC26-T32",
                title="Will Chicago high temperature be above 32° on Dec 26?",
                category="Weather", series_ticker="HIGHCHI",
                yes_bid=0.40, yes_ask=0.44)
    base.update(kw)
    return MarketQuote(**base)


def _hourly(temp):
    return [{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": temp, "pop_pct": 10}]


class TestDbPersistenceGuard(unittest.TestCase):
    def test_store_db_not_gitignored(self):
        text = (PACK / ".gitignore").read_text(encoding="utf-8")
        self.assertNotIn("data/runtime/*.db\n", text)
        self.assertIn("savehumanity.db is TRACKED", text)


class TestOutcomeJoin(unittest.TestCase):
    def test_settled_outcome_scores_without_lookahead_row(self):
        q = _market()
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            s1 = track_weather([q], {}, snap,
                               fetch_fn=lambda lat, lon: (_hourly(38), _prov()))
            self.assertEqual(s1["model_probs_tracked"], 1)
            self.assertEqual(s1["oos_weather"]["n"], 0)
            # Market has since settled and dropped out of the open scan; it is
            # supplied only via outcome_markets with result=yes.
            settled_q = _market(result="yes", status="settled")
            s2 = track_weather([], {}, snap,
                               fetch_fn=lambda lat, lon: (_hourly(38), _prov()),
                               outcome_markets=[settled_q])
            self.assertEqual(s2["model_probs_tracked"], 0)   # no lookahead row written
            self.assertEqual(s2["weather_markets"], 0)       # not counted as seen
            self.assertEqual(s2["oos_weather"]["n"], 1)      # but scored OOS
            rows = (base / "model_probs.jsonl").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(rows), 1)                   # still just the original row


class TestPendingSettlements(unittest.TestCase):
    def test_selection(self):
        sealed = [
            {"ticker": "A", "pick_sha256": "h1"},
            {"ticker": "B", "pick_sha256": "h2"},   # unresolved
            {"ticker": "C", "pick_sha256": "h3"},   # already settled-verified
            {"ticker": "D"},                        # malformed: no hash
        ]
        out = pending_settlements(sealed, {"A": "yes", "C": "no"}, {"h3"})
        self.assertEqual([p["ticker"] for p in out], ["A"])


class TestRateLimitRetry(unittest.TestCase):
    def _client(self, responses):
        from savehumanity.config import Config
        from savehumanity.kalshi.client import KalshiDemoClient, KalshiError
        calls = {"n": 0}
        seq = list(responses)
        def fake(method, url, headers, payload):
            calls["n"] += 1
            return seq.pop(0) if seq else (200, b"{}")
        return KalshiDemoClient(Config(), transport=fake), calls, KalshiError

    def test_get_429_retried_then_succeeds(self):
        import savehumanity.kalshi.client as kc
        orig_sleep = kc.time.sleep
        kc.time.sleep = lambda s: None
        try:
            client, calls, _ = self._client([(429, b"slow down"), (429, b"slow down"), (200, b'{"markets": []}')])
            out = client.list_markets(limit=1)
            self.assertEqual(out, {"markets": []})
            self.assertEqual(calls["n"], 3)
        finally:
            kc.time.sleep = orig_sleep

    def test_post_429_never_retried(self):
        import savehumanity.kalshi.client as kc
        from savehumanity.config import Config
        orig_sleep = kc.time.sleep
        kc.time.sleep = lambda s: None
        try:
            client, calls, KalshiError = self._client([(429, b"slow down")])
            with self.assertRaises(KalshiError):
                # auth=False isolates the retry guard (signing needs a real key,
                # covered by test_kalshi_and_ledger's order-path tests).
                client._request("POST", "/portfolio/events/orders", auth=False, body={})
            self.assertEqual(calls["n"], 1)
        finally:
            kc.time.sleep = orig_sleep

    def test_get_429_exhaustion_raises(self):
        import savehumanity.kalshi.client as kc
        orig_sleep = kc.time.sleep
        kc.time.sleep = lambda s: None
        try:
            client, calls, KalshiError = self._client([(429, b"x"), (429, b"x"), (429, b"x")])
            with self.assertRaises(KalshiError):
                client.list_markets(limit=1)
            self.assertEqual(calls["n"], 3)  # 1 initial + 2 retries, then fail loud
        finally:
            kc.time.sleep = orig_sleep


if __name__ == "__main__":
    unittest.main()
