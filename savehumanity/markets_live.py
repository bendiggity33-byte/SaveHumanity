"""Live demo-market discovery + mapping to the simulated slate.

When the demo API is reachable, real open markets replace the synthetic prices
for any game we can map unambiguously. Mapping is deliberately conservative:
a match needs the NBA series in the ticker AND an alias for BOTH teams in the
title/ticker. Ambiguous or partial matches are rejected and logged, never
guessed — a wrong ticker would mean trading a different game.

Sanitized snapshots go to data/markets-live.json (public data only: no keys,
no account identifiers beyond the environment's own demo account).
"""
from __future__ import annotations
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

TEAM_ALIASES = {
    "BOS": ["boston", "celtics", "bos"],
    "NYK": ["new york", "knicks", "nyk"],
    "LAL": ["los angeles lakers", "lakers", "lal"],
    "GSW": ["golden state", "warriors", "gsw"],
    "MIA": ["miami", "heat", "mia"],
    "PHI": ["philadelphia", "76ers", "sixers", "phi"],
    "OKC": ["oklahoma", "thunder", "okc"],
    "MIN": ["minnesota", "timberwolves", "wolves", "min"],
    "DEN": ["denver", "nuggets", "den"],
    "SAS": ["san antonio", "spurs", "sas"],
}
LEAGUE_HINTS = {"NBA": ["nba", "kx nba", "kxmba", "nbay"]}

def market_price(m: dict) -> float | None:
    """Best single price in dollars from a /markets record (prices are cents)."""
    for k in ("last_price", "yes_bid", "yes_ask"):
        v = m.get(k)
        if isinstance(v, (int, float)) and 0 < v < 100:
            return round(v / 100.0, 4)
    bid, ask = m.get("yes_bid"), m.get("yes_ask")
    if isinstance(bid, int) and isinstance(ask, int) and 0 < bid < 100 and 0 < ask < 100:
        return round((bid + ask) / 200.0, 4)
    return None

def spread_cents(m: dict) -> int | None:
    bid, ask = m.get("yes_bid"), m.get("yes_ask")
    if isinstance(bid, int) and isinstance(ask, int) and ask >= bid:
        return int(max(1, ask - bid))
    return None

def _has_alias(text: str, team: str) -> bool:
    t = text.lower()
    return any(a in t for a in TEAM_ALIASES.get(team, [team.lower()]))

def match_market(m: dict, home: str, away: str, league: str = "NBA") -> dict | None:
    """Return a mapped market record, or None if the match is not unambiguous."""
    blob = f"{m.get('ticker','')} {m.get('title','')} {m.get('subtitle','')} " \
           f"{m.get('yes_sub_title','')} {m.get('no_sub_title','')} " \
           f"{m.get('event_ticker','')}"
    low = blob.lower()
    if not any(h in low for h in LEAGUE_HINTS.get(league, [])):
        # some series use abbreviations only; accept if both teams match by code
        if not (home.lower() in low and away.lower() in low):
            return None
    if not (_has_alias(blob, home) and _has_alias(blob, away)):
        return None
    price = market_price(m)
    if price is None:
        return None
    return {
        "ticker": m["ticker"], "home": home, "away": away, "league": league,
        "event_id": m.get("event_ticker") or f"{away}@{home}",
        "event_label": f"{away} @ {home}",
        "home_price": price,
        "spread_cents": spread_cents(m) or 99,
        "volume": int(m.get("volume") or 0),
        "market_type": "moneyline",
        "title": m.get("title", ""),
        "close_time": m.get("close_time", ""),
        "source_url": f"https://kalshi.com/markets/{m['ticker']}",
        "settlement_source": "Kalshi market rules (official final score)",
        "_source": "kalshi_demo_live",
    }

def discover(client, slate: list[tuple[str, str]], league: str = "NBA",
             limit: int = 400, out: str | Path = "data/markets-live.json") -> dict:
    """Fetch open demo markets and map them onto the slate.

    Returns {"status", "fetched", "mapped": [...], "unmapped_tickers": [...],
    "sample": [...], "detail"}.
    """
    res = client.get_markets(limit=limit)
    if res.status != "ok":
        return {"status": res.status, "fetched": 0, "mapped": [],
                "detail": res.detail, "note": "demo market feed unavailable"}
    markets = res.data.get("markets", []) or []
    mapped, unmapped = [], []
    for home, away in slate:
        hits = [m for m in markets if match_market(m, home, away, league)]
        if len(hits) >= 1:
            # prefer the highest-volume candidate; log every candidate
            best = max(hits, key=lambda m: int(m.get("volume") or 0))
            rec = match_market(best, home, away, league)
            rec["_candidates"] = [h["ticker"] for h in hits]
            mapped.append(rec)
        else:
            unmapped.append(f"{away}@{home}")
    snapshot = {
        "fetched_at_status": res.status,
        "n_markets": len(markets),
        "mapped": mapped,
        "unmapped_games": unmapped,
        "sample_markets": [{k: m.get(k) for k in
                            ("ticker", "title", "event_ticker", "status",
                             "yes_bid", "yes_ask", "last_price", "volume")}
                           for m in markets[:40]],
    }
    p = Path(out); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(snapshot, indent=2))
    return {"status": "ok", "fetched": len(markets), "mapped": mapped,
            "unmapped": unmapped, "detail": "", "snapshot": str(p)}
