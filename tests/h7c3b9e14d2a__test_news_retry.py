"""Tests: news lookup retries transient failures instead of reporting no news.

Audit (2026-12-29): 414 of 4,244 moves recorded NEWS_FETCH_FAILED (503/429), so
the "sudden move + relevant news" study had almost no attributed events. A
rate-limited request is not evidence that no news exists.
"""
from __future__ import annotations

import sys
import urllib.error
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from savehumanity.price_tracker import _fetch_with_retry, google_news_rss

RSS = b"""<?xml version="1.0"?><rss><channel>
<item><title>Thunder storm back</title><link>https://example.com/a</link></item>
<item><title>Second item</title><link>https://example.com/b</link></item>
</channel></rss>"""


class _Resp:
    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_retries_then_succeeds_on_503(monkeypatch):
    calls = {"n": 0}

    def opener(req, timeout=None):
        calls["n"] += 1
        if calls["n"] < 3:
            raise urllib.error.HTTPError(req.full_url, 503, "unavailable", {}, None)
        return _Resp(RSS)

    body = _fetch_with_retry("https://x", attempts=3, backoff_s=0, opener=opener)
    assert body == RSS and calls["n"] == 3


def test_does_not_retry_permanent_404():
    calls = {"n": 0}

    def opener(req, timeout=None):
        calls["n"] += 1
        raise urllib.error.HTTPError(req.full_url, 404, "nope", {}, None)

    with pytest.raises(urllib.error.HTTPError):
        _fetch_with_retry("https://x", attempts=3, backoff_s=0, opener=opener)
    assert calls["n"] == 1, "a 404 will not become a 200 by asking again"


def test_exhausted_retries_raise_rather_than_claim_no_news():
    def opener(req, timeout=None):
        raise urllib.error.URLError("TLS closed")

    with pytest.raises(urllib.error.URLError):
        _fetch_with_retry("https://x", attempts=2, backoff_s=0, opener=opener)


def test_google_news_rss_parses_links(monkeypatch):
    import savehumanity.price_tracker as pt

    monkeypatch.setattr(pt, "_fetch_with_retry", lambda *a, **k: RSS)
    links = google_news_rss("NBA")
    assert links == ["https://example.com/a", "https://example.com/b"]
