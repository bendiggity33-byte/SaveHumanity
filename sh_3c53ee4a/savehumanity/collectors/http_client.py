"""Minimal official-source HTTP client (stdlib urllib) with UA + provenance."""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from .provenance import Provenance, make_provenance

USER_AGENT = "SaveHumanity-Research/0.1 (session arena-3c53ee4a; contact: via github.com/bendiggity33-byte/SaveHumanity)"


class CollectorError(RuntimeError):
    pass


def fetch_bytes(url: str, *, headers: dict | None = None, timeout: int = 30) -> tuple[bytes, Provenance]:
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json, text/html, application/pdf, */*"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return raw, make_provenance(url, raw, resp.status)
    except urllib.error.HTTPError as e:
        raise CollectorError(f"HTTP {e.code} fetching {url}") from e
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise CollectorError(f"Network failure fetching {url}: {e}") from e


def fetch_json(url: str, *, headers: dict | None = None, timeout: int = 30) -> tuple[dict, Provenance]:
    raw, prov = fetch_bytes(url, headers=headers, timeout=timeout)
    try:
        return json.loads(raw.decode("utf-8", "replace")), prov
    except ValueError as e:
        raise CollectorError(f"Non-JSON payload from {url} (sha256={prov.sha256[:12]}...)") from e
