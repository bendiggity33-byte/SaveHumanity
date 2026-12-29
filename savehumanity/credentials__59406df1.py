"""Secure Kalshi credential handling + log redaction (session arena/59406df1).

This module hardens the *runtime* side of credential safety in the canonical
``savehumanity/`` tree. It complements issue #358 (a committed-file secret
scanner owned by another session) and does not touch that scope.

What it does
------------
* ``load_credentials`` — one place that reads ``KALSHI_KEY_ID`` /
  ``KALSHI_PRIVATE_KEY`` from the environment and never echoes key material
  (only structural info is reported).
* ``redact`` / ``RedactingFilter`` / ``install_redaction`` — a scrubber that
  strips any accidentally-logged secret (PEM private-key block, a
  ``KALSHI_PRIVATE_KEY=...`` assignment, a key id, or a vendor token such as
  ``ghp_``/``sk-``/``AKIA``) out of log records *before* it can reach
  ``cycle.log`` / ``dashboard_data.json``.
* ``assert_demo_only`` — fail-closed guard that refuses to touch live
  credentials if ``ALLOW_REAL_MONEY`` is ever enabled.
* ``load_signing_key`` — validates/loads the PEM into a signing object using
  the project's ``cryptography`` dependency (lazy import, so this module is
  importable even where the dependency is absent).

Demo-only, read-mostly. No network, no orders, no shared-state writes.
"""
from __future__ import annotations

import logging
import os
import re
from typing import Optional, Tuple

# --- structural markers (safe to emit) --------------------------------------
# The key-type prefix (EC/RSA/OPENSSH/…) is optional: both
# ``-----BEGIN PRIVATE KEY-----`` and ``-----BEGIN EC PRIVATE KEY-----`` match.
_PEM_BLOCK = re.compile(
    r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----.*?"
    r"-----END (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    re.S,
)
_PEM_HEADER = re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")
_KALSHI_PRIV_ASSIGN = re.compile(r"KALSHI_PRIVATE_KEY\s*=\s*['\"][^'\"]*")
_KEY_ID_ASSIGN = re.compile(r"KALSHI_KEY_ID\s*=\s*['\"][^'\"]*")

# Vendor token formats — same families the repo-wide guard already watches for
# in tests/test_no_secrets.py (defined independently to keep this module
# self-contained and avoid coupling to a single session's scope module).
_TOKEN_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]

_ENV_KEY_ID = "KALSHI_KEY_ID"
_ENV_PRIVATE_KEY = "KALSHI_PRIVATE_KEY"


class MissingCredential(RuntimeError):
    """Raised when a required credential is absent from the environment."""


class LiveTradingRefused(RuntimeError):
    """Raised when live/real-money trading appears to be enabled."""


# --------------------------------------------------------------------------- #
# Redaction                                                                   #
# --------------------------------------------------------------------------- #
def redact(text) -> str:
    """Return ``text`` with any secret material replaced by ``[REDACTED…]``.

    Handles ``str``; non-string inputs are stringified (secrets only ever
    appear as text, so this never leaks material). The logging filter leaves
    genuinely structured args (dicts, numbers) untouched anyway.
    """
    if not isinstance(text, str):
        try:
            text = str(text)
        except Exception:
            return text
    if not text:
        return text
    text = _PEM_BLOCK.sub("[REDACTED:PRIVATE_KEY]", text)
    text = _KALSHI_PRIV_ASSIGN.sub("KALSHI_PRIVATE_KEY='[REDACTED]'", text)
    text = _KEY_ID_ASSIGN.sub("KALSHI_KEY_ID='[REDACTED]'", text)
    for pat in _TOKEN_PATTERNS:
        text = pat.sub("[REDACTED:TOKEN]", text)
    return text


