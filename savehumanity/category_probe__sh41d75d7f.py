"""Read-only Kalshi DEMO category-universe probe (issue #206, session arena/41d75d7f).

What it does
------------
* Calls public, UNSIGNED GET endpoints only: ``/exchange/status``, ``/events``
  and ``/markets`` (paginated).  No credentials are read or required.
* Groups open events by Kalshi's ``category`` field, joins markets to their
  event, and records per category: open events, distinct series, open markets,
  two-sided books, and seconds-to-close distribution (for the time x price
  research).  A book is "two-sided" only when ``0 < bid <= ask < 1`` - the same
  rule the price-integrity fix (#87) uses, so dead books never look like prices.
* Appends one summary row per run to an append-only history file so category
  coverage can be tracked over time.

What it does NOT do
-------------------
* It never calls an order, portfolio, or any other signed endpoint.  The
  ``_ReadOnlyGuard`` refuses every path that is not on the allow-list.
* It does not test trade eligibility.  Eligibility is reported only as the
  set of categories whose geo-block message was observed in earlier runs
  (documented, not re-tested) - see ``DOCUMENTED_GEO_BLOCK_CATEGORIES``.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import quote

from .config import KALSHI_DEMO_READ_BASE_URLS
from .kalshi_client import KalshiClient, KalshiError

RESULT_PATH = os.path.join("data", "category_probe", "category_probe__sh41d75d7f.json")
HISTORY_PATH = os.path.join("data", "category_probe", "history__sh41d75d7f.jsonl")
REPORT_PATH = os.path.join("reports", "CATEGORY_REACHABILITY__sh41d75d7f.md")

# The only paths this probe may request.  Anything else raises PermissionError.
ALLOWED_PATH_PREFIXES = ("/exchange/status", "/events?", "/markets?")
FORBIDDEN_FRAGMENTS = ("/orders", "/portfolio", "/order", "/cancel", "/amend", "/batched")

PAGE_LIMIT = 200
# Run 1 (2026-12-28, run 52196440174) hit a 30-page cap on both listings, so the
# event->market join was incomplete (5,996 markets had no event in the listing).
# 150 pages x 200 rows is the new cap; truncation is still recorded, never silent.
MAX_PAGES = 150
# Run 2 (run 52196623337): events complete (17,712, not truncated); markets hit the
# 150 x 200 = 30,000 cap ("markets_truncated": true), so per-category market
# counts were lower bounds only. Markets use the 1,000-row page size and a
# 300-page ceiling (300,000 rows) so the listing is normally complete.
MARKET_PAGE_LIMIT = 1000
MARKET_MAX_PAGES = 300

# Categories named by the user's universe (free text -> Kalshi category labels
# are matched case-insensitively; unmatched observed categories are listed as-is).
UNIVERSE_LABELS = {
    "weather": ["climate and weather", "weather"],
    "culture": ["culture"],
    "crypto": ["crypto"],
    "elections": ["elections"],
    "politics": ["politics"],
    "tech and science": ["science and technology", "tech and science", "tech"],
    "mentions": ["mentions"],
    "economics": ["economics"],
    "commodities": ["commodities"],
    "finance": ["financials", "finance"],
    "companies": ["companies"],
    "sports": ["sports"],
}

# Category names quoted verbatim in Kalshi's 403 geo-block message observed on
# the Actions runner (see reports/LIMITATIONS.md rows 62-64 and issue #110).
# These are DOCUMENTED observations from earlier runs; this probe does not
# re-test them, because testing would require placing an order.
DOCUMENTED_GEO_BLOCK_CATEGORIES = (
    "Sports", "Elections", "Politics", "Culture", "Tech and Science", "Mentions",
)
# The 403 message says "Tech and Science"; Kalshi's category label is
# "Science and Technology". Both must match, or the block total is understated
# (run 52198141826 missed this and was corrected in the next run).
DOCUMENTED_GEO_BLOCK_ALIASES = {"science and technology", "tech and science"}
DOCUMENTED_GEO_BLOCK_MESSAGE = (
    "Trading is not currently allowed in Washington on markets in Sports, "
    "Elections, Politics, Culture, Tech and Science, and Mentions."
)


class _ReadOnlyGuard:
    """Wraps a KalshiClient and refuses anything that is not an allow-listed GET."""

    def __init__(self, client: KalshiClient):
        self._client = client
        self.calls: list[str] = []

    def get(self, path: str) -> dict:
        lowered = path.lower()
        if any(frag in lowered for frag in FORBIDDEN_FRAGMENTS):
            raise PermissionError(f"read-only probe refused forbidden path: {path}")
        if not path.startswith(ALLOWED_PATH_PREFIXES):
            raise PermissionError(f"read-only probe refused non-allow-listed path: {path}")
        self.calls.append(path)
        # signed=False: public endpoints only; no key material is ever sent.
        return self._client.request("GET", path, signed=False)


def _iso_to_epoch(value):
    if not value or not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _price(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def is_two_sided(bid, ask) -> bool:
    """Same rule as the #87 price-integrity fix: a real two-sided book only."""
    return bid is not None and ask is not None and 0 < bid <= ask < 1


