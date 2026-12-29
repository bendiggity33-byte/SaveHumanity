"""Isolated regressions (session b682dfa8, claim #361):

1. scripts/verify_no_secrets.py flags *real* key material and production
   hosts in non-test code, while ignoring placeholder fixtures and the
   negative tests that prove production URLs are refused.
2. KalshiClient.place_order fails closed on contradictory live-trading
   intent (allow_live_trading=True while ALLOW_REAL_MONEY=False) and sends
   nothing to the transport; ordinary demo orders still work.

All offline: mock transport only, never contacts Kalshi.
"""
from __future__ import annotations

import base64
import importlib.util
import os
from pathlib import Path

import pytest

from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "verify_no_secrets", ROOT / "scripts" / "verify_no_secrets.py")
vns = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vns)


def _real_pem() -> str:
    body = base64.b64encode(os.urandom(256)).decode()
    lines = "\n".join(body[i:i + 64] for i in range(0, len(body), 64))
    return f"-----BEGIN PRIVATE KEY-----\n{lines}\n-----END PRIVATE KEY-----\n"


def test_scanner_flags_real_private_key_block(tmp_path):
    p = tmp_path / "leaked.py"
    p.write_text("KEY = '''" + _real_pem() + "'''\n")
    findings = vns.scan_file(p)
    assert any("private-key block" in f for f in findings), findings


def test_scanner_ignores_placeholder_pem(tmp_path):
    p = tmp_path / "fixture.py"
    p.write_text('PEM = "-----BEGIN PRIVATE KEY-----\\nsecret-one\\n-----END PRIVATE KEY-----"\n')
    findings = vns.scan_file(p)
    assert not any("private-key block" in f for f in findings), findings


def test_scanner_flags_production_host_in_code_but_not_in_tests(tmp_path):
    code = tmp_path / "client.py"
    code.write_text('BASE = "https://external-api.kalshi.com/trade-api/v2"\n')
    assert any("production Kalshi API host" in f for f in vns.scan_file(code))

    neg = tmp_path / "tests" / "test_refusal.py"
    neg.parent.mkdir()
    neg.write_text('URLS = ["https://external-api.kalshi.com/trade-api/v2"]  # must be refused\n')
    assert not any("production Kalshi API host" in f for f in vns.scan_file(neg))


def test_scanner_allows_demo_hosts_and_docs(tmp_path):
    p = tmp_path / "notes.py"
    p.write_text(
        'DEMO = "https://external-api.demo.kalshi.co/trade-api/v2"\n'
        'DOCS = "https://docs.kalshi.com/getting_started/api_keys"\n'
    )
    assert vns.scan_file(p) == []


def test_client_refuses_live_intent_under_demo_policy():
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport, allow_live_trading=True)
    with pytest.raises(KalshiError, match="ALLOW_REAL_MONEY"):
        client.place_order(ticker="KXTEST-25", action="buy", side="yes",
                           count=1, yes_price_cents=50,
                           client_order_id="must-not-send-b682dfa8")
    assert not any(call[0] == "POST" for call in transport.calls)


def test_demo_order_still_places_with_default_flags():
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)  # allow_live_trading=False (default)
    resp = client.place_order(ticker="KXTEST-25", action="buy", side="yes",
                              count=1, yes_price_cents=50,
                              client_order_id="demo-ok-b682dfa8")
    assert resp.get("order")
    assert any(call[0] == "POST" for call in transport.calls)
