"""Kalshi DEMO market ingest (public REST, cursor-paged).

Schema verified against the official Kalshi API reference
(https://docs.kalshi.com/api-reference/market/get-markets, fetched 2026-12-25):
  * prices are dollar STRINGS: yes_bid_dollars, yes_ask_dollars, last_price_dollars
  * sizes are fixed-point strings: volume_fp, open_interest_fp
  * paging: pass `cursor` back exactly; stop when the returned cursor is empty
  * status filter values: unopened | open | paused | closed | settled
Legacy integer-cent fields (yes_bid, last_price, ...) are read only as a fallback.
Every row carries source + retrieved_at so downstream analysis can audit it.
"""
from __future__ import annotations

import json
import time

from .config import Config, KALSHI_DEMO_BASE_URLS, categorize_series
from .sports_coverage import EXPANDED_MATCH_SERIES, EXPANDED_PROP_SERIES

# Series-prefix -> league. Conservative: anything not listed stays None (unclassified).
# TODO(verify): confirm each prefix against the official Kalshi series list before relying on it.
# Expansion wave (session arena/145520e3, 2026-12-30): every prefix below was
# verified against stored demo-DB titles (see sports_coverage.SPORTS_COVERAGE
# for per-sport evidence). league_for matches longest-prefix-first, so e.g.
# KXLALIGA2GAME resolves via KXLALIGA and KXEFLL1GAME via KXEFL.
LEAGUE_PREFIXES = {
    "KXNBA": "NBA",
    "KXNFL": "NFL",
    "KXNCAAF": "NCAA-FB",
    "KXNCAAMB": "NCAA-MB",
    "KXNCAAWB": "NCAA-WB",
    # --- expanded sports (2026-12-30 audit) ---
    "KXNHL": "NHL",
    "KXEPL": "EPL",
    "KXLALIGA": "La Liga",
    "KXSERIEA": "Serie A", "KXSERIEB": "Serie B", "KXSERIEC": "Serie C",
    "KXBUNDESLIGA": "Bundesliga",
    "KXLIGAMX": "Liga MX",
    "KXSAUDIPL": "Saudi Pro League",
    "KXUAEPL": "UAE Pro League",
    "KXISRPL": "Israeli Premier League",
    "KXEFL": "EFL",
    "KXSCOTTISHPREM": "Scottish Premiership",
    "KXTHAIL1": "Thai League 1",
    "KXBOTOLA": "Botola",
    "KXALEAGUE": "A-League",
    "KXARGLNB": "Liga Profesional Argentina",
    "KXLIGAPORTUGAL": "Liga Portugal",
    "KXITF": "Tennis",
    "KXT20MATCH": "Cricket", "KXODIMATCH": "Cricket", "KXWT20MATCH": "Cricket",
    "KXBOXING": "Boxing",
    "KXPGATOUR": "PGA Tour",
    "KXPREMMATCH": "Premiership Rugby",
}


