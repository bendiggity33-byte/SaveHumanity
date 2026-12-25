"""Kalshi request signing, per official Kalshi documentation (retrieved
2026-12-25; https://docs.kalshi.com/getting_started/api_keys and
https://docs.kalshi.com/getting_started/quick_start_authenticated_requests):

  * Headers: KALSHI-ACCESS-KEY (key id), KALSHI-ACCESS-TIMESTAMP (ms since
    epoch, must be within 30 s of server clock), KALSHI-ACCESS-SIGNATURE
    (base64).
  * Signed message = timestamp + HTTP method + path WITHOUT query string,
    path from API root, e.g. "1703123456789GET/trade-api/v2/portfolio/balance".
  * Ed25519 keys (current default; the user's key type) sign the message
    directly. RSA keys use RSA-PSS with SHA-256, MGF1(SHA-256), salt length
    = digest length. The PEM header does NOT identify the key type, so we
    detect from the parsed key object.
"""
from __future__ import annotations

import base64


def build_auth_headers(key_id: str, private_key, method: str, path: str, timestamp_ms: int) -> dict:
    """private_key: cryptography Ed25519PrivateKey or RSAPrivateKey object."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ed25519, padding

    path_no_query = path.split("?")[0]
    message = f"{timestamp_ms}{method.upper()}{path_no_query}".encode("utf-8")
    if isinstance(private_key, ed25519.Ed25519PrivateKey):
        signature = private_key.sign(message)
    else:  # RSA-PSS SHA-256
        signature = private_key.sign(
            message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )
    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-TIMESTAMP": str(timestamp_ms),
        "KALSHI-ACCESS-SIGNATURE": base64.b64encode(signature).decode("utf-8"),
    }


def load_private_key(pem: str):
    """Load a PEM private key (Ed25519 PKCS#8 or RSA PKCS#1/PKCS#8)."""
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    if pem.strip().startswith("-----"):
        data = pem.encode("utf-8")
    else:
        # GitHub Actions secret may be stored base64-encoded or with literal \n
        text = pem.replace("\\n", "\n")
        try:
            data = text.encode("utf-8")
            load_pem_private_key(data, password=None)
            return load_pem_private_key(data, password=None)
        except Exception:
            data = base64.b64decode(pem)
    return load_pem_private_key(data, password=None)
