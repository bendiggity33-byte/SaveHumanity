"""Regression: Kalshi REST signatures must cover the FULL path incl. /trade-api/v2.

Background: savehumanity/kalshi_client.py signed "/portfolio/balance" while the
request went to ".../trade-api/v2/portfolio/balance", so every signed call got
401 with valid credentials. This test verifies the signature against the exact
pre-sign text Kalshi documents: timestamp + METHOD + path_without_query.
"""
import base64
import time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from savehumanity.kalshi_client import KalshiClient


def _pem():
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    return key, pem


def _verify(pub, headers, method, full_path):
    msg = f"{headers['KALSHI-ACCESS-TIMESTAMP']}{method}{full_path}".encode()
    pub.verify(base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]), msg)  # raises if wrong


def test_signed_path_includes_api_prefix_and_strips_query():
    key, pem = _pem()
    c = KalshiClient(key_id="kid", private_key_pem=pem,
                     base_url="https://external-api.demo.kalshi.co/trade-api/v2")
    h = c._headers("GET", "/portfolio/orders?status=resting")
    _verify(key.public_key(), h, "GET", "/trade-api/v2/portfolio/orders")
    assert h["KALSHI-ACCESS-KEY"] == "kid"


def test_post_order_path_signed_with_prefix():
    key, pem = _pem()
    c = KalshiClient(key_id="kid", private_key_pem=pem,
                     base_url="https://demo-api.kalshi.co/trade-api/v2")
    h = c._headers("POST", "/portfolio/orders")
    _verify(key.public_key(), h, "POST", "/trade-api/v2/portfolio/orders")


def test_timestamp_is_milliseconds_and_recent():
    key, pem = _pem()
    c = KalshiClient(key_id="kid", private_key_pem=pem,
                     base_url="https://demo-api.kalshi.co/trade-api/v2")
    h = c._headers("GET", "/portfolio/balance")
    assert abs(int(h["KALSHI-ACCESS-TIMESTAMP"]) - time.time() * 1000) < 30_000
