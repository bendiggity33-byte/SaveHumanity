"""Live-probe report logic for the #134 injury resolver (sh48710919).

Offline: fake fetcher + the REAL canonical resolver/extractors from
savehumanity.sports_data (no network). Pins the four verdict paths.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "probe_injury", ROOT / "scripts" / "probe_injury_resolver__sh48710919.py")
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)

LANDING = "https://official.nba.com/nba-injury-report/"
PDF_OLD = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_01_00AM.pdf"
PDF_NEW = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_05_30AM.pdf"
REAL_PDF = b"%PDF-1.7\n" + b"x" * 5000  # > MIN_PLAUSIBLE_PDF_BYTES, magic ok


def _landing(urls, revision="2026-12-26T10:30:00Z"):
    nxt = {"props": {"pageProps": {"injuryReports": {
        "lastUpdated": revision,
        "reports": [{"url": u} for u in urls]}}}}
    return (f'<html><script id="__NEXT_DATA__" type="application/json">'
            f"{json.dumps(nxt)}</script></html>").encode()


def _fetcher(mapping):
    def fetch(url):
        if url not in mapping:
            raise RuntimeError(f"unexpected fetch: {url}")
        return mapping[url]
    return fetch


def test_resolver_ok_real_pdf_picks_latest():
    fetcher = _fetcher({LANDING: _landing([PDF_OLD, PDF_NEW]), PDF_NEW: REAL_PDF})
    rep = probe.build_report(fetcher, LANDING)
    assert rep["verdict"] == "RESOLVER_OK_REAL_PDF"
    assert rep["resolved"]["source_url"] == PDF_NEW
    assert rep["resolved"]["pdf_magic_ok"] is True
    assert rep["resolved"]["revision_time"] == "2026-12-26T10:30:00Z"
    assert rep["landing"]["extracted_url_count"] == 2
    assert rep["errors"] == []


def test_html_landing_only_when_no_urls():
    fetcher = _fetcher({LANDING: b"<html>maintenance</html>"})
    rep = probe.build_report(fetcher, LANDING)
    assert rep["verdict"] == "HTML_LANDING_ONLY"
    assert rep["landing"]["extracted_url_count"] == 0


def test_resolved_non_pdf_flagged():
    fetcher = _fetcher({LANDING: _landing([PDF_NEW]), PDF_NEW: b"<html>403</html>"})
    rep = probe.build_report(fetcher, LANDING)
    assert rep["verdict"] == "RESOLVED_NON_PDF"
    assert rep["errors"]


def test_landing_fetch_error():
    def boom(url):
        raise RuntimeError("timeout")
    rep = probe.build_report(boom, LANDING)
    assert rep["verdict"] == "FETCH_ERROR"
    assert rep["landing"]["error"]


def test_probe_has_no_write_surface():
    src = (ROOT / "scripts" / "probe_injury_resolver__sh48710919.py").read_text()
    assert "place_order" not in src
    assert "store_injury_report" not in src  # no DB ingestion from the probe
    assert "savehumanity.db" not in src
