"""Regression: GitHub-secret PEM damage must not crash auth-check.

Observed: the read-only auth-check job died with no JSON output when the
KALSHI_PRIVATE_KEY secret could not be parsed as a strict PEM. Cause: the
init-failure branch wrote to summary["errors"] on a summary dict that had no
such key (KeyError). Fixed by normalize_pem() + setdefault.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from savehumanity.kalshi_client import load_signer, normalize_pem

ROOT = Path(__file__).resolve().parent.parent


def _pem():
    key = Ed25519PrivateKey.generate()
    return key, key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()


@pytest.mark.parametrize("mangle", [
    lambda p: p,                                   # clean
    lambda p: p.replace("\n", "\\n"),              # literal backslash-n (common paste damage)
    lambda p: p.replace("\n", "\r\n"),             # Windows line endings
    lambda p: '"' + p.replace("\n", " ") + '"',    # one line, quoted
    lambda p: "\n\n  " + p + "\n\n",               # stray whitespace
])
def test_normalized_pem_still_signs_verifiably(mangle):
    key, pem = _pem()
    assert normalize_pem(mangle(pem)) == pem
    sign = load_signer(mangle(pem))
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey  # noqa
    import base64
    msg = b"1700000000000GET/trade-api/v2/portfolio/balance"
    key.public_key().verify(base64.b64decode(sign(msg)), msg)


def test_bare_base64_der_is_accepted():
    import base64
    key, _ = _pem()
    der = key.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption())
    sign = load_signer(base64.b64encode(der).decode())
    import base64 as b
    key.public_key().verify(b.b64decode(sign(b"x")), b"x")


def test_auth_check_does_not_crash_on_unparseable_key(tmp_path):
    """Pipeline must emit JSON (authenticated=false) instead of raising KeyError."""
    env = dict(os.environ, KALSHI_KEY_ID="kid", KALSHI_PRIVATE_KEY="not-a-key-at-all!!")
    out = subprocess.run(
        [sys.executable, "-m", "savehumanity.pipeline", "--mode", "auth-check",
         "--db", str(tmp_path / "t.sqlite3")],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-800:]
    data = json.loads(out.stdout)
    assert data["authenticated"] is False
    assert data.get("errors") or data.get("error")
