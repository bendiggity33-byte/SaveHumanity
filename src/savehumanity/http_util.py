"""Stdlib HTTP with retry/backoff. No third-party deps required."""
from __future__ import annotations
import json, time, urllib.request, urllib.error
from typing import Any

UA = "SaveHumanity-Research/0.1 (+https://github.com/bendiggity33-byte/SaveHumanity)"

def fetch_json(url: str, timeout: float = 20.0, retries: int = 3, headers: dict | None = None) -> tuple[Any, dict]:
    """Return (parsed_json_or_None, meta). meta: {status, error, fetched_at_epoch, url}."""
    meta: dict[str, Any] = {"url": url, "fetched_at_epoch": time.time(), "status": None, "error": None}
    h = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
                meta["status"] = r.status
                return json.loads(body.decode("utf-8", "replace")), meta
        except urllib.error.HTTPError as e:
            meta["status"] = e.code; meta["error"] = f"HTTP {e.code}: {e.reason}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(min(2 ** attempt * 2, 30)); continue
            return None, meta
        except Exception as e:  # DNS/TLS/blocked egress etc.
            meta["error"] = f"{type(e).__name__}: {e}"
            if attempt < retries - 1:
                time.sleep(min(2 ** attempt * 2, 30)); continue
            return None, meta
    return None, meta

def fetch_bytes(url: str, timeout: float = 30.0, headers: dict | None = None) -> tuple[bytes | None, dict]:
    meta: dict[str, Any] = {"url": url, "fetched_at_epoch": time.time(), "status": None, "error": None}
    h = {"User-Agent": UA, **(headers or {})}
    try:
        req = urllib.request.Request(url, headers=h)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            meta["status"] = r.status
            return r.read(), meta
    except Exception as e:
        meta["error"] = f"{type(e).__name__}: {e}"
        return None, meta
