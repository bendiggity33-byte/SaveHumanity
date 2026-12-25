#!/usr/bin/env python3
"""sh_030118ca read-only Kalshi demo authentication check.

Design (verified references: docs.kalshi.com/getting_started/api_environments,
/getting_started/quick_start_authenticated_requests, API Keys: api_keys):
  - Uses demo hosts ONLY: reads go to external-api-read.demo.kalshi.co,
    never production. Refuses non-demo origins and query strings.
  - At most two GETs per run: public GET /exchange/status, then a signed GET
    /portfolio/balance ONLY IF a complete credential pair is present.
  - No order/write endpoint exists anywhere in this file (test-enforced).
  - Keys are read ONLY from environment variables; never logged, never committed.

Exit codes:
  0  = public probe OK and NO credential pair found (auth NOT PROVEN) or auth PASSED
  2  = auth FAIL (signed probe rejected: bad key/timestamp/signature)
  3  = environment/network failure (public probe could not be completed)
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import time
import urllib.request
import urllib.error

DEMO_READ_HOST = "https://external-api-read.demo.kalshi.co"
DEMO_TRADE_HOST = "https://external-api.demo.kalshi.co"
DEMO_ALLOWED_HOSTS = {
    "external-api-read.demo.kalshi.co",
    "external-api.demo.kalshi.co",
    "demo-api.kalshi.co",           # legacy shared host (accepted)
}

MAX_GETS = 2


class ProbeError(Exception):
    pass


def _host_of(url: str) -> str:
    return url.split("//", 1)[1].split("/")[0]


def _assert_demo_only(url: str) -> None:
    host = _host_of(url)
    if host not in DEMO_ALLOWED_HOSTS:
        raise ProbeError(f"non-demo host refused: {host}")


def _http_get_json(url: str, headers: dict | None = None, timeout: int = 20) -> dict:
    _assert_demo_only(url)
    if "?" in url.split("://", 1)[1]:
        raise ProbeError("query string refused (sign only path)")
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body) if body else {}


def load_credentials():
    key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
    private_key = os.environ.get("KALSHI_PRIVATE_KEY", "").strip()
    if not key_id or not private_key:
        return None, None
    # sanitize: never write key material to logs
    return key_id, private_key


def sign_request(private_key_pem: str, method: str, path: str) -> str:
    """Sign `<timestamp><METHOD><path>` per Kalshi Ed25519 scheme.

    Ed25519 (RFC 8032); timestamp in MILLISECONDS; path WITHOUT query params.
    """
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
    except ImportError:
        raise ProbeError("cryptography package unavailable; cannot sign (install cryptography)")
    private_key = serialization.load_pem_private_key(
        private_key_pem.encode("utf-8"), password=None)
    if not isinstance(private_key, Ed25519PrivateKey):
        raise ProbeError("key is not Ed25519 (kalshi probe refuses non-Ed25519 keys; install matching client)")
    timestamp = str(int(time.time() * 1000))
    message = f"{timestamp}{method.upper()}{path}".encode("utf-8")
    sig = private_key.sign(message)
    return timestamp, base64.b64encode(sig).decode("utf-8")


def probe(public_only: bool = False) -> dict:
    report: dict = {"status": "NOT_CONFIGURED", "exchange_status": None,
                    "balance_probe": None, "errors": []}
    # 1. public read (always, even when unconfigured)
    try:
        exchange = _http_get_json(f"{DEMO_READ_HOST}/trade-api/v2/exchange/status")
        report["exchange_status"] = exchange
    except urllib.error.HTTPError as e:
        report["errors"].append(f"public probe HTTP {e.code}: {e.reason}")
        report["status"] = "NETWORK_FAILURE"
        return report
    except (urllib.error.URLError, TimeoutError, ProbeError) as e:
        report["errors"].append(f"public probe failed: {e}")
        report["status"] = "NETWORK_FAILURE"
        return report

    if public_only:
        return report

    key_id, private_key = load_credentials()
    if not key_id or not private_key:
        report["status"] = "NOT_CONFIGURED"
        report["errors"].append("missing KALSHI_KEY_ID and/or KALSHI_PRIVATE_KEY")
        return report

    # 2. signed balance read (read host; only if configured)
    try:
        path = "/trade-api/v2/portfolio/balance"
        timestamp, signature = sign_request(private_key, "GET", path)
        url = f"{DEMO_READ_HOST}{path}"
        headers = {
            "KALSHI-ACCESS-KEY": key_id,
            "KALSHI-ACCESS-TIMESTAMP": timestamp,
            "KALSHI-ACCESS-SIGNATURE": signature,
            "Accept": "application/json",
        }
        balance = _http_get_json(url, headers=headers)
        report["balance_probe"] = balance
        report["status"] = "AUTH_PASSED"
    except urllib.error.HTTPError as e:
        report["status"] = "AUTH_FAIL"
        report["errors"].append(f"signed probe HTTP {e.code}: {e.reason}")
    except (urllib.error.URLError, TimeoutError, ProbeError) as e:
        report["status"] = "AUTH_FAIL"
        report["errors"].append(f"signed probe failed: {type(e).__name__}: {e}")
    return report


def main() -> int:
    public_only = "--public-only" in sys.argv
    report = probe(public_only=public_only)
    # NEVER print key material; keep report sanitized
    print(json.dumps(report, indent=2, default=str))
    if report["status"] == "AUTH_FAIL":
        return 2
    if report["status"] == "NETWORK_FAILURE":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