class RedactingFilter(logging.Filter):
    """Logging filter that scrubs secrets from every record it sees.

    Idempotent: redacted text contains no PEM blocks or token patterns, so a
    record processed by several handlers is safe to scrub more than once.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact(record.msg)
        if record.args:
            record.args = tuple(
                redact(a) if isinstance(a, str) else a for a in record.args
            )
        # Returning True keeps the record (scrubbed) in the stream.
        return True


_installed_loggers = set()


def install_redaction(logger: Optional[logging.Logger] = None) -> logging.Logger:
    """Attach ``RedactingFilter`` to ``logger`` (defaults to the root logger).

    Idempotent per logger object. Safe to call from any entry point; returns
    the logger it attached to.
    """
    target = logger if logger is not None else logging.getLogger()
    if target in _installed_loggers:
        return target
    target.addFilter(RedactingFilter())
    _installed_loggers.add(target)
    return target


# --------------------------------------------------------------------------- #
# Credential loading                                                          #
# --------------------------------------------------------------------------- #
def load_credentials(env: Optional[dict] = None, *, require: bool = True,
                     allow_dotenv: bool = False) -> Tuple[str, str]:
    """Load ``(key_id, private_key_pem)`` from the environment.

    Parameters
    ----------
    env:
        Mapping to read from (defaults to ``os.environ``). Passing a dict makes
        this testable without mutating process environment.
    require:
        If True (default), raise ``MissingCredential`` when either value is
        absent/empty. If False, return ``("", "")`` instead.
    allow_dotenv:
        If True, also read a ``.env`` file (stdlib-only, no new dependency) as a
        fallback for any variable not already present in ``env``.

    Returns
    -------
    (key_id, private_key_pem) — both strings, never the key material echoed.

    The private key is returned verbatim (it must be passed to the signer);
    callers must keep it out of logs. Use ``pem_info`` for safe diagnostics.
    """
    if env is None:
        env = os.environ
    if allow_dotenv:
        env = _with_dotenv(env)

    key_id = (env.get(_ENV_KEY_ID) or "").strip()
    pem = (env.get(_ENV_PRIVATE_KEY) or "").strip()

    if require and (not key_id or not pem):
        missing = [
            name for name, val in
            ((_ENV_KEY_ID, key_id), (_ENV_PRIVATE_KEY, pem)) if not val
        ]
        raise MissingCredential(
            "missing Kalshi demo credentials: " + ", ".join(missing)
        )
    return key_id, pem


def _with_dotenv(env: dict) -> dict:
    """Best-effort merge of a local ``.env`` file into ``env`` (no overwrite)."""
    import pathlib

    path = pathlib.Path(".env")
    if not path.is_file():
        return env
    merged = dict(env)
    try:
        for raw in path.read_text(errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and k not in merged:
                merged[k] = v
    except Exception:
        # Never let .env parsing break credential loading.
        return env
    return merged


def pem_info(pem: str) -> str:
    """Structural description of a PEM private key — never the key material.

    Returns the armor header (e.g. ``-----BEGIN PRIVATE KEY-----``) or a length
    summary for unarmored base64, so diagnostics/logs can confirm framing
    without leaking anything sensitive.
    """
    if not pem:
        return "(empty)"
    m = _PEM_HEADER.search(pem)
    if m:
        return m.group(0)
    body = re.sub(r"[^A-Za-z0-9+/=]", "", pem)
    if len(body) >= 80:
        return f"(unarmored base64 private key: {len(body)} chars)"
    return "(not a recognized PEM private key)"


# --------------------------------------------------------------------------- #
# Fail-closed guards                                                          #
# --------------------------------------------------------------------------- #
def assert_demo_only() -> None:
    """Refuse to operate if real-money trading is enabled anywhere in config.

    Defense-in-depth: even if a live key were somehow present, this blocks it
    while ``ALLOW_REAL_MONEY`` is True. No-op if the config symbol is absent.
    """
    try:
        from .config import ALLOW_REAL_MONEY  # local import keeps this stdlib-only
    except Exception:
        return
    if ALLOW_REAL_MONEY:
        raise LiveTradingRefused(
            "ALLOW_REAL_MONEY is enabled; refusing to load live credentials. "
            "This system is Kalshi DEMO only."
        )


def load_signing_key(pem: str):
    """Load a PEM private key into a signing object (lazy ``cryptography``).

    Supports Ed25519 / RSA / ECDSA — the key types Kalshi issues. Raises a
    clear error if ``cryptography`` is missing or the PEM is malformed. Never
    prints key material.
    """
    try:
        from cryptography.hazmat.primitives import serialization
    except ImportError as exc:  # pragma: no cover - exercised only w/o dep
        raise RuntimeError(
            "The 'cryptography' package is required to load the signing key. "
            "Install requirements.txt."
        ) from exc
    try:
        key = serialization.load_pem_private_key(
            pem.encode("utf-8"), password=None
        )
    except Exception as exc:
        raise RuntimeError(
            f"could not parse private key (header: {pem_info(pem)}; "
            f"error: {type(exc).__name__}). Re-copy the key from Kalshi demo "
            "API settings as a full PEM block."
        ) from exc
    return key


__all__ = [
    "MissingCredential",
    "LiveTradingRefused",
    "redact",
    "RedactingFilter",
    "install_redaction",
    "load_credentials",
    "pem_info",
    "assert_demo_only",
    "load_signing_key",
]
