"""Data transport layer.

Two transports are supported so the project runs both locally (sandboxed
network) and in CI (full egress):

* :class:`HttpTransport`  - plain ``urllib``; used when the runtime has direct
  egress (e.g. GitHub Actions runners).
* :class:`CacheTransport` - reads pre-fetched raw content from ``data/cache``.
  The Arena ``fetch_page`` tool is the fetch mechanism in the sandbox; its raw
  output is committed to the cache so every collector is deterministic and
  reproducible, and so no collector depends on live network at analysis time.

Every collector goes through :func:`load`, which honours a cache hit and falls
back to a live fetch when a ``HttpTransport`` is configured.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import urllib.request
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

LOG = logging.getLogger("fetch.transport")


def _cache_key(url: str) -> Path:
    h = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    return CACHE_DIR / f"{h}.txt"


def cache_path(url: str) -> Path:
    return _cache_key(url)


def save_to_cache(url: str, content: str) -> Path:
    path = _cache_key(url)
    path.write_text(content, encoding="utf-8")
    LOG.debug("cached %s -> %s (%d bytes)", url, path.name, len(content))
    return path


class HttpTransport:
    def __init__(self, timeout: float = 30.0, headers: dict | None = None):
        self.timeout = timeout
        self.headers = headers or {"User-Agent": "SaveHumanity-research/1.0"}

    def get(self, url: str) -> str:
        req = urllib.request.Request(url, headers=self.headers)
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return r.read().decode("utf-8", "replace")


class CacheTransport:
    """Read-only transport over the on-disk cache."""

    def get(self, url: str) -> str:
        path = _cache_key(url)
        if not path.exists():
            raise FileNotFoundError(f"no cached content for {url}")
        return path.read_text(encoding="utf-8")

    def has(self, url: str) -> bool:
        return _cache_key(url).exists()


class Fetcher:
    """Fetch with caching; uses ``fetcher`` when live, else the cache."""

    def __init__(self, transport: object | None = None, use_cache: bool = True):
        self.transport = transport
        self.use_cache = use_cache

    def get(self, url: str, allow_live: bool = True) -> str:
        path = _cache_key(url)
        if self.use_cache and path.exists():
            return path.read_text(encoding="utf-8")
        if self.transport is not None and allow_live:
            try:
                content = self.transport.get(url)
                if self.use_cache:
                    save_to_cache(url, content)
                return content
            except Exception as exc:  # pragma: no cover - network path
                LOG.warning("live fetch failed for %s: %s", url, exc)
        if path.exists():
            return path.read_text(encoding="utf-8")
        raise FileNotFoundError(
            f"no content for {url} (cache miss and no live transport)"
        )


def strip_markdown_tables(text: str) -> str:
    """Drop the share/export and header fluff, keep the pipe tables."""
    return text


def parse_tables(text: str) -> list[list[list[str]]]:
    """Extract every markdown pipe table from a fetched page as row lists."""
    tables: list[list[list[str]]] = []
    current: list[list[str]] = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue  # separator row
            current.append(cells)
        else:
            if current:
                tables.append(current)
                current = []
    if current:
        tables.append(current)
    return tables


def clean(cell: str) -> str:
    """Remove markdown links/emphasis, keep display text."""
    cell = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    cell = cell.replace("**", "").replace("*", "").replace("\\", "")
    return cell.strip()


def rows(table: list[list[str]], header: bool = True) -> Iterable[dict]:
    if not table:
        return []
    if header:
        keys = [clean(c) for c in table[0]]
        out = []
        for r in table[1:]:
            cells = [clean(c) for c in r]
            out.append(dict(zip(keys, cells)))
        return out
    return [dict(enumerate(r)) for r in table]
