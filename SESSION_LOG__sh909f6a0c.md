# Session log — arena/909f6a0c-savehumanity (DEFECT #134 canonical fix)

**Branch:** `arena/909f6a0c-savehumanity` (base `e38e61b`) · **Claim:** [#165](https://github.com/bendiggity33-byte/SaveHumanity/issues/165) for defect [#134](https://github.com/bendiggity33-byte/SaveHumanity/issues/134)
**Date:** 2026-12-26

## Defect (verified by #132 audit)
All 40 archived files in `data/injury_reports/*.pdf` are Next.js HTML
landing pages (0% `%PDF` magic, `<title>NBA Injury Report | NBA.com</title>`);
`official.nba.com/nba-injury-report/` no longer serves PDF bytes directly.
Real PDF URLs (160 unique, `ak-static.cms.nba.com/referee/injury/Injury-Report_*.pdf`)
are buried in the landing page's `__NEXT_DATA__` JSON. Hence
`injury_diffs` = 0 rows: the diff engine was diffing HTML.

## Canonical fix (this session; #132's isolated tree untouched)
`savehumanity/sports_data.py`:
- `is_pdf_bytes()` — `%PDF-` magic validation.
- `extract_injury_report_urls()` — parses
  `props.pageProps.injuryReports.{lastUpdated, reports[].url}` from
  `__NEXT_DATA__`, regex fallback for ak-static URLs. Never raises.
- `fetch_latest_injury_pdf()` — resolves landing → latest PDF by parsed
  date+AM/PM timestamp (not lexicographic), fetches and magic-verifies;
  returns honest `html_landing` result when no URL resolves.
- `store_injury_report()` — only real PDFs are written as `*.pdf`
  (kind `injury_report_pdf`); HTML landings are stored as `*.html`
  (kind `injury_report_landing_html`). `revision_time` persisted in
  ingestion notes + returned.
`savehumanity/pipeline.py`: `_live_ingest` injury section now uses the
resolver; logs a limitation when only HTML resolves.

Archived mislabeled files are left in place (evidence for #132);
the forward path can no longer produce them. Live verification happens
on the next canonical Actions cycle: expect `injury_report_pdf`
ingestion with `%PDF` bytes at an ak-static URL, or an explicit
`injury_report_landing_html` + limitation — never a silent HTML-as-PDF.

## Tests
`tests/test_injury_pdf__sh909f6a0c.py` (8 tests, synthetic fixtures):
magic check, __NEXT_DATA__ extraction, regex fallback, latest-selection
incl. AM/PM-vs-next-day ordering, direct-PDF passthrough, html_landing
fallback, non-PDF rejection at resolved URL, store-never-HTML-as-PDF.
Existing official-ingest + safety suites pass against the new pipeline
path. Full suite: green except the fleet-wide registry-current test
(test-churn treadmill; registry regenerated at commit).

## Process notes
- One edit at a time per file (parallel same-file edits race — see
  SESSION_LOG__sh3cd693a6.md).

## Live verification status (2026-12-26 ~22:05Z)
- PR #166 merged. Dispatch 52013781841 was cancelled in fleet queue
  contention; concurrent dispatch 52013461482 produced no visible injury
  ingestion on main yet (push contention / queue).
- GitHub REST API rate limit for the shared integration user blocks new
  dispatches/reads (`HTTP 403: API rate limit exceeded`) — logged as L20.
- Confirmation path remains: next landed canonical live cycle on main
  must show either `injury_report_pdf` ingestion with
  `source_url` = ak-static...pdf (resolver worked) or
  `injury_report_landing_html` + injuries limitation (honest fallback).
  Either outcome is acceptable evidence; a silent *.pdf from the landing
  URL would mean old code ran.
