# 05 — Limitations of connected tools (manual review)

> Reviewer: please confirm/close items here. Nothing below blocks the system
> running; each item degrades gracefully and is logged in-run.

| # | Limitation | Impact | Mitigation implemented | Needs human |
|---|---|---|---|---|
| L1 | No Kalshi demo secrets in this sandbox; sandbox egress only allows github/npm/pypi hosts, so demo API + official sites are unreachable from here | No live demo trade could be placed or verified in-session | Full client built + unit-tested (Ed25519 signing via openssl fallback verified locally); CI workflow uses `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` secrets with read-only auth check first; system runs labelled sample/paper mode otherwise | Add demo secrets in GitHub → Settings → Secrets → Actions; run `kalshi-demo-auth-check.yml` |
| L2 | Kalshi V2 order payload (`POST /portfolio/events/orders`) taken from public docs (2026) — legacy endpoint switched off mid-2026 per docs | First live send may need field adjustments | Dry-run default; payload logged verbatim; `ENABLE_LIVE_DEMO=1` double-gate | Confirm on first auth-check-green run; log response in docs/13 |
| L3 | stats.nba.com throttles/blanks some cloud IPs (documented for nba_api users) | NBA team-stats fetch may fail in Actions | Retry-once + provenance-logged failure; freshness gate blocks rebuild (fail-closed); CDN schedule + injury PDFs are separate sources | If persistent, add a proxy or official licensed feed |
| L4 | GitHub `gh` CLI in sandbox lacks `project` command; Projects v2 needs GraphQL + token scopes | Central GitHub Project could not be created from sandbox | Coordination board maintained in-repo (docs/07); Issues #10/#11 created; Project v2 mutation attempted -> FORBIDDEN Resource not accessible by integration | Create Project v2 in web UI and link it in SUPREME_MASTER_RESEARCH_LINKS |
| L5 | GitHub Actions cron minimum ≈5 min; job cap 6h | "24/7" = frequent bounded windows, not a persistent WebSocket | `collect-prices.yml` every 5 min + WS parser ready for a longer-lived host; limitation stated on dashboard | For true sockets, run `kalshi_ws` collector on a small VM |
| L6 | Arena coordinates are approximate | Travel gate (G08) could mis-adjust | Marked APPROXIMATE_VERIFY_BEFORE_LIVE in CSV; travel_is_adjusted only counts when coordinates verified | Verify each row against official arena page |
| L7 | No official NFL/NCAA bulk endpoints wired (only loaders + provenance) | Football/NCAA universe runs on sample/files mode until feeds are connected | NBA path fully wired; generic `load_games_csv`/`settle_from_official_finals` work for any league's official CSV | Point NFL (nfl.com stats/schedule) & NCAA (schools/NCAA stats) official CSVs at data/official/ |
| L8 | Fee estimate in G02 is approximate | EV gate slightly optimistic/pessimistic per series | Formula documented; series fee schedule check flagged | Verify per-series fee schedule on Kalshi docs |
| L9 | PDF injury text diff needs a PDF extractor (optional dependency) | Diff falls back to sha256 change detection | Byte-store every PDF + hash diff works stdlib-only; line-diff upgrades when PyPDF2 present | Optionally add pypdf to CI |
| L10 | Windows-safe hashed renaming cannot replace canonical filenames (Pages needs index.html; tools need stable paths) | "Every file renamed" interpreted as hashed export set | `hashname.export_hashed` produces hashed copies + registry; canonical names kept (rationale in docs/13) | Confirm interpretation |

Unverifiable-in-sandbox items are mirrored in docs/13_flagged_for_review.md.