def paginate(guard: _ReadOnlyGuard, base_path: str, key: str, max_pages: int | None = None):
    """Collect items across pages. Returns (items, truncated_flag)."""
    items: list[dict] = []
    cursor = None
    for _ in range(max_pages or MAX_PAGES):
        path = base_path + (f"&cursor={quote(cursor, safe='')}" if cursor else "")
        page = guard.get(path)
        items.extend(page.get(key) or [])
        cursor = page.get("cursor") or ""
        if not cursor:
            return items, False
    return items, True  # hit the page cap -> listing is truncated


def is_documented_block(category: str) -> bool:
    low = (category or "").strip().lower()
    if low in DOCUMENTED_GEO_BLOCK_ALIASES:
        return True
    return any(low == c.lower() for c in DOCUMENTED_GEO_BLOCK_CATEGORIES)


def map_universe(category: str) -> str:
    low = (category or "").strip().lower()
    for label, aliases in UNIVERSE_LABELS.items():
        if low in aliases or low == label:
            return label
    return "other"


def build_summary(events: list[dict], markets: list[dict], now_s: float,
                  events_truncated: bool, markets_truncated: bool,
                  exchange: dict | None = None) -> dict:
    """Pure aggregation over already-fetched public data (unit-testable)."""
    event_cat: dict[str, str] = {}
    event_series: dict[str, str] = {}
    per_cat = defaultdict(lambda: {
        "open_events": 0, "series": set(), "open_markets": 0, "two_sided_markets": 0,
        "close_offsets_s": [], "sample_tickers": [], "raw_labels": Counter(),
        "series_open": Counter(), "series_two_sided": Counter(),
    })
    for ev in events:
        cat = (ev.get("category") or "").strip() or "(blank)"
        t = ev.get("event_ticker")
        if t:
            event_cat[t] = cat
            event_series[t] = ev.get("series_ticker") or ""
        bucket = per_cat[cat]
        bucket["open_events"] += 1
        bucket["raw_labels"][cat] += 1
        if ev.get("series_ticker"):
            bucket["series"].add(ev["series_ticker"])

    unmatched_markets = 0
    for m in markets:
        if (m.get("status") or "").lower() not in ("open", "active", ""):
            continue
        t = m.get("event_ticker")
        cat = event_cat.get(t)
        if cat is None:
            unmatched_markets += 1
            cat = "(no event in listing)"
        bucket = per_cat[cat]
        bucket["open_markets"] += 1
        bid, ask = _price(m.get("yes_bid_dollars")), _price(m.get("yes_ask_dollars"))
        series = event_series.get(t) or "(unknown)"
        bucket["series_open"][series] += 1
        if is_two_sided(bid, ask):
            bucket["two_sided_markets"] += 1
            bucket["series_two_sided"][series] += 1
        close_s = _iso_to_epoch(m.get("close_time"))
        if close_s is not None:
            bucket["close_offsets_s"].append(round(close_s - now_s, 1))
        if len(bucket["sample_tickers"]) < 5:
            bucket["sample_tickers"].append({
                "ticker": m.get("ticker"), "title": (m.get("title") or "")[:140],
                "yes_bid": bid, "yes_ask": ask, "close_time": m.get("close_time"),
            })

    categories = []
    for cat, b in sorted(per_cat.items(), key=lambda kv: (-kv[1]["open_markets"], kv[0])):
        offs = sorted(b["close_offsets_s"])
        categories.append({
            "category": cat,
            "universe_label": map_universe(cat),
            "open_events": b["open_events"],
            "series_count": len(b["series"]),
            "open_markets": b["open_markets"],
            "two_sided_markets": b["two_sided_markets"],
            "seconds_to_close_min": offs[0] if offs else None,
            "seconds_to_close_median": round(statistics.median(offs), 1) if offs else None,
            "seconds_to_close_max": offs[-1] if offs else None,
            "documented_geo_block": is_documented_block(cat),
            # Full series list only for the weather category (the focus of the
            # weather research); other categories keep the top-25 view to bound size.
            **({"all_series": [
                {"series": ser, "open_markets": n, "two_sided_markets": b["series_two_sided"][ser]}
                for ser, n in sorted(b["series_open"].items(), key=lambda kv: (-kv[1], kv[0]))
            ]} if cat == "Climate and Weather" else {}),
            "top_series": [
                {"series": ser, "open_markets": n, "two_sided_markets": b["series_two_sided"][ser]}
                for ser, n in b["series_open"].most_common(25)
            ],
            "sample_tickers": b["sample_tickers"],
        })

    universe_cover = {label: [] for label in UNIVERSE_LABELS}
    for c in categories:
        if c["universe_label"] != "other":
            universe_cover[c["universe_label"]].append(c["category"])
    missing_universe = sorted(k for k, v in universe_cover.items() if not v)

    blocked = [c for c in categories if c["documented_geo_block"]]
    unblocked = [c for c in categories if not c["documented_geo_block"]]
    totals = {
        "open_markets_all": sum(c["open_markets"] for c in categories),
        "two_sided_all": sum(c["two_sided_markets"] for c in categories),
        "open_markets_documented_block": sum(c["open_markets"] for c in blocked),
        "two_sided_documented_block": sum(c["two_sided_markets"] for c in blocked),
        "open_markets_not_documented_block": sum(c["open_markets"] for c in unblocked),
        "two_sided_not_documented_block": sum(c["two_sided_markets"] for c in unblocked),
    }
    return {
        "schema": "category_probe.v2",
        "ts_utc": datetime.fromtimestamp(now_s, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "totals": totals,
        "exchange_status": exchange or {},
        "events_seen": len(events),
        "markets_seen": len(markets),
        "events_truncated": events_truncated,
        "markets_truncated": markets_truncated,
        "markets_without_event_in_listing": unmatched_markets,
        "categories": categories,
        "universe_cover": universe_cover,
        "universe_labels_with_no_open_market": missing_universe,
        "documented_geo_block": {
            "categories": list(DOCUMENTED_GEO_BLOCK_CATEGORIES),
            "message_example": DOCUMENTED_GEO_BLOCK_MESSAGE,
            "source": "reports/LIMITATIONS.md rows 62-64; issue #110 (observed, not re-tested here)",
        },
        "eligibility_tested": False,
    }


def run_probe(client: KalshiClient, now_s: float | None = None) -> dict:
    now_s = time.time() if now_s is None else now_s
    guard = _ReadOnlyGuard(client)
    try:
        exchange = guard.get("/exchange/status")
    except KalshiError as e:
        exchange = {"error": str(e)[:200]}
    events, ev_trunc = paginate(guard, f"/events?status=open&limit={PAGE_LIMIT}", "events")
    # mve_filter=exclude drops multivariate (combo/parlay) markets, per the
    # Kalshi docs; they are reported separately as a limitation, not counted.
    markets, mk_trunc = paginate(
        guard, f"/markets?status=open&mve_filter=exclude&limit={MARKET_PAGE_LIMIT}",
        "markets", max_pages=MARKET_MAX_PAGES)
    summary = build_summary(events, markets, now_s, ev_trunc, mk_trunc, exchange)
    summary["status_histogram"] = {
        "events": dict(Counter((e.get("status") or "(none)") for e in events)),
        "markets": dict(Counter((m.get("status") or "(none)") for m in markets)),
    }
    summary["mve_markets_excluded_by_request"] = True
    summary["requests_made"] = len(guard.calls)
    summary["request_paths_sample"] = guard.calls[:3]
    # Session sh36463c76: since the read/trade host split, GETs are routed
    # by _base_for_method — record the EFFECTIVE read host actually used,
    # not just the configured anchor (which may be the trading family).
    summary["base_url"] = getattr(client, "read_base_url", client.base_url)
    summary["configured_base_url"] = client.base_url
    summary["read_base_url"] = summary["base_url"]
    summary["trade_base_url"] = getattr(client, "trade_base_url", client.base_url)
    return summary


def _render_markdown(result: dict) -> str:
    lines = [
        "# Kalshi DEMO category reachability & universe map (sh41d75d7f)",
        "",
        f"- Run (UTC): `{result['ts_utc']}`  ·  base URL: `{result.get('base_url')}`",
        f"- Requests: {result.get('requests_made')} (public GET only; no orders, no credentials)",
        f"- Events seen: {result['events_seen']} (truncated: {result['events_truncated']})  ·  "
        f"Markets seen: {result['markets_seen']} (truncated: {result['markets_truncated']})",
        f"- **Eligibility tested: {result['eligibility_tested']}** - this probe cannot place orders, so "
        "tradability per category is NOT verified here.",
        "",
        "## Category table (open markets, ranked)",
        "",
        "| Category | Universe label | Open events | Series | Open markets | Two-sided books | Median sec to close | Documented geo-block |",
        "|---|---|---:|---:|---:|---:|---:|:---:|",
    ]
    for c in result["categories"]:
        lines.append(
            f"| {c['category']} | {c['universe_label']} | {c['open_events']} | {c['series_count']} | "
            f"{c['open_markets']} | {c['two_sided_markets']} | {c['seconds_to_close_median']} | "
            f"{'yes' if c['documented_geo_block'] else 'no'} |"
        )
    lines += ["", "## Top series per category (open markets / two-sided books)", ""]
    for c in result["categories"]:
        if c["open_markets"] < 50 or not c.get("top_series"):
            continue
        tops = ", ".join(f"`{t['series']}` {t['open_markets']}/{t['two_sided_markets']}"
                         for t in c["top_series"][:8])
        lines.append(f"- **{c['category']}** ({c['open_markets']} open): {tops}")
    lines += ["", "## Universe coverage", "", "| Universe label | Observed Kalshi categories |", "|---|---|"]
    for label, cats in result["universe_cover"].items():
        lines.append(f"| {label} | {', '.join(cats) if cats else '**none observed**'} |")
    t = result.get("totals", {})
    if t:
        lines += [
            "",
            "## Totals",
            "",
            f"- Open markets (all categories): **{t['open_markets_all']}**, two-sided books: **{t['two_sided_all']}** "
            f"({100 * t['two_sided_all'] / max(t['open_markets_all'], 1):.1f}%).",
            f"- In the documented-block categories: {t['open_markets_documented_block']} open, "
            f"{t['two_sided_documented_block']} two-sided.",
            f"- Not in the documented-block list: {t['open_markets_not_documented_block']} open, "
            f"{t['two_sided_not_documented_block']} two-sided. **Tradability of these is untested.**",
            "",
        ]
    lines += [
        "## Documented geo-block (not re-tested)",
        "",
        f"Categories named in the observed 403: {', '.join(result['documented_geo_block']['categories'])}.",
        "Categories absent from that list were NOT observed blocked, but were also NOT tested by an order.",
        "",
        f"> {result['documented_geo_block']['message_example']}",
        "",
        f"Source: {result['documented_geo_block']['source']}",
        "",
    ]
    return "\n".join(lines) + "\n"


def _append_history(result: dict, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    row = {
        "ts_utc": result["ts_utc"],
        "events_seen": result["events_seen"],
        "markets_seen": result["markets_seen"],
        "truncated": [result["events_truncated"], result["markets_truncated"]],
        "categories": {c["category"]: c["open_markets"] for c in result["categories"]},
    }
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base-url", default=KALSHI_DEMO_READ_BASE_URLS[0])
    ap.add_argument("--out", default=RESULT_PATH)
    ap.add_argument("--history", default=HISTORY_PATH)
    ap.add_argument("--report", default=REPORT_PATH)
    ap.add_argument("--render-only", action="store_true",
                    help="re-render the markdown report from --out without any network call")
    args = ap.parse_args(argv)

    if args.render_only:
        with open(args.out, encoding="utf-8") as fh:
            result = json.load(fh)
    else:
        client = KalshiClient(base_url=args.base_url)  # no key: public endpoints only
        try:
            result = run_probe(client)
        except KalshiError as e:
            result = {"error": str(e)[:300], "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
            os.makedirs(os.path.dirname(args.out), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(result, fh, indent=2, sort_keys=True)
            print(json.dumps(result))
            return 1  # log the failure; never retry orders from this path
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, sort_keys=True)
        _append_history(result, args.history)

    os.makedirs(os.path.dirname(args.report), exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as fh:
        fh.write(_render_markdown(result))
    print(f"events={result.get('events_seen')} markets={result.get('markets_seen')} "
          f"categories={len(result.get('categories', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
