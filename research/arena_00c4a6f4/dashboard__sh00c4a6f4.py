"""Static, offline-safe operations dashboard for the price archive scope."""
from __future__ import annotations

import argparse
import html
import json
from datetime import datetime, timezone
from pathlib import Path

from .archive__sh00c4a6f4 import SESSION, write_json

REPO = "https://github.com/bendiggity33-byte/SaveHumanity"
BRANCH = "arena/00c4a6f4-savehumanity"
MASTER = f"{REPO}/blob/{BRANCH}/research/arena_00c4a6f4/SUPREME_MASTER_RESEARCH_LINKS__sh00c4a6f4.md"
SNAPSHOT = f"{REPO}/blob/{BRANCH}/research/arena_00c4a6f4/operations_snapshot__sh00c4a6f4.json"
CANONICAL_REPORT = f"{REPO}/blob/main/reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md"
CANONICAL_DASH = "https://bendiggity33-byte.github.io/SaveHumanity/"
AUTH = f"{REPO}/actions/runs/52011462894"
CLAIM = f"{REPO}/issues/141"
RELEASES = f"{REPO}/releases"

CSS = """
:root{color-scheme:dark;--bg:#080d16;--panel:#101a2b;--panel2:#142139;--line:#263653;--text:#edf3fc;--muted:#9eafc8;--accent:#62e2bf;--blue:#76a9ff;--warn:#ffca72;--danger:#ff8494;--shadow:0 18px 50px #0005;font:15px/1.6 Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:radial-gradient(ellipse at 10% -15%,#15304b 0,transparent 38%),var(--bg);color:var(--text)}a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}a:focus-visible,button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:3px}header{border-bottom:1px solid var(--line);background:#0b1320e8;position:sticky;top:0;z-index:2;backdrop-filter:blur(10px)}.top{max-width:1320px;margin:auto;padding:15px 28px;display:flex;align-items:center;justify-content:space-between;gap:18px}.brand{display:flex;align-items:center;gap:11px;font-weight:750;letter-spacing:.02em}.logo{width:33px;height:33px;border-radius:9px;background:linear-gradient(145deg,#62e2bf,#368bf5);color:#07121a;display:grid;place-items:center;font-weight:900}.nav{display:flex;flex-wrap:wrap;gap:15px;font-size:13px}.nav a{color:var(--muted)}.nav a:hover{color:var(--text)}.shell{max-width:1320px;margin:auto;padding:32px 28px 65px}.hero{display:grid;grid-template-columns:1.3fr .7fr;gap:22px;align-items:stretch}.card{background:linear-gradient(165deg,var(--panel),#0d1727);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:24px}.eyebrow{font-size:11px;text-transform:uppercase;letter-spacing:.13em;color:var(--accent);font-weight:750}.hero h1{font-size:clamp(28px,4vw,46px);line-height:1.1;margin:10px 0 12px;letter-spacing:-.035em}.hero p{color:var(--muted);margin:0;max-width:65ch}.badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}.badge{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);border-radius:99px;padding:4px 10px;font-size:12px;color:var(--muted);white-space:nowrap}.badge b{color:var(--accent)}.badge.warn b{color:var(--warn)}.badge.neutral b{color:var(--blue)}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:15px;margin-top:22px}.metric{padding:18px}.metric .label{color:var(--muted);font-size:12px}.metric .value{font-size:clamp(23px,3vw,33px);font-weight:750;line-height:1.2;margin:6px 0;color:var(--text)}.metric .sub{color:var(--muted);font-size:12px}.metric .sub strong{color:var(--accent)}.sections{display:grid;grid-template-columns:1.15fr .85fr;gap:22px;margin-top:22px}.section-title{display:flex;justify-content:space-between;gap:15px;align-items:center;margin-bottom:13px}.section-title h2{margin:0;font-size:19px;letter-spacing:-.015em}.section-title span{font-size:12px;color:var(--muted)}.muted{color:var(--muted)}.small{font-size:12px}.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:12px;overflow-wrap:anywhere}.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:13px}th,td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line)}th{color:var(--muted);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.05em}tbody tr:hover{background:#182741}td.num{text-align:right;font-variant-numeric:tabular-nums}.pill{display:inline-block;border-radius:99px;padding:2px 8px;font-size:11px;font-weight:650}.pill.ok{color:#7df1d0;background:#123b32}.pill.warn{color:#ffdb9b;background:#3e2c15}.pill.neutral{color:#9dc1ff;background:#1b2d50}.bars{display:grid;gap:10px;margin-top:14px}.bar-row{display:grid;grid-template-columns:85px 1fr 65px;gap:9px;align-items:center;font-size:12px}.bar-track{height:8px;background:#1c2b43;border-radius:99px;overflow:hidden}.bar-fill{height:100%;background:linear-gradient(90deg,#3e8dff,#62e2bf);border-radius:99px}.bar-count{text-align:right;color:var(--muted)}.search{width:100%;background:#0a1423;color:var(--text);border:1px solid var(--line);border-radius:8px;padding:8px 10px;font:inherit;font-size:13px;margin:0 0 10px}.list{display:grid;gap:10px;padding:0;list-style:none;margin:0}.list li{padding:10px 12px;border:1px solid var(--line);border-radius:9px;background:#0c1728;color:var(--muted);font-size:13px}.list strong{color:var(--text)}.button{border:1px solid var(--line);background:#14233b;color:var(--text);border-radius:8px;padding:6px 10px;cursor:pointer;font:inherit;font-size:12px}.button:hover{border-color:var(--blue)}.footer{margin-top:24px;color:var(--muted);font-size:12px;display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}.hide{display:none!important}@media(max-width:900px){.hero,.sections{grid-template-columns:1fr}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.top{align-items:flex-start;flex-direction:column}.shell{padding:22px 16px 45px}.card{padding:18px}}@media(max-width:480px){.grid{grid-template-columns:1fr}.nav{gap:10px}.hero h1{font-size:30px}}
"""


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def fmt(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.2f}"
    return str(value)


