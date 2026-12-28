"""Offline tests for the CreateOrder V2 body builder. No network, no orders.

Rules checked here come from docs.kalshi.com quick_start_create_order.md and order_direction.md
(verified 2026-12-28): bid = buy YES / sell NO; ask = buy NO / sell YES; price in YES terms, dollar string.
"""
import unittest

from src.kalshi_client import KalshiClient, KalshiError, build_order_body


class TestBuildOrderBody(unittest.TestCase):
    def test_book_side_mapping(self):
        self.assertEqual(build_order_body("T", "buy", "yes", 1, 0.4, "a1")["side"], "bid")
        self.assertEqual(build_order_body("T", "sell", "no", 1, 0.4, "a1")["side"], "bid")
        self.assertEqual(build_order_body("T", "buy", "no", 1, 0.4, "a1")["side"], "ask")
        self.assertEqual(build_order_body("T", "sell", "yes", 1, 0.4, "a1")["side"], "ask")

    def test_price_and_count_are_strings_in_yes_terms(self):
        b = build_order_body("KX-T", "buy", "no", 3, 0.4, "pick_01")
        self.assertEqual(b["price"], "0.4000")
        self.assertEqual(b["count"], "3.00")
        self.assertEqual(b["time_in_force"], "good_till_canceled")
        self.assertEqual(b["self_trade_prevention_type"], "taker_at_cross")
        self.assertEqual(b["client_order_id"], "pick_01")

    def test_rejects_bad_inputs_before_sending(self):
        bad = [
            dict(action="buy", side="maybe", count=1, yes_price_dollars=0.4, client_order_id="x"),
            dict(action="buy", side="yes", count=0, yes_price_dollars=0.4, client_order_id="x"),
            dict(action="buy", side="yes", count=True, yes_price_dollars=0.4, client_order_id="x"),
            dict(action="buy", side="yes", count=1, yes_price_dollars=0, client_order_id="x"),
            dict(action="buy", side="yes", count=1, yes_price_dollars=1, client_order_id="x"),
            dict(action="buy", side="yes", count=1, yes_price_dollars="abc", client_order_id="x"),
            dict(action="buy", side="yes", count=1, yes_price_dollars=0.4, client_order_id="bad id!"),
            dict(action="buy", side="yes", count=1, yes_price_dollars=0.4, client_order_id="x" * 65),
        ]
        for kw in bad:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                build_order_body("T", **kw)

    def test_legacy_helpers_fail_loudly(self):
        # the methods are plain functions on the class; they must raise before any network use
        with self.assertRaises(KalshiError):
            KalshiClient.place_market_order(object.__new__(KalshiClient), "T", side="yes", count=1)
        with self.assertRaises(KalshiError):
            KalshiClient.place_limit_order(object.__new__(KalshiClient), "T", "yes", 1, 40)


class _Capture:
    def __init__(self):
        self.urls = []

    def __call__(self, req, timeout=None):
        self.urls.append((req.get_method(), req.full_url))
        raise RuntimeError("offline test: no request is sent")


class TestHostRouting(unittest.TestCase):
    def _urls(self, fn):
        cap = _Capture()
        c = KalshiClient(key_id="", private_key_b64="", opener=cap)
        try:
            fn(c)
        except Exception:
            pass
        return cap.urls

    def test_get_uses_read_host_and_post_delete_use_trading_host(self):
        get = self._urls(lambda c: c.get("/portfolio/balance"))
        self.assertEqual(get[0], ("GET", "https://external-api-read.demo.kalshi.co/trade-api/v2/portfolio/balance"))
        post = self._urls(lambda c: c.place_order("T", "buy", "yes", 1, 0.4, "pick_1"))
        self.assertEqual(post[0], ("POST", "https://external-api.demo.kalshi.co/trade-api/v2/portfolio/events/orders"))
        dele = self._urls(lambda c: c.cancel_order("abc"))
        self.assertEqual(dele[0], ("DELETE", "https://external-api.demo.kalshi.co/trade-api/v2/portfolio/events/orders/abc"))


if __name__ == "__main__":
    unittest.main()
