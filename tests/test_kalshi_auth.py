"""Offline tests for Kalshi request signing against docs.kalshi.com (API keys).

Each test signs a real request through KalshiClient.request with a fake opener,
captures the headers that would go on the wire, and verifies the signature with
the matching public key. No network is used.
"""
import base64
import unittest
import urllib.parse

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa

from src.kalshi_client import KalshiClient, load_private_key, sign_request


class _Resp:
    status = 200

    def __init__(self, body=b"{}"):
        self._b = body

    def read(self):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _Capture:
    def __init__(self):
        self.req = None

    def __call__(self, req, timeout=None):
        self.req = req
        return _Resp()


def _pem_ed25519():
    k = ed25519.Ed25519PrivateKey.generate()
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                          serialization.NoEncryption())
    return k, pem


def _pem_rsa():
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                          serialization.NoEncryption())
    return k, pem


class TestKalshiSigning(unittest.TestCase):
    def _call(self, pem: bytes, path="/portfolio/balance", params=None, key_id="test-key-id"):
        cap = _Capture()
        c = KalshiClient(key_id=key_id, private_key_b64=pem.decode(),
                         base_url="https://external-api.demo.kalshi.co/trade-api/v2", opener=cap)
        c.get(path, params=params)
        return cap.req

    def test_documented_header_names_are_used(self):
        _, pem = _pem_ed25519()
        req = self._call(pem)
        h = {k.upper(): v for k, v in req.headers.items()}
        self.assertEqual(h["KALSHI-ACCESS-KEY"], "test-key-id")
        self.assertIn("KALSHI-ACCESS-SIGNATURE", h)
        self.assertIn("KALSHI-ACCESS-TIMESTAMP", h)
        self.assertNotIn("KALSHI-SIGNATURE", h)
        self.assertNotIn("KALSHI-TIMESTAMP", h)

    def test_ed25519_signature_verifies_over_path_without_query(self):
        key, pem = _pem_ed25519()
        req = self._call(pem, params={"currency": "USD", "limit": 5})
        h = {k.upper(): v for k, v in req.headers.items()}
        ts = h["KALSHI-ACCESS-TIMESTAMP"]
        self.assertTrue(ts.isdigit() and len(ts) == 13, "timestamp must be milliseconds")
        msg = f"{ts}GET/trade-api/v2/portfolio/balance".encode()
        sig = base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"])
        key.public_key().verify(sig, msg)          # raises if the message differs
        self.assertNotIn("?", req.full_url.split("?")[0])

    def test_query_is_not_signed(self):
        key, pem = _pem_ed25519()
        req = self._call(pem, path="/portfolio/orders", params={"status": "filled"})
        h = {k.upper(): v for k, v in req.headers.items()}
        ts = h["KALSHI-ACCESS-TIMESTAMP"]
        key.public_key().verify(base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]),
                                f"{ts}GET/trade-api/v2/portfolio/orders".encode())
        with self.assertRaises(InvalidSignature):
            key.public_key().verify(base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]),
                                    f"{ts}GET/trade-api/v2/portfolio/orders?status=filled".encode())

    def test_rsa_pss_signature_verifies(self):
        key, pem = _pem_rsa()
        req = self._call(pem)
        h = {k.upper(): v for k, v in req.headers.items()}
        ts = h["KALSHI-ACCESS-TIMESTAMP"]
        key.public_key().verify(
            base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]),
            f"{ts}GET/trade-api/v2/portfolio/balance".encode(),
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )

    def test_pem_with_escaped_newlines_and_base64_pem_both_load(self):
        key, pem = _pem_ed25519()
        escaped = pem.decode().replace("\n", "\\n")
        self.assertIsInstance(load_private_key(escaped), ed25519.Ed25519PrivateKey)
        self.assertIsInstance(load_private_key(base64.b64encode(pem).decode()), ed25519.Ed25519PrivateKey)

    def test_raw_seed_and_bad_payloads(self):
        raw = ed25519.Ed25519PrivateKey.generate().private_bytes(
            serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
        self.assertIsInstance(load_private_key(base64.b64encode(raw).decode()), ed25519.Ed25519PrivateKey)
        with self.assertRaises(ValueError):
            load_private_key("not a key at all")
        with self.assertRaises(ValueError):
            load_private_key("")

    def test_unsigned_mode_sends_no_auth_headers(self):
        cap = _Capture()
        c = KalshiClient(key_id="", private_key_b64="", opener=cap,
                         base_url="https://external-api.demo.kalshi.co/trade-api/v2")
        c.ping()
        h = {k.upper() for k in cap.req.headers}
        self.assertFalse(any(k.startswith("KALSHI-ACCESS") for k in h))
        self.assertTrue(cap.req.full_url.endswith("/exchange/status"))

    def test_auth_check_uses_documented_balance_endpoint(self):
        cap = _Capture()
        _, pem = _pem_ed25519()
        c = KalshiClient(key_id="k", private_key_b64=pem.decode(), opener=cap,
                         base_url="https://external-api.demo.kalshi.co/trade-api/v2")
        c.auth_check()
        self.assertEqual(urllib.parse.urlsplit(cap.req.full_url).path, "/trade-api/v2/portfolio/balance")


if __name__ == "__main__":
    unittest.main()
