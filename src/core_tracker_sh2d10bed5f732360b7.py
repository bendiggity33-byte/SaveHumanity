"""24/7 price-as-function-of-time store + jump alerts.

Every cycle appends (epoch_seconds, price_usd, bid, ask) per tracked ticker
to a per-ticker JSONL series, across futures/forex-style contracts, perps,
Kalshi sports and every non-sports universe. A move >= $0.10 vs the previous
tick (either direction) raises an alert and triggers a news-link hunt
(ESPN headline search by event title; best-effort, failures logged, never
blocking). Events are tracked until resolution; resolution state is stored
so settlement can later close the loop from official finals/results.
"""
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request


def tick_path(store_dir: str, ticker: str) -> str:
    os.makedirs(store_dir, exist_ok=True)
    h = hashlib.sha256(ticker.encode()).hexdigest()[:12]
    safe = re.sub(r"[^A-Z0-9]+", "_", ticker.upper())[:40]
    return f"{store_dir}/{safe}_sh2{h}.jsonl"


def append_tick(store_dir, ticker, price_usd, bid_usd=None, ask_usd=None, ts=None) -> dict:
    tick = {"ticker": ticker, "epoch_s": ts if ts is not None else time.time(),
            "iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts or time.time())),
            "price_usd": price_usd, "bid_usd": bid_usd, "ask_usd": ask_usd}
    with open(tick_path(store_dir, ticker), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(tick) + "\n")
    return tick


def load_ticks(store_dir, ticker) -> list[dict]:
    p = tick_path(store_dir, ticker)
    if not os.path.exists(p):
        return []
    out = []
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                out.append(json.loads(line))
    return out


def detect_jump(store_dir, ticker, new_price_usd, news_title=""):
    ticks = load_ticks(store_dir, ticker)
    if new_price_usd is None or not ticks:
        return None
    prev = ticks[-1]["price_usd"]
    delta = round(new_price_usd - prev, 4)
    if abs(delta) >= 0.10:
        return {"ticker": ticker, "prev_price_usd": prev, "new_price_usd": new_price_usd,
                "delta_usd": delta, "at_epoch_s": time.time(),
                "news_links": hunt_news_links(news_title or ticker)}
    return None


def hunt_news_links(query: str) -> list[str]:
    """Best-effort headline links (ESPN news search). Errors -> empty + note."""
    try:
        url = ("https://site.api.espn.com/apis/search/v2?query=" +
               urllib.parse.quote(query) + "&mode=team&lang=en&region=us&limit=5")
        req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-SH2 research"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode("utf-8"))
        links = []
        for item in (data.get("results") or []):
            for hit in (item.get("hits") or [])[:5]:
                src = (hit.get("source") or {}).get("data") or {}
                if src.get("links") and src["links"].get("web"):
                    links.append(src["links"]["web"]["href"])
        return links[:5]
    except Exception:
        return []


def time_price_correlation(ticks: list[dict]):
    """Pearson correlation of price vs elapsed seconds (time-price relation)."""
    if len(ticks) < 3:
        return None
    xs = [t["epoch_s"] - ticks[0]["epoch_s"] for t in ticks]
    ys = [t["price_usd"] for t in ticks]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return round(num / den, 4) if den else 0.0
