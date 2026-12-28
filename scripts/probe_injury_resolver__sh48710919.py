"""Live probe of the canonical injury-report resolver (DEFECT #134 fix).

The fix (PR #166, session sh909f6a0c) is merged + unit-tested, but no
canonical live cycle has landed on main since, so the resolver has never
run against the real NBA landing page from Actions egress. This probe
closes that evidence gap WITHOUT trading or touching the main DB:

- fetches the official landing URL via canonical fetch_bytes (retries),
- inventories ak-static PDF URLs + lastUpdated revision from __NEXT_DATA__,
- resolves the latest PDF via canonical fetch_latest_injury_pdf,
- records bytes/sha256/%PDF-magic (+ optional pypdf page count),
- writes ONE evidence JSON (committed back to the session branch by the
  dispatch-only workflow probe-injury__sh48710919.yml).

Read-only by construction: no order code, no DB connection, no writes
besides the evidence JSON path given on argv. Pipeline wiring/storage
remain covered by tests/test_injury_pdf__sh909f6a0c.py; this probe
verifies live resolution only.

Verdicts:
- RESOLVER_OK_REAL_PDF: latest PDF fetched, %PDF magic, plausible size.
- HTML_LANDING_ONLY: landing fetched but no PDF URL resolved (honest
  fallback path the pipeline would store as .html + limitation).
- RESOLVED_NON_PDF: resolved URL did not return %PDF bytes.
- FETCH_ERROR: transport failure (see errors).
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_OUT = Path("data/probe_injury_resolver__sh48710919.json")
MIN_PLAUSIBLE_PDF_BYTES = 1000


def _sha(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def _pdf_pages(blob: bytes):
    """(page_count_or_None, error_or_None) — never verdict-blocking."""
    try:
        from pypdf import PdfReader
        import io
        return len(PdfReader(io.BytesIO(blob)).pages), None
    except Exception as e:  # noqa: BLE001 - evidence detail only
        return None, f"{type(e).__name__}: {e}"


def build_report(fetcher, landing_url: str, resolver=None) -> dict:
    """Assemble the evidence report using an injectable fetcher.

    fetcher(url) -> bytes (canonical fetch_bytes in production).
    resolver: callable (landing_url, fetcher) -> resolved dict with keys
    blob/source_url/revision_time/content_kind; defaults to the canonical
    sports_data.fetch_latest_injury_pdf (imported lazily so unit tests can
    inject a fake without touching the network stack)."""
    if resolver is None:
        from savehumanity.sports_data import fetch_latest_injury_pdf as resolver  # noqa: F811
    from savehumanity.sports_data import extract_injury_report_urls, is_pdf_bytes

    report = {
        "probe": "#134 injury resolver live verification (sh48710919, claim #253)",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "landing_url": landing_url,
        "errors": [],
    }

    # 1) landing inventory (independent of resolver for transparency)
    try:
        landing = fetcher(landing_url)
        report["landing"] = {
            "bytes": len(landing), "sha256": _sha(landing),
            "is_pdf": is_pdf_bytes(landing),
        }
        if not report["landing"]["is_pdf"]:
            urls, revision = extract_injury_report_urls(landing)
            report["landing"]["extracted_pdf_urls"] = urls
            report["landing"]["extracted_url_count"] = len(urls)
            report["landing"]["revision_time_from_page"] = revision
    except Exception as e:  # noqa: BLE001
        report["landing"] = {"error": f"{type(e).__name__}: {e}"}
        report["errors"].append(f"landing fetch: {e}")
        report["verdict"] = "FETCH_ERROR"
        return report

    # 2) canonical resolution
    try:
        resolved = resolver(landing_url, fetcher)
    except ValueError as e:
        report["errors"].append(f"resolver: {e}")
        report["verdict"] = "RESOLVED_NON_PDF"
        return report
    except Exception as e:  # noqa: BLE001
        report["errors"].append(f"resolver: {type(e).__name__}: {e}")
        report["verdict"] = "FETCH_ERROR"
        return report

    blob = resolved.get("blob") or b""
    report["resolved"] = {
        "content_kind": resolved.get("content_kind"),
        "source_url": resolved.get("source_url"),
        "revision_time": resolved.get("revision_time"),
        "bytes": len(blob),
        "sha256": _sha(blob) if blob else None,
        "pdf_magic_ok": is_pdf_bytes(blob),
    }
    if resolved.get("content_kind") == "pdf" and report["resolved"]["pdf_magic_ok"]:
        pages, perr = _pdf_pages(blob)
        report["resolved"]["pdf_pages"] = pages
        if perr:
            report["resolved"]["pdf_pages_error"] = perr
        if len(blob) >= MIN_PLAUSIBLE_PDF_BYTES:
            report["verdict"] = "RESOLVER_OK_REAL_PDF"
        else:
            report["verdict"] = "RESOLVED_NON_PDF"
            report["errors"].append(
                f"resolved PDF implausibly small ({len(blob)} bytes)")
    elif resolved.get("content_kind") == "html_landing":
        report["verdict"] = "HTML_LANDING_ONLY"
    else:
        report["verdict"] = "RESOLVED_NON_PDF"
    return report


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    out_path = Path(argv[0]) if argv else DEFAULT_OUT
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from savehumanity.sports_data import OFFICIAL_SOURCES, fetch_bytes

    landing_url = OFFICIAL_SOURCES["nba_injuries_pdf"]
    report = build_report(fetch_bytes, landing_url)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"wrote {out_path} verdict={report.get('verdict')} "
          f"errors={len(report.get('errors', []))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
