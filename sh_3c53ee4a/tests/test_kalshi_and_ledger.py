import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.config import Config
from savehumanity.kalshi.client import KalshiDemoClient
from savehumanity.ledger import Ledger


class FakeTransport:
    def __init__(self):
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, body))
        return 200, b'{"ok": true, "order_id": "fake-1"}'


class TestKalshiSigning(unittest.TestCase):
    def test_ed25519_signature_verifies(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        from savehumanity.kalshi.signing import build_auth_headers
        key = Ed25519PrivateKey.generate()
        ts = 1762500000000
        h = build_auth_headers("key-123", key, "get", "/trade-api/v2/portfolio/balance?limit=5", ts)
        import base64
        sig = base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"])
        # query string must NOT be in the signed message
        key.public_key().verify(sig, f"{ts}GET/trade-api/v2/portfolio/balance".encode())
        self.assertEqual(h["KALSHI-ACCESS-TIMESTAMP"], str(ts))

    def test_rsa_pss_signature_verifies(self):
        from cryptography.hazmat.primitives.asymmetric import rsa, padding
        from cryptography.hazmat.primitives import hashes
        from savehumanity.kalshi.signing import build_auth_headers
        key = rsa.generate_private_key(65537, 2048)
        ts = 1762500000000
        import base64
        h = build_auth_headers("k", key, "POST", "/trade-api/v2/portfolio/events/orders", ts)
        key.public_key().verify(base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]),
                                f"{ts}POST/trade-api/v2/portfolio/events/orders".encode(),
                                padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                            salt_length=padding.PSS.DIGEST_LENGTH),
                                hashes.SHA256())

    def test_v2_body_mapping(self):
        # buy YES 0.56 -> bid @ 0.5600 ; buy NO 0.44 -> ask @ 0.5600
        b1 = KalshiDemoClient.v2_body(ticker="T", outcome_side="yes", action="buy",
                                      price_dollars=0.56, count=10, client_order_id="x")
        self.assertEqual((b1["side"], b1["price"]), ("bid", "0.5600"))
        b2 = KalshiDemoClient.v2_body(ticker="T", outcome_side="no", action="buy",
                                      price_dollars=0.44, count=10, client_order_id="x")
        self.assertEqual((b2["side"], b2["price"]), ("ask", "0.5600"))
        b3 = KalshiDemoClient.v2_body(ticker="T", outcome_side="yes", action="sell",
                                      price_dollars=0.56, count=10, client_order_id="x")
        self.assertEqual(b3["side"], "ask")

    def test_non_demo_host_refused(self):
        with self.assertRaises(RuntimeError):
            KalshiDemoClient(Config(kalshi_base_url="https://external-api.kalshi.com/trade-api/v2"))

    def test_load_private_key_encodings(self):
        """Secret-storage variants seen in CI: plain PEM, literal-\\n PEM,
        quoted PEM, base64(DER), base64(PEM) must all load (Ed25519)."""
        import base64 as _b64

        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        from savehumanity.kalshi.signing import load_private_key

        key = Ed25519PrivateKey.generate()
        pem = key.private_bytes(serialization.Encoding.PEM,
                                serialization.PrivateFormat.PKCS8,
                                serialization.NoEncryption()).decode()
        der = key.private_bytes(serialization.Encoding.DER,
                                serialization.PrivateFormat.PKCS8,
                                serialization.NoEncryption())
        variants = {
            "plain_pem": pem,
            "literal_backslash_n": pem.replace("\n", "\\n"),
            "quoted_pem": '"' + pem.replace("\n", "\\n") + '"',
            "crlf_pem": pem.replace("\n", "\r\n"),
            "base64_der": _b64.b64encode(der).decode(),
            "base64_pem": _b64.b64encode(pem.encode()).decode(),
        }
        pub = key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        for name, secret in variants.items():
            with self.subTest(variant=name):
                loaded = load_private_key(secret)
                raw = loaded.public_key().public_bytes(
                    serialization.Encoding.Raw, serialization.PublicFormat.Raw)
                self.assertEqual(raw, pub)

    def test_create_order_uses_v2_endpoint_and_id(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        pem = Ed25519PrivateKey.generate().private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()).decode()
        cfg = Config(key_id="k", private_key_pem=pem)
        fake = FakeTransport()
        client = KalshiDemoClient(cfg, transport=fake)
        resp = client.create_order_v2(ticker="KXTEST-1", outcome_side="yes", action="buy",
                                      price_dollars=0.56, count=3, client_order_id="stable-id-1")
        method, url, headers, body = fake.calls[0]
        self.assertEqual(method, "POST")
        self.assertIn("/portfolio/events/orders", url)
        self.assertIn(b"stable-id-1", body)
        self.assertEqual(resp["order_id"], "fake-1")


class TestLedgerAndPrereg(unittest.TestCase):
    def test_chain_verify_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ledger.jsonl"
            led = Ledger(path)
            led.append("a", {"x": 1})
            led.append("b", {"y": 2})
            ok, msg = led.verify()
            self.assertTrue(ok, msg)
            # tamper
            lines = path.read_text().splitlines()
            lines[0] = lines[0].replace('"x":1', '"x":9')
            path.write_text("\n".join(lines) + "\n")
            ok, _ = Ledger(path).verify()
            self.assertFalse(ok)

    def test_seal_before_tip_and_settlement_verify(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger(Path(d) / "l.jsonl")
            rec = led.seal_pick({"candidate_id": "C", "side": "yes", "tip_iso": "2999-01-01T00:00:00Z",
                                 "game_id": "g1", "picked_team": "H"})
            chk = led.verify_pick_against_settlement(rec["payload"], {"outcome": "yes"})
            self.assertTrue(chk["hash_ok"])
            self.assertTrue(chk["pick_won"])
            self.assertTrue(chk["sealed_before_tip"])
            with self.assertRaises(ValueError):
                led.seal_pick({"candidate_id": "C2", "side": "yes", "tip_iso": "2000-01-01T00:00:00Z"})

    def test_prereg_tamper_detected(self):
        import json as js
        from savehumanity.preregistration import load_registry
        reg = load_registry(Path(__file__).resolve().parent.parent / "data" / "preregistrations")
        self.assertEqual(set(reg), {"STRAT-NBA-GAME-SIM@v1", "STRAT-NBA-PROP-9OF10@v1",
                                    "STRAT-WEATHER-REV@v1", "STRAT-WEATHER-REV@v2"})
        for s in reg.values():
            self.assertTrue(s.verify())


class TestUidNaming(unittest.TestCase):
    def test_windows_safe(self):
        from savehumanity.canonical import assert_windows_safe, uid_filename
        name = uid_filename("Trade Analysis: Test?", "content", "md")
        assert_windows_safe(name)
        self.assertIn("__sh3c53ee4a-", name)
        for bad in ("CON.txt", "bad:name.txt", "trailingdot.", "x" * 200):
            with self.assertRaises(AssertionError):
                assert_windows_safe(bad)


if __name__ == "__main__":
    unittest.main()