def iso(ts) -> str:
    if ts is None:
        return "—"
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def table(headers: list[str], rows: list[list]) -> str:
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body or "<tr><td colspan=99>No rows.</td></tr>"}</tbody></table></div>'


def render(snapshot: dict, *, release_url: str = RELEASES, archive_manifest: dict | None = None) -> str:
    source = snapshot.get("source", {})
    quality = snapshot.get("quality", {})
    context = snapshot.get("context", {})
    days = snapshot.get("days", [])
    sources = snapshot.get("sources", {})
    size = source.get("bytes", 0)
    mb = size / 1_000_000
    status = source.get("git_status", "UNKNOWN")
    badge = "warn" if status == "WARNING" else "warn" if status == "BLOCKED" else "neutral"
    issues = sum(int(v or 0) for v in quality.values())
    latest = iso(snapshot.get("last_ts"))
    first = iso(snapshot.get("first_ts"))
    age = "—"
    try:
        generated_dt = datetime.fromisoformat(snapshot["generated_at"].replace("Z", "+00:00"))
        if snapshot.get("last_ts") is not None:
            age_seconds = max(0, int(generated_dt.timestamp() - snapshot["last_ts"]))
            age = f"{age_seconds // 60}m {age_seconds % 60}s"
    except (KeyError, TypeError, ValueError):
        pass
    generated = esc(snapshot.get("generated_at", "—"))
    source_digest = esc(source.get("sha256", "—"))
    day_rows = []
    for d in days:
        state = '<span class="pill warn">open</span>' if d.get("state") == "open" else '<span class="pill ok">closed</span>'
        eligible = '<span class="pill warn">eligible</span>' if d.get("prune_eligible") else '<span class="pill neutral">retain</span>'
        day_rows.append([esc(d.get("date")), f'<span class="num">{fmt(d.get("rows"))}</span>', state, eligible])
    source_rows = []
    for name, count in sources.items():
        synthetic = "synthetic" in str(name).lower() or "seed" in str(name).lower()
        label = '<span class="pill warn">synthetic / not live</span>' if synthetic else '<span class="pill ok">demo</span>'
        source_rows.append([esc(name), f'<span class="num">{fmt(count)}</span>', label])
    ticker_rows = [[esc(t.get("ticker")), f'<span class="num">{fmt(t.get("rows"))}</span>']
                   for t in snapshot.get("top_tickers", [])]
    quality_rows = [[esc(k.replace("_", " ")), '<span class="pill ok">0</span>' if not v else
                     f'<span class="pill warn">{fmt(v)}</span>'] for k, v in quality.items()]
    statuses = context.get("trade_statuses", {})
    trade_summary = ", ".join(f"{esc(k)}: {fmt(v)}" for k, v in statuses.items()) or "no rows"
    bar_max = max((d.get("rows", 0) for d in days), default=1) or 1
    bars = "".join(f'<div class="bar-row"><span>{esc(d.get("date"))}</span><div class="bar-track"><div class="bar-fill" style="width:{100*d.get("rows",0)/bar_max:.1f}%"></div></div><span class="bar-count">{fmt(d.get("rows",0))}</span></div>' for d in days[-12:])
    archive = archive_manifest or {}
    partitions = archive.get("partitions", [])
    archive_rows = archive.get("rows", 0)
    archive_mb = archive.get("bytes", 0) / 1_000_000
    archive_hash = partitions[0].get("sha256", "—") if len(partitions) == 1 else "multiple partitions"
    archive_detail = (f'<li><strong>Archive evidence:</strong> {fmt(archive_rows)} rows · {archive_mb:.2f} MB compressed · '
                      f'{fmt(len(partitions))} partition(s).</li><li><strong>Partition SHA-256:</strong> '
                      f'<span class="mono">{esc(archive_hash)}</span></li>') if partitions else ''
    embedded = json.dumps(snapshot, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><meta name="description" content="Read-only SaveHumanity price archive and Git size operations dashboard"><title>SaveHumanity | Price archive operations</title><style>{CSS}</style></head><body>
<header><div class="top"><a class="brand" href="#top"><span class="logo" aria-hidden="true">S</span><span>SaveHumanity <span class="muted">/ Operations</span></span></a><nav class="nav" aria-label="Main"><a href="#coverage">Coverage</a><a href="#quality">Quality</a><a href="#retention">Retention</a><a href="#review">Flagged for review</a><a href="{esc(CANONICAL_DASH)}">Canonical dashboard ↗</a></nav></div></header>
<main class="shell" id="top"><section class="hero"><article class="card"><div class="eyebrow">Price archive • isolated session sh00c4a6f4</div><h1>Every tick has a trail.</h1><p>Read-only operational evidence for the canonical SQLite price series. Immutable UTC-day archives, exact row hashes, and a copy-only retention path protect the data without touching the shared database.</p><div class="badges"><span class="badge"><b>DEMO ONLY</b> no orders in this scope</span><span class="badge neutral"><b>SNAPSHOT</b> not a live browser feed</span><span class="badge {badge}"><b>{esc(status)}</b> Git file budget</span></div></article><article class="card"><div class="section-title"><h2>Evidence at a glance</h2><span>UTC</span></div><ul class="list"><li><strong>Snapshot generated:</strong> {generated}</li><li><strong>Latest observed tick:</strong> {esc(latest)} (age at snapshot: {esc(age)})</li><li><strong>First observed tick:</strong> {esc(first)}</li><li><strong>Read-only auth:</strong> <a href="{esc(AUTH)}">Actions run 52011462894 ↗</a> succeeded; no order was placed by this scope.</li></ul></article></section>
<section class="grid" aria-label="Key metrics"><article class="card metric"><div class="label">Price ticks</div><div class="value">{fmt(snapshot.get('rows',0))}</div><div class="sub">Across <strong>{fmt(snapshot.get('distinct_tickers',0))}</strong> tickers</div></article><article class="card metric"><div class="label">SQLite file size</div><div class="value">{mb:.2f} MB</div><div class="sub">Git warning ≥50 MB · hard limit ≥100 MB</div></article><article class="card metric"><div class="label">Prune eligible now</div><div class="value">{fmt(snapshot.get('prune_eligible_rows',0))}</div><div class="sub">Retention: <strong>{fmt(snapshot.get('retain_days',0))} days</strong></div></article><article class="card metric"><div class="label">Quality flags</div><div class="value">{fmt(issues)}</div><div class="sub">{esc(source.get('sqlite_quick_check','unknown'))} SQLite quick check</div></article></section>
<section class="sections"><article class="card" id="coverage"><div class="section-title"><h2>UTC-day coverage</h2><span>Closed vs open day</span></div><div class="bars">{bars or '<span class="muted">No rows.</span>'}</div>{table(['UTC day','Rows','State','Retention'],day_rows)}<p class="small muted">An open-day archive is evidence only. It is not eligible for pruning; a later backfill requires a new content-addressed archive.</p></article><article class="card"><div class="section-title"><h2>Source provenance</h2><span>Exact stored labels</span></div>{table(['Source','Rows','Classification'],source_rows)}<p class="small muted">Synthetic labels are not live evidence. Counts describe rows, not fills or profitability.</p></article></section>
<section class="sections"><article class="card" id="quality"><div class="section-title"><h2>Data quality gates</h2><span>Read-only checks</span></div>{table(['Check','Count'],quality_rows)}<p class="small muted">A zero count is a check on this snapshot, not a guarantee for future data. Invalid timestamps block archival; a changed historical partition blocks pruning.</p></article><article class="card"><div class="section-title"><h2>Most sampled tickers</h2><span>Operational sample counts</span></div><label class="small muted" for="ticker-search">Filter ticker</label><input class="search" id="ticker-search" type="search" placeholder="Type a ticker…" aria-label="Filter tickers"><div id="ticker-table">{table(['Ticker','Rows'],ticker_rows)}</div></article></section>
<section class="sections"><article class="card" id="retention"><div class="section-title"><h2>Retention and recovery</h2><span>Copy-only by design</span></div><ul class="list"><li><strong>Archive:</strong> deterministic gzip JSONL by UTC day; full SHA-256 filenames; source/row hashes in a manifest.</li><li><strong>Prune:</strong> only a new database copy; refuses missing or changed archives and verifies every non-price table and retained tick.</li><li><strong>Restore:</strong> a new SQLite copy or price-only database; identical IDs are skipped, conflicting IDs fail closed.</li><li><strong>Git safety:</strong> archives are external artifacts, never added to Git; the integration owner decides whether to replace the shared database.</li>{archive_detail}</ul><p><a href="{esc(release_url)}">Archive release / assets ↗</a> · <a href="{esc(MASTER)}">Runbook and master links ↗</a></p></article><article class="card"><div class="section-title"><h2>Canonical trade analysis</h2><span>Separate surface</span></div><p class="muted">This operations dashboard does not calculate ROI or treat a local order row as a verified fill. The canonical trade report remains the main strategy surface.</p><ul class="list"><li><strong>Stored trade rows:</strong> {fmt(context.get('trade_rows',0))} ({trade_summary})</li><li><strong>Ledger rows:</strong> {fmt(context.get('ledger_rows',0))}; <strong>market rows:</strong> {fmt(context.get('market_rows',0))}</li><li><strong>Market resolutions:</strong> {fmt(context.get('market_resolution_rows',0))}; <strong>portfolio snapshots:</strong> {fmt(context.get('portfolio_snapshot_rows',0))}</li></ul><p><a href="{esc(CANONICAL_REPORT)}">Canonical TRADE ANALYSIS &amp; STRATEGY RESEARCH ↗</a></p></article></section>
<section class="card" id="review" style="margin-top:22px"><div class="section-title"><h2>Flagged for review</h2><span>Limitations remain visible</span></div><ul class="list"><li><strong>Git size:</strong> {esc(status)} at {mb:.2f} MB; the existing 100 MB failure is documented in the canonical limitations. No shared database was modified by this session.</li><li><strong>Coordination:</strong> GitHub Projects v2 discovery returned no linked project; creation was forbidden for the integration token. The Issues fallback remains active: <a href="{esc(CLAIM)}">claim #141 ↗</a>.</li><li><strong>Auth:</strong> Actions job succeeded, but this sandbox could not download the raw job log (EOF). The workflow exits non-zero if secrets are absent or a signed GET fails; no order endpoint is called.</li><li><strong>Coverage:</strong> this snapshot is not a full sports slate or a player-prop report; canonical surfaces and other agents own those scopes.</li><li><strong>Live execution:</strong> no orders were sent and WebSocket was not probed by this scope; GitHub cron is best-effort, not a 24/7 uptime guarantee.</li></ul><p class="small muted">Source DB SHA-256 (read-only): <span class="mono" id="source-hash">{source_digest}</span> <button class="button" type="button" id="copy-hash">Copy</button></p><p class="small muted"><a href="{esc(SNAPSHOT)}">Download the operations snapshot from GitHub ↗</a></p></section>
<footer class="footer"><span>SaveHumanity · session {esc(SESSION)} · DEMO ONLY</span><span>Static, dependency-free, accessible; no browser network calls.</span></footer></main><script type="application/json" id="snapshot">{embedded}</script><script>const search=document.getElementById('ticker-search');if(search)search.addEventListener('input',()=>{{const q=search.value.toLowerCase();document.querySelectorAll('#ticker-table tbody tr').forEach(r=>r.classList.toggle('hide',!r.textContent.toLowerCase().includes(q)));}});const copy=document.getElementById('copy-hash');if(copy)copy.addEventListener('click',async()=>{{const text=document.getElementById('source-hash').textContent;try{{await navigator.clipboard.writeText(text);copy.textContent='Copied';}}catch(e){{copy.textContent='Select hash to copy';}}}});</script></body></html>'''


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--release-url", default=RELEASES)
    args = parser.parse_args(argv)
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8")) if args.manifest else None
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(snapshot, release_url=args.release_url, archive_manifest=manifest), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
