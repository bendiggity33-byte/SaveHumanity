"""Settlement labels — which markets actually resolved YES or NO, and when.

Three committed sources disagree in format but agree in meaning:

1. ``data/sh8b3f2a9c_74c494d2_resolutions.jsonl`` — the canonical resolution
   log (ticker, result, detected_at, status, title).
2. ``data/sh8b3f2a9c_96011d8c_tracker_state.json`` — the live tracker's state
   (same 372 resolutions plus first/last seen stamps).
3. Inline ``result``/``status`` rows inside the tick archive (lifecycle events
   and official CSV exports).

Precedence is: explicit resolution log > tracker state > inline lifecycle.
A conflict is *recorded*, never silently resolved — `label_conflicts()` exists
so the audit report can show every disagreement.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .archive import ROOT, Archive, iso_to_epoch

RESOLUTION_LOG = ROOT / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"
TRACKER_STATE = ROOT / "data" / "sh8b3f2a9c_96011d8c_tracker_state.json"


@dataclass(frozen=True, slots=True)
class Label:
    ticker: str
    outcome: str            # 'yes' | 'no'
    resolved_at: float      # epoch seconds (detection time is the safe bound)
    status: str             # 'finalized' | 'determined' | ...
    title: str
    source: str

    def as_dict(self) -> dict:
        return {
            "ticker": self.ticker,
            "outcome": self.outcome,
            "resolved_at": self.resolved_at,
            "status": self.status,
            "title": self.title,
            "source": self.source,
        }


def _clean(outcome) -> str | None:
    text = str(outcome or "").strip().lower()
    return text if text in ("yes", "no") else None


def load_labels(archive: Archive | None = None) -> dict[str, Label]:
    """Return ``ticker -> Label`` using documented precedence."""
    labels: dict[str, Label] = {}
    conflicts: list[dict] = []

    # --- 1. canonical resolution log (highest precedence) ----------------
    if RESOLUTION_LOG.exists():
        with open(RESOLUTION_LOG, encoding="utf-8") as handle:
            for line in handle:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker = d.get("ticker")
                outcome = _clean(d.get("resolved_yes_no") or d.get("result"))
                if not ticker or not outcome:
                    continue
                resolved_at = iso_to_epoch(d.get("detected_at")) or 0.0
                labels[ticker] = Label(
                    ticker=ticker,
                    outcome=outcome,
                    resolved_at=float(resolved_at),
                    status=str(d.get("status") or "finalized"),
                    title=str(d.get("title") or ""),
                    source="resolution_log",
                )

    # --- 2. tracker state (fills gaps only) ------------------------------
    if TRACKER_STATE.exists():
        try:
            state = json.load(open(TRACKER_STATE, encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            state = {}
        for ticker, row in (state or {}).items():
            if not isinstance(row, dict) or not row.get("resolved"):
                continue
            outcome = _clean(row.get("result"))
            if not outcome:
                continue
            existing = labels.get(ticker)
            if existing and existing.outcome != outcome:
                conflicts.append(
                    {"ticker": ticker, "log": existing.outcome, "tracker": outcome}
                )
            if existing:
                continue
            labels[ticker] = Label(
                ticker=ticker,
                outcome=outcome,
                resolved_at=float(iso_to_epoch(row.get("resolved_at")) or 0.0),
                status=str(row.get("status") or "finalized"),
                title=str(row.get("title") or ""),
                source="tracker_state",
            )

    # --- 3. inline lifecycle results (lowest precedence) ------------------
    if archive is not None:
        for ticker, series in archive.series.items():
            if ticker in labels:
                continue
            outcome = None
            stamp = 0.0
            status = ""
            for ts, row_status, row_result in series.results:
                cleaned = _clean(row_result)
                if cleaned:
                    outcome, stamp, status = cleaned, float(ts), row_status
            if outcome:
                labels[ticker] = Label(
                    ticker=ticker,
                    outcome=outcome,
                    resolved_at=stamp,
                    status=status or "finalized",
                    title=series.titles[-1] if series.titles else "",
                    source="inline_lifecycle",
                )
    load_labels.last_conflicts = conflicts  # type: ignore[attr-defined]
    return labels


def complement_conflicts(archive: Archive, labels: dict[str, Label]) -> list[dict]:
    """Automated verification: complementary markets cannot resolve the same way.

    Kalshi lists both sides of a two-outcome event as separate tickers
    (``...-LAL`` and ``...-PHI``).  Exactly one must resolve YES.  Any pair
    where both labels agree is a labelling defect, and this function finds it
    without human inspection — the only reason the single defect in this
    session's data was caught at all.
    """
    from collections import defaultdict

    groups: dict[str, list[str]] = defaultdict(list)
    for ticker in labels:
        event_ticker = ticker.rsplit("-", 1)[0]
        groups[event_ticker].append(ticker)
    conflicts = []
    for event_ticker, tickers in groups.items():
        if len(tickers) != 2:
            continue
        a, b = tickers
        la, lb = labels[a], labels[b]
        if la.outcome == lb.outcome:
            conflicts.append({
                "event_ticker": event_ticker,
                "tickers": [a, b],
                "outcomes": [la.outcome, lb.outcome],
                "titles": [la.title, lb.title],
                "reason": "complementary markets resolved identically",
            })
    return conflicts


def label_conflicts() -> list[dict]:
    """Conflicts seen during the most recent `load_labels` call."""
    return list(getattr(load_labels, "last_conflicts", []))


def label_audit(labels: dict[str, Label], archive: Archive | None = None) -> dict:
    """Coverage statistics for the limitations / audit report."""
    by_category: dict[str, int] = {}
    by_source: dict[str, int] = {}
    resolved_yes = resolved_no = 0
    with_series = 0
    for ticker, label in labels.items():
        by_source[label.source] = by_source.get(label.source, 0) + 1
        if label.outcome == "yes":
            resolved_yes += 1
        else:
            resolved_no += 1
        category = "Other"
        if archive is not None and ticker in archive.series:
            category = archive.series[ticker].category
            with_series += 1
        by_category[category] = by_category.get(category, 0) + 1
    total = len(labels)
    return {
        "labels": total,
        "yes": resolved_yes,
        "no": resolved_no,
        "yes_share": round(resolved_yes / total, 4) if total else 0.0,
        "with_price_series": with_series,
        "by_source": dict(sorted(by_source.items(), key=lambda kv: -kv[1])),
        "by_category": dict(sorted(by_category.items(), key=lambda kv: -kv[1])),
        "conflicts": label_conflicts(),
    }


def labels_path() -> Path:
    return RESOLUTION_LOG
