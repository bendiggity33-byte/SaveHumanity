"""Canonical injury-report integrity — DEFECT #134, session sh909f6a0c.

All 40 archived 'PDFs' were Next.js HTML landing pages (0% %PDF magic);
the real ak-static.cms.nba.com PDF URLs live in __NEXT_DATA__.
These tests pin: magic validation, __NEXT_DATA__ extraction, latest-PDF
selection (incl. AM/PM ordering), honest .html storage for landings,
and revision_time propagation. Fixtures are synthetic (no network).
"""
import json

import pytest

from savehumanity.db import connect
from savehumanity.sports_data import (
    extract_injury_report_urls,
    fetch_latest_injury_pdf,
    is_pdf_bytes,
    store_injury_report,
)

PDF_URLS = [
    "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_01_00AM.pdf",
    "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_11_30AM.pdf",
    "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_01_00PM.pdf",
    "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_12_45PM.pdf",
    "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_05_30AM.pdf",
]
LATEST = PDF_URLS[-1]  # Dec 26 05:30AM beats Dec 25 12:45PM chronologically


def _landing_html(urls=PDF_URLS, last_updated="2026-12-26T10:30:00Z") -> bytes:
    nxt = {"props": {"pageProps": {"injuryReports": {
        "lastUpdated": last_updated,
        "reports": [{"url": u} for u in urls],
    }}}}
    return ("<!DOCTYPE html><html><head><title>NBA Injury Report | NBA.com</title></head>"
            f'<body><script id="__NEXT_DATA__" type="application/json">{json.dumps(nxt)}</script>'
            "</body></html>").encode()


def test_is_pdf_bytes_magic():
    assert is_pdf_bytes(b"%PDF-1.7 rest")
    assert not is_pdf_bytes(b"<!DOCTYPE html>")
    assert not is_pdf_bytes(b"")


def test_extract_urls_and_revision_from_next_data():
    urls, rev = extract_injury_report_urls(_landing_html())
    assert urls == PDF_URLS
    assert rev == "2026-12-26T10:30:00Z"


def test_extract_falls_back_to_regex_when_no_next_data():
    html = b'<html><a href="https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_01_00AM.pdf">x</a></html>'
    urls, rev = extract_injury_report_urls(html)
    assert urls == [PDF_URLS[0]]
    assert rev is None


def test_resolver_picks_chronologically_latest_pdf():
    """12:45PM vs 01:00PM vs next-day 05:30AM: AM/PM must be parsed, not
    lexically sorted (lexicographic would wrongly pick 12_45PM > 01_00PM
    by string, and miss the Dec-26 report entirely)."""
    fetched = []

    def fetcher(url: str) -> bytes:
        fetched.append(url)
        if url.endswith("Injury-Report_2026-12-26_05_30AM.pdf"):
            return b"%PDF-1.7 real report"
        return _landing_html()

    out = fetch_latest_injury_pdf("https://official.nba.com/nba-injury-report/", fetcher=fetcher)
    assert out["content_kind"] == "pdf"
    assert out["source_url"] == LATEST
    assert out["blob"] == b"%PDF-1.7 real report"
    assert out["revision_time"] == "2026-12-26T10:30:00Z"
    assert fetched[0].startswith("https://official.nba.com")
    assert fetched[1] == LATEST


def test_resolver_returns_pdf_directly_when_landing_is_pdf():
    out = fetch_latest_injury_pdf("https://x/report.pdf", fetcher=lambda u: b"%PDF-1.4 direct")
    assert out["content_kind"] == "pdf" and out["source_url"] == "https://x/report.pdf"


def test_resolver_html_landing_when_no_urls():
    out = fetch_latest_injury_pdf("https://x/landing", fetcher=lambda u: b"<html>no reports</html>")
    assert out["content_kind"] == "html_landing"


def test_resolver_rejects_non_pdf_at_resolved_url():
    def fetcher(url: str) -> bytes:
        if "ak-static" in url:
            return b"<html>403 page</html>"
        return _landing_html()

    with pytest.raises(ValueError, match="did not return %PDF"):
        fetch_latest_injury_pdf("https://official.nba.com/nba-injury-report/", fetcher=fetcher)


def test_store_never_writes_html_as_pdf(tmp_path):
    """The #134 regression: HTML bytes must land in .html with the honest
    ingestion kind; real PDF bytes keep the .pdf path + kind."""
    conn = connect(tmp_path / "t.db")
    html = _landing_html()
    r_html = store_injury_report(html, "https://official.nba.com/nba-injury-report/",
                                 conn, base_dir=tmp_path / "inj",
                                 report_time="2026-12-26T10:30:00Z")
    assert r_html["path"].endswith(".html")
    assert r_html["content_kind"] == "html_landing"
    assert r_html["revision_time"] == "2026-12-26T10:30:00Z"
    assert not (tmp_path / "inj" / f"{r_html['sha256']}.pdf").exists()

    pdf = b"%PDF-1.7 real"
    r_pdf = store_injury_report(pdf, LATEST, conn, base_dir=tmp_path / "inj")
    assert r_pdf["path"].endswith(".pdf") and r_pdf["content_kind"] == "pdf"
    assert (tmp_path / "inj" / f"{r_pdf['sha256']}.pdf").read_bytes() == pdf

    kinds = {r[0] for r in conn.execute("SELECT kind FROM ingestions")}
    assert {"injury_report_pdf", "injury_report_landing_html"} <= kinds
    conn.close()
