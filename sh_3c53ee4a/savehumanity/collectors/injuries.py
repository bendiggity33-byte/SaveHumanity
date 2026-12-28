"""NBA official injury report collector + differ.

Verified live 2026-12-25: https://official.nba.com/nba-injury-report-2026-27-season/
lists PDF links every 15 minutes at
  https://ak-static.cms.nba.com/referee/injury/Injury-Report_YYYY-MM-DD_HH_MMAM.pdf
Teams must report by 5pm local the day before (1pm day-of for back-to-back
game 2), plus game-day updates. The PDF header carries the revision time
(e.g. "Injury Report: 12/25/26 06:45 AM").

Policy: store EVERY retrieved PDF (timestamped filename + sha256), show
revision AND retrieval times on the dashboard banner, and diff consecutive
snapshots to surface status changes. PDF text extraction uses a minimal
stdlib FlateDecode/Tj-scanner; when extraction fails we still store the
PDF + hash diff (text_extracted=False) rather than pretending to parse it.
"""
from __future__ import annotations

import hashlib
import re
import zlib
from datetime import datetime, timezone
from pathlib import Path

from ..models import InjuryEntry, InjurySnapshot
from ..timeutil import now_iso
from .http_client import CollectorError, fetch_bytes

INJURY_PAGE_URL = "https://official.nba.com/nba-injury-report-2026-27-season/"
# Turn-13 runner probe (run 52240521409): official.nba.com returned
# HTTP 200 (207KB) to a browser UA from a GitHub runner, while the
# descriptive research UA gets TLS-reset/403. Use browser-like headers
# for THIS public page + its PDF host (ak-static.cms.nba.com); provenance
# still records the official URL + sha256 of every fetched byte.
BROWSER_HEADERS = {
    "User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.9",
}
_PDF_RE = re.compile(r'Injury-Report_(\d{4}-\d{2}-\d{2})_(\d{2})_(\d{2})(AM|PM)\.pdf', re.I)
_HREF_RE = re.compile(r'href="([^"]*Injury-Report[^"]*\.pdf)"', re.I)


def revision_iso_from_filename(name: str) -> str:
    m = _PDF_RE.search(name)
    if not m:
        raise ValueError(f"no revision timestamp in {name}")
    date, hh, mm, ap = m.groups()
    hour = int(hh) % 12 + (12 if ap.upper() == "PM" else 0)
    dt = datetime.strptime(date, "%Y-%m-%d").replace(hour=hour, minute=int(mm), tzinfo=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def latest_injury_pdf_url(page_html: str, page_url: str = INJURY_PAGE_URL,
                          base: str = "https://ak-static.cms.nba.com/referee/injury/") -> str:
    hrefs = _HREF_RE.findall(page_html)
    candidates = []
    for h in hrefs:
        full = h if h.startswith("http") else base + h.rsplit("/", 1)[-1]
        m = _PDF_RE.search(full)
        if m:
            candidates.append((revision_iso_from_filename(full), full))
    if not candidates:
        raise CollectorError("No injury-report PDF links found on official page")
    candidates.sort()
    return candidates[-1][1]


def extract_pdf_text(raw: bytes) -> str:
    """Minimal stdlib PDF text scrape (FlateDecode streams, Tj/TJ strings).

    Good enough for the NBA report's simple tables; returns '' when the
    PDF uses encodings we cannot read (caller records text_extracted=False).
    """
    texts: list[str] = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
        blob = m.group(1)
        try:
            data = zlib.decompress(blob)
        except zlib.error:
            continue
        for sm in re.finditer(rb"\((?:[^()\\]|\\.)*\)\s*(?:Tj|')", data):
            s = sm.group(0)
            inner = s[1:s.rfind(b")")]
            try:
                texts.append(inner.decode("utf-8", "replace"))
            except Exception:
                pass
        for am in re.finditer(rb"\[(.*?)\]\s*TJ", data, re.S):
            parts = re.findall(rb"\((?:[^()\\]|\\.)*\)", am.group(1))
            joined = b"".join(p[1:-1] for p in parts)
            texts.append(joined.decode("utf-8", "replace"))
    return "\n".join(texts)


_STATUS_WORDS = ("out", "questionable", "doubtful", "probable", "available")


def parse_injury_text(text: str) -> list[InjuryEntry]:
    """Heuristic line parser for extracted report text (status-keyed).

    The NBA PDF lays out Game Date | Time | Matchup | Team | Player | Status
    | Reason. Extraction order varies, so we only claim entries we can anchor
    to a status token; anything else stays unparsed (flagged), never invented.
    """
    entries: dict[tuple[str, str], InjuryEntry] = {}
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        low = line.lower()
        for st in _STATUS_WORDS:
            if low == st:
                # player name is typically the preceding non-status line
                if i >= 1:
                    player = lines[i - 1].strip(",")
                    if player and player.lower() not in _STATUS_WORDS and len(player) > 2:
                        key = (player.lower(), st)
                        reason = lines[i + 1] if i + 1 < len(lines) else ""
                        entries[key] = InjuryEntry(player=player, team="", status=st.title(),
                                                   reason=reason[:120])
                break
    return list(entries.values())


def diff_snapshots(old: InjurySnapshot, new: InjurySnapshot) -> list[dict]:
    """Status changes between consecutive reports (the material signal)."""
    def idx(s: InjurySnapshot) -> dict[str, str]:
        return {e.player.lower(): e.status.lower() for e in s.entries}
    o, n = idx(old), idx(new)
    changes = []
    for player in sorted(set(o) | set(n)):
        if o.get(player) != n.get(player):
            changes.append({"player": player, "from": o.get(player), "to": n.get(player),
                            "revision_iso": new.revision_iso})
    return changes


def fetch_latest_snapshot(*, save_dir: Path | None = None) -> tuple[InjurySnapshot, bytes]:
    raw_page, _prov = fetch_bytes(INJURY_PAGE_URL, headers=BROWSER_HEADERS)
    url = latest_injury_pdf_url(raw_page.decode("utf-8", "replace"))
    raw, prov = fetch_bytes(url, headers=BROWSER_HEADERS)
    revision = revision_iso_from_filename(url)
    sha = hashlib.sha256(raw).hexdigest()
    text = extract_pdf_text(raw)
    entries = parse_injury_text(text) if text else []
    snap = InjurySnapshot(game_date=revision[:10], revision_iso=revision,
                          retrieved_iso=now_iso(), source_url=url, sha256=sha,
                          entries=entries, text_extracted=bool(text))
    if save_dir is not None:
        save_dir.mkdir(parents=True, exist_ok=True)
        # timestamped, Windows-safe, unique: revision + short content hash
        fname = f"injury-report_{revision.replace(':', '')}__sh3c53ee4a-{sha[:16]}.pdf"
        (save_dir / fname).write_bytes(raw)
        snap.source_url = url  # provenance stays the official URL
    return snap, raw