def _dollars(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if 0.0 <= f <= 1.0 else None


def price_usd(m: dict, field: str):
    """Return a USD (0..1) price for `field` ('yes_bid', 'yes_ask', 'last_price')."""
    d = _dollars(m.get(f"{field}_dollars"))
    if d is not None:
        return d
    legacy = m.get(field)
    if isinstance(legacy, (int, float)) and 0 <= legacy <= 100:
        return legacy / 100.0
    return None


def league_for(series_ticker: str | None, ticker: str) -> str | None:
    s = (series_ticker or ticker or "").upper()
    for prefix in sorted(LEAGUE_PREFIXES, key=len, reverse=True):
        if s.startswith(prefix):
            return LEAGUE_PREFIXES[prefix]
    return None


def row_from_market(m: dict, cfg: Config, retrieved_at: float | None = None) -> dict | None:
    ticker = m.get("ticker")
    if not ticker:
        return None
    series = m.get("series_ticker")
    if not series and m.get("event_ticker"):
        series = m["event_ticker"].split("-")[0]
    yes_bid = price_usd(m, "yes_bid")
    yes_ask = price_usd(m, "yes_ask")
    # Live-book mid ONLY (session sh_4b843912): averaging a dead book
    # (0/0 -> $0.00, 0/100 -> $0.50) poisoned 91.7% of stored markets rows
    # and downstream exit/pricing decisions. Mirrors price_tracker tick rule.
    from .price_tracker import live_book_mid
    yes_mid = live_book_mid(yes_bid, yes_ask)
    # Official Get Markets payloads carry no `category` field (verified
    # 2026-12-25 against docs.kalshi.com/api-reference/market/get-markets);
    # if a future revision adds one, prefer it verbatim over our mapping.
    api_category = m.get("category")
    return {
        "ticker": ticker,
        "event_ticker": m.get("event_ticker"),
        "series_ticker": series,
        "title": m.get("title") or m.get("subtitle") or m.get("yes_sub_title"),
        "category": str(api_category) if api_category else categorize_series(series or ticker, cfg),
        "league": league_for(series, ticker),
        "yes_bid": yes_bid,
        "yes_ask": yes_ask,
        "yes_mid": yes_mid,
        "last_price": price_usd(m, "last_price"),
        "open_interest": _num(m.get("open_interest_fp", m.get("open_interest"))),
        "volume": _num(m.get("volume_fp", m.get("volume"))),
        "close_time": m.get("close_time"),
        "status": m.get("status"),
        # Tick grid (#111): raw price_ranges JSON so order entry can snap
        # to the market's own bands instead of assuming 1-cent ticks.
        "price_ranges": json.dumps(m.get("price_ranges")) if m.get("price_ranges") is not None else None,
        "source": "kalshi_demo",
        "retrieved_at": retrieved_at or time.time(),
    }


def _num(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def fetch_open_markets(client, *, max_pages: int = 20, page_size: int = 200, exclude_mve: bool = True,
                       series_ticker: str | None = None, status: str = "open"):
    """Return (rows, pages_fetched, truncated). Dedupes by ticker. Demo-only client.
    exclude_mve drops multivariate combo markets (mostly unpriced) so single-event markets are sampled.
    series_ticker restricts the listing to one series (per-series fetch).
    status is any Kalshi Get Markets status filter (open|closed|settled|...;
    verified against the official reference 2026-12-25)."""
    seen, out, cursor, pages = set(), [], None, 0
    while pages < max_pages:
        kw = {"mve_filter": "exclude"} if exclude_mve else {}
        if series_ticker:
            kw["series_ticker"] = series_ticker
        resp = client.get_markets(status=status, limit=page_size, cursor=cursor, **kw)
        pages += 1
        for m in resp.get("markets", []) or []:
            if m.get("ticker") and m["ticker"] not in seen:
                seen.add(m["ticker"])
                out.append(m)
        cursor = resp.get("cursor") or None
        if not cursor:
            return out, pages, False
    return out, pages, True  # truncated: more pages exist


# Full-game sports series fetched explicitly per-series (sh3b07645c). The
# global newest-first listing is crowded out by high-count combo series
# (2026-12-25 demo DB: KXMVECROSSCATEGORY 1104 + KXMVEONEMISS 836 rows vs
# only 4 KXNBAGAME rows in the 20-page global cap). KXNBAGAME/KXNFLGAME/
# KXNCAAMBGAME/KXNCAAWBGAME are present in the stored demo universe;
# KXNCAAFGAME appears in stored price-series artefacts. VERIFY each against
# the official Kalshi series list before relying on it for a new league —
# a wrong name returns zero rows, never wrong rows.
SPORTS_FULLGAME_SERIES = ("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME",
                          "KXNCAAMBGAME", "KXNCAAWBGAME",
                          # Expansion (arena/145520e3): the only new
                          # slate-shaped series — verified 2 complementary
                          # legs x 22 events in the stored universe. Soccer
                          # *GAME series are three-way (incl. TIE), tennis/
                          # cricket are player/team-fragment codes, golf is
                          # an outright field: those ride EXPANDED_MATCH_SERIES
                          # (research ingest + resolution sweeps) and are
                          # deliberately NOT full-game slate series.
                          "KXNHLGAME")

# Verified live US weather series + active non-sports research series
# (category_probe__sh41d75d7f.json, 2026-12-28T00:57Z).
WEATHER_RESEARCH_SERIES = (
    "KXHIGHNY", "KXHIGHCHI", "KXHIGHMIA", "KXHIGHPHIL", "KXHIGHLAX",
    "KXHIGHDEN", "KXHIGHAUS", "KXHIGHTHOU", "KXHIGHTSFO", "KXHIGHTATL",
    "KXHIGHTBOS", "KXHIGHTDAL", "KXHIGHTDC", "KXHIGHTEWR", "KXHIGHTLV",
    "KXHIGHTMIN", "KXHIGHTNOLA", "KXHIGHTOKC", "KXHIGHTORL", "KXHIGHTPHX",
    "KXHIGHTSATX", "KXHIGHTSAN", "KXHIGHTSDF", "KXHIGHTSEA", "KXHIGHTTRN",
    "KXLOWTNYC", "KXLOWTCHI", "KXLOWTMIA", "KXLOWTLAX", "KXLOWTDEN",
    "KXLOWTAUS", "KXLOWTPHIL", "KXRAINNYC", "KXRAIN",
)
NON_SPORTS_RESEARCH_SERIES = (
    "KXBTCD", "KXBTC", "KXETH", "KXINXU", "KXFED",
    # Session arena/2f20767d (2026-12-29): every series below is already
    # present in the stored demo DB with verified titles (counts from a
    # 2026-12-29 audit of data/savehumanity.db): XRP/SOL/BNB/HYPE/DOGE
    # crypto closes, Nasdaq-100 hourly levels (2,612 rows), WTI weekly,
    # copper daily close ("Will the copper close price be above ...").
    "KXETHD", "KXBNB", "KXHYPE", "KXDOGE", "KXXRP", "KXXRPD",
    "KXSOL", "KXNASDAQ100U", "KXWTIW", "KXCOPPERD",
)
# Politics count/approval series with titles verified in the stored demo DB
# (session arena/2f20767d audit): presidential actions, executive orders,
# nominations, RCP/VoteHub approval averages, ActBlue top fundraiser,
# Truth Social endorsements, Mamdani executive orders. These are weekly
# count contracts — the Mentions/Politics count models price them.
POLITICS_RESEARCH_SERIES = (
    "KXTRUMPACT", "KXTRUMPACTD", "KXEOWEEK", "KXTRUMPNOMNUM",
    "KXAPRPOTUS", "KXVHAPRPOTUS", "KXTRUMPAPPROVE", "KXTRUMPVH",
    "KXACTBLUETOP", "KXTRUMPENDORSEMENTS", "KXMAMDANIEO",
)
MENTIONS_RESEARCH_SERIES = (
    "KXTRUTHSOCIAL", "KXTRUTHSOCIALD", "KXTRUMPPHOTO",
)
CULTURE_RESEARCH_SERIES = (
    "KXYTVIEWSHIGH", "KXYTVIEWSW", "KXARTISTSTREAMSY",
    "KX1SONGMEXICO", "KX2SONGMEXICO",
)
# Kalshi's own /events `category` labels targeted by dynamic discovery
# (labels verbatim from category_probe history, 2026-12-28: Elections
# 19,959 and Entertainment 12,325 open markets were invisible to the
# series-list ingest because the global newest-first listing crowds them
# out). Discovery pulls series_tickers from the listing itself — no
# ticker is ever guessed.
DISCOVERY_CATEGORY_LABELS = (
    "Elections", "Politics", "Mentions", "Entertainment", "Culture",
    "Climate and Weather", "Economics", "Financials", "Commodities",
    "Companies", "Science and Technology", "Crypto",
)
# Expansion (arena/145520e3): Kalshi's own /events category for sports,
# discovered in a SEPARATE capped pass so the sports universe (incl. any
# future MMA/UFC, golf or rugby series — none guessed here) cannot crowd
# out the research categories above, or vice versa. Series come from the
# live listing itself; a wrong/absent label simply discovers nothing.
SPORTS_DISCOVERY_LABELS = ("Sports",)
# Default per-series resolution sweeps (session arena/2f20767d): sports
# full-game (frozen sh5b82e809 behaviour) PLUS the verified non-sports
# research series, so weather/politics/mentions/culture/crypto settlement
# outcomes are tracked with the same anti-crowding protection sports got.
# Bounded subset of the weather city list to keep the hourly sweep sane.
RESEARCH_RESOLUTION_SERIES = (
    SPORTS_FULLGAME_SERIES
    # Expansion (arena/145520e3): expanded match-winner series get the same
    # anti-crowding settled sweeps (soccer 3-way, tennis, cricket, boxing,
    # rugby, golf outright). Prop series settle via the global/targeted
    # sweeps; adding them here would multiply hourly pages for little gain.
    + EXPANDED_MATCH_SERIES
    + WEATHER_RESEARCH_SERIES[:14]
    + NON_SPORTS_RESEARCH_SERIES
    + POLITICS_RESEARCH_SERIES
    + MENTIONS_RESEARCH_SERIES
    + CULTURE_RESEARCH_SERIES
)
# Expansion (arena/145520e3): NHL + EPL headline props appended from the
# registry-verified EXPANDED_PROP_SERIES.
SPORTS_PROP_SERIES = (
    "KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT",
    "KXNBASPREAD", "KXNBATOTAL",
    "KXNFLPASSYDS", "KXNFLRSHYDS", "KXNFLRECYDS", "KXNFLREC",
    "KXNFLTD", "KXNFLSPREAD", "KXNFLTOTAL",
) + EXPANDED_PROP_SERIES


def discover_category_series(client, *, categories=DISCOVERY_CATEGORY_LABELS,
                             max_pages: int = 30, page_size: int = 1000) -> dict[str, str]:
    """Discover open series_tickers per Kalshi /events category (public GET).

    Returns {series_ticker: kalshi_category_label} for events whose own
    ``category`` field matches ``categories`` (case-insensitive). This is
    the category_probe pattern lifted into the collector: elections /
    politics / mentions / entertainment series are found from the live
    listing instead of being hard-coded (no invented tickers, ever).
    Fail-soft: a client without ``get_events`` or a failed page returns
    whatever was collected so far (possibly {}); callers log and continue.
    """
    wanted = {str(c).strip().lower() for c in categories}
    found: dict[str, str] = {}
    if not hasattr(client, "get_events"):
        return found
    cursor = None
    for _ in range(max_pages):
        try:
            resp = client.get_events(status="open", limit=page_size, cursor=cursor) or {}
        except Exception:
            break
        for ev in resp.get("events") or []:
            cat = str(ev.get("category") or "").strip()
            if cat.lower() not in wanted:
                continue
            series = ev.get("series_ticker")
            if not series and ev.get("event_ticker"):
                series = str(ev["event_ticker"]).split("-")[0]
            if series:
                found.setdefault(str(series), cat)
        cursor = resp.get("cursor") or None
        if not cursor:
            break
    return found


def upsert_market_rows(conn, raw: list[dict], cfg: Config,
                       retrieved_at: float | None = None) -> int:
    """Upsert raw Kalshi market payloads into `markets` (link-preserving).

    Shared by the paged listing ingest and targeted ticker polling so both
    paths write identical rows through one code path. Returns the number of
    rows written.
    """
    ts = time.time() if retrieved_at is None else retrieved_at
    n = 0
    for m in raw:
        r = row_from_market(m, cfg, ts)
        if r is None:
            continue
        existing = conn.execute(
            "SELECT m.game_id,m.market_kind,m.side_team,m.line,m.source,m.league,"
            "g.source AS game_source FROM markets m "
            "LEFT JOIN games g ON g.game_id=m.game_id WHERE m.ticker=?",
            (r["ticker"],)).fetchone()
        # Never carry synthetic or orphaned linkage into a live row. Use an
        # UPSERT rather than INSERT OR REPLACE so verified linkage can survive
        # a refresh without being deleted and recreated implicitly.
        preserve = bool(existing and existing["source"] == "kalshi_demo"
                        and existing["game_id"] is not None
                        and existing["game_source"] not in (None, "SEED_SYNTHETIC"))
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,"
            "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,market_kind,"
            "side_team,line,source,retrieved_at,price_ranges) "
            "VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(ticker) DO UPDATE SET "
            "event_ticker=excluded.event_ticker, series_ticker=excluded.series_ticker, "
            "title=excluded.title, category=excluded.category, "
            "league=COALESCE(excluded.league, markets.league), "
            "yes_bid=excluded.yes_bid, yes_ask=excluded.yes_ask, yes_mid=excluded.yes_mid, "
            "last_price=excluded.last_price, open_interest=excluded.open_interest, "
            "volume=excluded.volume, close_time=excluded.close_time, "
            "game_id=excluded.game_id, market_kind=excluded.market_kind, "
            "side_team=excluded.side_team, line=excluded.line, "
            "source=excluded.source, retrieved_at=excluded.retrieved_at, "
            "price_ranges=COALESCE(excluded.price_ranges, markets.price_ranges)",
            (r["ticker"], r["event_ticker"], r["series_ticker"], r["title"], r["category"],
             existing["league"] if preserve and existing["league"] else r["league"],
             r["yes_bid"], r["yes_ask"], r["yes_mid"], r["last_price"], r["open_interest"], r["volume"],
             r["close_time"], existing["game_id"] if preserve else None,
             existing["market_kind"] if preserve else None,
             existing["side_team"] if preserve else None,
             existing["line"] if preserve else None, r["source"], r["retrieved_at"],
             r.get("price_ranges")))
        n += 1
    conn.commit()
    return n


def ingest_tracked_markets(conn, client, cfg: Config, tickers, summary: dict) -> int:
    """Poll an explicit list of Kalshi DEMO tickers and upsert live quotes.

    Canonical replacement for the frozen legacy `savehumanity_534a81c9`
    ticker poller: demo-host guard, per-ticker failure isolation (logged to
    limitations, never raises), and the same link-preserving upsert as the
    paged listing ingest. An empty/blank ticker list is refused (no API
    calls) and recorded in ``summary`` so callers can surface it loudly.
    """
    from .db import log_limitation
    base_url = getattr(client, "base_url", None)
    if base_url is not None:
        try:
            from .kalshi_client import _assert_demo_base_url
            base_url = _assert_demo_base_url(base_url)
        except Exception as e:
            summary.setdefault("errors", []).append(f"refused non-demo market client: {e}")
            log_limitation(conn, "kalshi", f"non-demo market client refused: {e}",
                           "no tracked-ticker fetch performed", "use an exact Kalshi demo base URL",
                           status="open")
            return 0
    clean = [str(t).strip() for t in (tickers or ()) if str(t or "").strip()]
    summary["tracked_tickers_requested"] = len(clean)
    if not clean:
        msg = "tracked ticker list is empty — no API calls made"
        summary.setdefault("errors", []).append(msg)
        log_limitation(conn, "kalshi", msg, "no price ticks recorded this run",
                       "set TRACKED_TICKERS to one or more demo tickers", status="open")
        return 0
    ts = time.time()
    raw: list[dict] = []
    for ticker in dict.fromkeys(clean):
        try:
            resp = client.get_market(ticker) or {}
            m = resp.get("market") if isinstance(resp, dict) and "market" in resp else resp
            if isinstance(m, dict) and m.get("ticker"):
                raw.append(m)
            else:
                summary.setdefault("errors", []).append(f"tracked ticker {ticker}: empty response")
        except Exception as e:
            summary.setdefault("errors", []).append(f"tracked ticker {ticker}: {e}")
            log_limitation(conn, "kalshi", f"tracked ticker poll failed ({ticker}): {e}",
                           "that ticker's price series is stale this run",
                           "verify ticker id / demo host reachability", status="open")
    n = upsert_market_rows(conn, raw, cfg, ts)
    summary["tracked_tickers_fetched"] = n
    return n


def ingest_kalshi_markets(conn, client, cfg: Config, summary: dict, max_pages: int = 20,
                          sports_series=SPORTS_FULLGAME_SERIES, series_max_pages: int = 10,
                          extra_series: tuple[str, ...] = (), include_global: bool = True) -> int:
    """Fetch open DEMO markets and upsert them into `markets`. Returns row count.

    Passes, deduped by ticker: (1) the global paged listing (price-time
    universe across all categories), (2) one paged fetch per sports
    full-game series so the game universe cannot be crowded out by combo
    series ahead of it in the global listing, and (3) optional per-series
    fetches for ``extra_series`` (e.g. US weather, crypto, finance/econ,
    player props). Per-series failures are logged and never abort the run."""
    from .db import log_limitation
    base_url = getattr(client, "base_url", None)
    if base_url is not None:
        try:
            from .kalshi_client import _assert_demo_base_url
            base_url = _assert_demo_base_url(base_url)
        except Exception as e:
            summary.setdefault("errors", []).append(f"refused non-demo market client: {e}")
            log_limitation(conn, "kalshi", f"non-demo market client refused: {e}",
                           "no market fetch or ingestion performed", "use an exact Kalshi demo base URL", status="open")
            return 0
    else:
        # Offline fake clients in tests do not implement a transport.  Real
        # pipeline clients always carry an exact validated demo base URL.
        base_url = KALSHI_DEMO_BASE_URLS[0]
    ts = time.time()
    if include_global:
        try:
            raw, pages, truncated = fetch_open_markets(client, max_pages=max_pages)
        except Exception as e:  # network/auth/schema: log, never crash the run
            summary.setdefault("errors", []).append(f"Kalshi market fetch failed: {e}")
            log_limitation(conn, "kalshi", f"market fetch failed: {e}",
                           "no fresh Kalshi prices this run", "retry next run; check demo host", status="open")
            return 0
    else:
        # Discovery-only pass (session arena/2f20767d): per-series fetches
        # below still run; the global listing is deliberately skipped so a
        # second provenance batch does not masquerade as the global one.
        raw, pages, truncated = [], 0, False
    merged: dict[str, dict] = {m["ticker"]: m for m in raw if m.get("ticker")}
    summary["kalshi_sports_series_fetched"] = {}
    for series in sports_series or ():
        try:
            srows, spages, strunc = fetch_open_markets(
                client, max_pages=series_max_pages, series_ticker=series)
        except Exception as e:  # one bad series must not lose the rest
            summary.setdefault("errors", []).append(f"Kalshi series fetch failed ({series}): {e}")
            log_limitation(conn, "kalshi", f"series fetch failed ({series}): {e}",
                           "that sports universe is stale this cycle",
                           "verify series_ticker against official series list", status="open")
            continue
        for m in srows:
            if m.get("ticker"):
                merged[m["ticker"]] = m
        summary["kalshi_sports_series_fetched"][series] = len(srows)
        if strunc:
            log_limitation(conn, "kalshi", f"series {series} truncated at {series_max_pages} pages",
                           "that sports universe is incomplete this run",
                           "raise series_max_pages or narrow by event_ticker", status="open")
    if extra_series:
        summary["kalshi_extra_series_fetched"] = {}
        sports_set = set(sports_series or ())
        for series in extra_series:
            if not series or series in sports_set:
                continue
            try:
                srows, _sp, _str = fetch_open_markets(
                    client, max_pages=min(4, series_max_pages), series_ticker=series)
            except Exception as e:
                summary.setdefault("errors", []).append(f"Kalshi extra series fetch failed ({series}): {e}")
                continue
            for m in srows:
                if m.get("ticker"):
                    merged[m["ticker"]] = m
            summary["kalshi_extra_series_fetched"][series] = len(srows)
    raw = list(merged.values())
    # Record the exact combined raw batch after global and per-series fetches.
    # This preserves the branch's payload-hash provenance while retaining the
    # new per-series universe recovery and per-series failure isolation.
    from .sports_data import record_ingestion
    raw_payload = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
    ingestion = record_ingestion(
        conn, "kalshi_demo", f"{base_url.rstrip('/')}/markets", raw_payload,
        "kalshi_demo_markets", len(raw), f"pages={pages};truncated={truncated}",
        retrieved_at=ts)
    summary["kalshi_market_payload_sha256"] = ingestion["sha256"]
    n = upsert_market_rows(conn, raw, cfg, ts)
    summary["kalshi_markets_fetched"] = n
    summary["kalshi_market_pages"] = pages
    if truncated:
        log_limitation(conn, "kalshi", f"market listing truncated at {max_pages} pages",
                       "universe incomplete this run", "raise max_pages or filter by series", status="open")
    return n


def ingest_research_markets(conn, client, cfg: Config, summary: dict, *, max_pages: int = 20,
                            series_max_pages: int = 10, discover: bool = True,
                            discovery_max_series: int = 120,
                            sports_discovery_max_series: int = 80,
                            discovery_max_pages: int = 30) -> int:
    """Ingest the full research universe in one provenance batch.

    Sports full-game + props, US/weather, crypto/finance/econ/commodities,
    politics, mentions and culture series (title-verified lists above),
    PLUS dynamic discovery: open series_tickers listed under Kalshi's own
    Elections/Politics/Mentions/Entertainment/Climate-and-Weather/etc.
    categories (session arena/2f20767d). Discovery is fail-soft — a client
    or network failure yields the static lists only, logged in `summary`.
    Note (audit finding): before this session this function had NO
    production caller — the pipeline ingested the global listing + sports
    series only, which is exactly how Elections reached 0 stored markets
    while 19,959 sat in the live listing (category_probe 2026-12-28).
    """
    from .db import log_limitation
    extra = (WEATHER_RESEARCH_SERIES + NON_SPORTS_RESEARCH_SERIES
             + SPORTS_PROP_SERIES + POLITICS_RESEARCH_SERIES
             + MENTIONS_RESEARCH_SERIES + CULTURE_RESEARCH_SERIES
             # Expansion (arena/145520e3): verified expanded match-winner
             # series (NHL/soccer/tennis/golf/cricket/boxing/rugby). These
             # ride the bounded extra_series pass (<=4 pages/series); the
             # registry in sports_coverage.py is the evidence record.
             + EXPANDED_MATCH_SERIES)
    if discover:
        try:
            found = discover_category_series(client, max_pages=discovery_max_pages)
        except Exception as e:  # discover_category_series is fail-soft; belt & braces
            found = {}
            summary.setdefault("errors", []).append(f"category discovery failed: {e}")
        summary["discovered_category_series"] = dict(list(found.items())[:discovery_max_series])
        summary["discovered_category_series_total"] = len(found)
        if not found:
            log_limitation(conn, "kalshi",
                           "category discovery returned no series (client/network/listing shape?)",
                           "elections/politics/mentions/culture ingest falls back to static verified lists",
                           "check GET /events reachability from Actions egress", status="open")
        extra = extra + tuple(s for s in found if s not in extra)[:discovery_max_series]
        # Separate Sports discovery pass (arena/145520e3): finds live sports
        # series from Kalshi's own category=Sports listing — this is how
        # MMA/golf-futures/etc. enter coverage with zero guessed tickers.
        # Fail-soft exactly like the pass above; capped independently.
        try:
            found_sports = discover_category_series(
                client, categories=SPORTS_DISCOVERY_LABELS,
                max_pages=discovery_max_pages)
        except Exception as e:
            found_sports = {}
            summary.setdefault("errors", []).append(f"sports discovery failed: {e}")
        summary["discovered_sports_series"] = dict(
            list(found_sports.items())[:sports_discovery_max_series])
        summary["discovered_sports_series_total"] = len(found_sports)
        extra = extra + tuple(s for s in found_sports
                              if s not in extra)[:sports_discovery_max_series]
    return ingest_kalshi_markets(
        conn, client, cfg, summary, max_pages=max_pages,
        sports_series=SPORTS_FULLGAME_SERIES, series_max_pages=series_max_pages,
        extra_series=extra,
    )


def _upsert_resolution_row(conn, m: dict, cfg: Config, ts: float) -> bool:
    ticker = m.get("ticker")
    result = str(m.get("result") or "").strip().lower()
    if not ticker or result not in ("yes", "no"):
        return False
    r = row_from_market(m, cfg, ts)
    conn.execute(
        "INSERT INTO market_resolutions(ticker,series_ticker,category,title,result,"
        "close_time,settlement_ts,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?) "
        "ON CONFLICT(ticker) DO UPDATE SET series_ticker=excluded.series_ticker, "
        "category=excluded.category, title=excluded.title, result=excluded.result, "
        "close_time=excluded.close_time, settlement_ts=excluded.settlement_ts, "
        "source=excluded.source, retrieved_at=excluded.retrieved_at",
        (ticker, r["series_ticker"] if r else m.get("series_ticker"),
         r["category"] if r else "Other",
         r["title"] if r else m.get("title"),
         result, m.get("close_time"), m.get("settlement_ts"),
         "kalshi_demo", ts))
    return True


def ingest_resolutions(conn, client, cfg: Config, summary: dict, max_pages: int = 3, *,
                       series_tickers: tuple[str, ...] | None = None,
                       tracked_tickers: tuple[str, ...] = (),
                       include_db_open: bool = False,
                       sports_series=None,
                       series_max_pages: int = 3) -> int:
    """Track events until resolution via global + per-series + targeted DEMO queries.

    1. Global sweep with ``status=settled`` (up to ``max_pages``).
    2. Per-series settled sweeps so sports/weather/crypto resolutions are not
       crowded out: ``series_tickers`` adds explicit series (2 pages each);
       when omitted entirely (None), the session sh5b82e809 default of the
       five full-game sports series applies (``sports_series`` /
       ``series_max_pages`` bound it). Session evidence: the generic sweep
       alone captured 600 resolutions but ZERO KXNBAGAME moneylines — FX
       15-minute/hourly series settle continuously and crowd the newest-first
       generic listing while a game market settles once; the frozen v1
       settlement replay therefore joined 0/243 signals until per-series
       pulls landed (600 KXNBAGAME resolutions ingested live 2026-12-29).
    3. Targeted single-market lookups (``tracked_tickers``, plus DB
       open/resting trades & active weather/signal tickers when
       ``include_db_open=True``) via ``GET /markets/{ticker}``, capturing both
       ``status='settled'`` and ``status='finalized'`` outcomes with ``yes``/``no``.

    A later provisional->final update overwrites; rows without a result are
    skipped, never guessed. Best-effort: per-series failures are logged and
    never raise. Returns rows stored."""
    from .db import log_limitation
    if series_tickers is None:
        # Session arena/2f20767d: default now also sweeps the verified
        # non-sports research series (weather subset, crypto/finance,
        # politics, mentions, culture) with the same anti-crowding
        # protection sports received in sh5b82e809. Passing
        # ``sports_series`` explicitly keeps the old sports-only default.
        series_tickers = (tuple(sports_series) if sports_series is not None
                          else RESEARCH_RESOLUTION_SERIES)
    ts = time.time()
    seen_markets: dict[str, dict] = {}
    try:
        raw, _pages, _trunc = fetch_open_markets(client, max_pages=max_pages, status="settled")
        for m in raw:
            if m.get("ticker"):
                seen_markets[m["ticker"]] = m
    except Exception as e:
        summary.setdefault("errors", []).append(f"Kalshi resolution sweep failed: {e}")
        log_limitation(conn, "kalshi", f"resolution sweep failed: {e}",
                       "event resolutions stale this run; live ticks continue",
                       "retry next run; check demo host", status="open")
        if not series_tickers and not tracked_tickers and not include_db_open:
            return 0

    for series in series_tickers or ():
        try:
            srows, _sp, _st = fetch_open_markets(
                client, max_pages=series_max_pages, series_ticker=series, status="settled")
            for m in srows:
                if m.get("ticker"):
                    seen_markets[m["ticker"]] = m
        except Exception as e:  # one series must never kill the sweep
            summary.setdefault("errors", []).append(f"Kalshi series resolution fetch failed ({series}): {e}")
            log_limitation(conn, "kalshi", f"series settled pull failed for {series}: {e}",
                           "that series' resolutions stale this run",
                           "retry next run; wrong series name returns zero rows, never wrong rows",
                           status="open")

    targets: list[str] = list(dict.fromkeys(t for t in (tracked_tickers or ()) if t))
    if include_db_open:
        db_tickers = []
        for q in (
            "SELECT DISTINCT ticker FROM trades WHERE status IN ('resting','executed','placed','placed_local')",
            "SELECT DISTINCT ticker FROM weather_events",
            "SELECT DISTINCT ticker FROM signals WHERE decision IN ('BET','REJECT') ORDER BY id DESC LIMIT 80",
        ):
            try:
                db_tickers.extend(r[0] for r in conn.execute(q).fetchall() if r[0])
            except Exception:
                pass
        for t in db_tickers:
            if t not in targets:
                targets.append(t)

    targeted_ok = 0
    if targets and hasattr(client, "get_market"):
        for t in targets:
            if t in seen_markets and str(seen_markets[t].get("result") or "").lower() in ("yes", "no"):
                continue
            try:
                resp = client.get_market(t) or {}
                m = resp.get("market") if isinstance(resp, dict) and "market" in resp else resp
                if isinstance(m, dict) and m.get("ticker"):
                    seen_markets[m["ticker"]] = m
                    if str(m.get("result") or "").lower() in ("yes", "no"):
                        targeted_ok += 1
            except Exception as e:
                summary.setdefault("errors", []).append(f"Kalshi resolution get_market failed ({t}): {e}")

    n = 0
    for m in seen_markets.values():
        if _upsert_resolution_row(conn, m, cfg, ts):
            n += 1
    conn.commit()
    summary["resolutions_recorded"] = n
    if targets:
        summary["resolutions_targeted_resolved"] = targeted_ok
    return n
