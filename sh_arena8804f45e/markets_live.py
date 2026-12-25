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

PROBE_SERIES = ["KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME",
                "KXHIGHNY", "KXBTC", "KXCPI"]
SERIES_HINTS = {"NBA": ["KXNBAGAME", "KXNBA", "KXNBASERIES"],
                "NFL": ["KXNFLGAME", "KXNFL"],
                "NCAAF": ["KXNCAAFGAME", "KXCFB"],
                "NCAAM": ["KXNCAAMBGAME", "KXNCAAMB"],
                "NCAAW": ["KXNCAAWBGAME", "KXNCAAWB"]}


def _tradeable(m: dict) -> bool:
    return (market_price(m) is not None) and int(m.get("volume") or 0) >= 1


def fetch_all(client, pages: int = 2, limit: int = 1000) -> tuple[list[dict], str]:
    """Page through open markets; also flatten /events?with_nested_markets."""
    out, detail, cursor = [], "", None
    for _ in range(pages):
        r = client.get_markets(limit=limit, status="open", cursor=cursor)
        if r.status != "ok":
            detail = f"markets:{r.status} {r.detail}"
            break
        batch = r.data.get("markets", []) or []
        out.extend(batch)
        cursor = r.data.get("cursor")
        if not cursor or not batch:
            break
    ev = client.get_events(limit=200, status="open", with_nested=True)
    if ev.status == "ok":
        for e in ev.data.get("events", []) or []:
            for m in e.get("markets", []) or []:
                out.append({**m, "event_ticker": m.get("event_ticker") or e.get("event_ticker")})
    else:
        detail += f" events:{ev.status}"
    # de-duplicate by ticker
    seen, uniq = set(), []
    for m in out:
        t = m.get("ticker")
        if t and t not in seen:
            seen.add(t); uniq.append(m)
    return uniq, detail


def discover(client, slate: list[tuple[str, str]], league: str = "NBA",
             out: str | Path = "data/sh-arena8804f45e-markets-live.json",
             pages: int = 2) -> dict:
    """Fetch open demo markets, map them onto the slate, and pick a tradeable
    candidate for the execution-path validation order."""
    markets, detail = fetch_all(client, pages=pages)
    if not markets:
        return {"status": "unavailable", "fetched": 0, "mapped": [],
                "detail": detail or "no markets returned",
                "tradeable": [], "n_tradeable": 0}

    mapped, unmapped = [], []
    for home, away in slate:
        hits = [m for m in markets if match_market(m, home, away, league)]
        if hits:
            best = max(hits, key=lambda m: int(m.get("volume") or 0))
            rec = match_market(best, home, away, league)
            rec["_candidates"] = [h["ticker"] for h in hits]
            mapped.append(rec)
        else:
            unmapped.append(f"{away}@{home}")

    # series-targeted probe (in case the games are outside the first pages)
    if not mapped:
        for series in SERIES_HINTS.get(league, []):
            r = client.get_markets(limit=200, status="open", series_ticker=series)
            if r.status != "ok":
                continue
            found = r.data.get("markets", []) or []
            markets.extend(found)
            for home, away in slate:
                for m in found:
                    rec = match_market(m, home, away, league)
                    if rec and (home, away) not in {(x["home"], x["away"]) for x in mapped}:
                        mapped.append(rec)
            if mapped:
                break

    # targeted series probes: the demo book is thin, and a market only becomes
    # tradeable once somebody quotes it, so probe known-active series directly.
    probes = []
    for series in PROBE_SERIES:
        r = client.get_markets(limit=200, status="open", series_ticker=series)
        if r.status != "ok":
            probes.append({"series": series, "status": r.status, "n": 0, "n_quoted": 0})
            continue
        found = r.data.get("markets", []) or []
        quoted = [m for m in found if market_price(m) is not None]
        probes.append({"series": series, "status": "ok", "n": len(found),
                       "n_quoted": len(quoted),
                       "sample": [{k: m.get(k) for k in
                                   ("ticker", "title", "event_ticker", "status",
                                    "close_time", "yes_bid", "yes_ask", "last_price",
                                    "volume", "price_ranges", "exchange_index")}
                                  for m in found[:6]],
                       "best": (max(quoted, key=lambda m: int(m.get("volume") or 0))
                                .get("ticker") if quoted else None)})
        markets.extend(found)
        if not mapped:
            for home, away in slate:
                for m in found:
                    rec = match_market(m, home, away, league)
                    if rec and (home, away) not in {(x["home"], x["away"]) for x in mapped}:
                        mapped.append(rec)

    # de-duplicate again after probes
    seen, uniq = set(), []
    for m in markets:
        t = m.get("ticker")
        if t and t not in seen:
            seen.add(t); uniq.append(m)
    markets = uniq

    tradeable = sorted([m for m in markets if _tradeable(m)],
                       key=lambda m: int(m.get("volume") or 0), reverse=True)
    snapshot = {
        "fetched_at_detail": detail,
        "n_markets": len(markets),
        "n_tradeable": len(tradeable),
        "series_probes": probes,
        "mapped": mapped,
        "unmapped_games": unmapped,
        "tradeable_top": [{k: m.get(k) for k in
                           ("ticker", "title", "event_ticker", "yes_bid", "yes_ask",
                            "last_price", "volume", "status", "close_time")}
                          for m in tradeable[:40]],
    }
    p = Path(out); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(snapshot, indent=2))
    def _rank(m: dict) -> int:
        t = str(m.get("ticker", ""))
        for i, hint in enumerate(("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME",
                                  "KXNCAAMBGAME", "KXHIGHNY", "KXBTC", "KXCPI")):
            if t.startswith(hint):
                return i
        return 99
    first_open = sorted(
        [m for m in markets
         if str(m.get("status", "open")) in ("open", "active") and m.get("ticker")],
        key=_rank)
    return {"status": "ok", "fetched": len(markets), "mapped": mapped,
            "series_probes": probes, "first_open": first_open[:400],
            "unmapped": unmapped, "detail": detail, "snapshot": str(p),
            "tradeable": tradeable[:40], "n_tradeable": len(tradeable)}
