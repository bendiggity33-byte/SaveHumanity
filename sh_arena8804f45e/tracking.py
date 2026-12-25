"""24/7 live-event tracking: price as a function of time, resolution tracking,
and news-link attribution for sharp moves (>= $0.10).

Records one row per observation: (ts_epoch, ticker, yes_price_cents, volume).
Computes slope (cents/hour), realised vol, and flags jumps. Each jump gets a
news search URL that a human (or a later agent) can follow — we never fabricate
a causal article. If a real search API is unavailable the row records
`news_check: "unverified_search_url"` so it appears in Flagged for Review.
"""
from __future__ import annotations
import json, math, statistics, urllib.parse
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path

JUMP_THRESHOLD_CENTS = 10.0   # >= $0.10

@dataclass
class Observation:
    ticker: str
    ts: int
    price_cents: float
    volume: int = 0
    source: str = ""
    @property
    def iso(self) -> str:
        return datetime.fromtimestamp(self.ts, timezone.utc).isoformat()

@dataclass
class EventTrack:
    event_id: str
    title: str
    category: str
    ticker: str
    observations: list[Observation] = field(default_factory=list)
    resolution: str | None = None      # "yes" | "no" | None
    resolved_at: str | None = None
    news_links: list[dict] = field(default_factory=list)
    settlement_source: str = ""

    def observe(self, ts: int, price_cents: float, volume: int = 0, source: str = ""):
        self.observations.append(Observation(self.ticker, ts, price_cents, volume, source))
        self.observations.sort(key=lambda o: o.ts)
        self._detect_jumps()

    def _detect_jumps(self):
        obs = self.observations
        for i in range(1, len(obs)):
            d = obs[i].price_cents - obs[i - 1].price_cents
            if abs(d) >= JUMP_THRESHOLD_CENTS:
                key = (obs[i - 1].ts, obs[i].ts)
                if any(l.get("_key") == list(key) for l in self.news_links):
                    continue
                q = urllib.parse.quote_plus(f"{self.title} {('up' if d > 0 else 'down')}")
                self.news_links.append({
                    "_key": list(key),
                    "from_ts": obs[i - 1].ts, "to_ts": obs[i].ts,
                    "delta_cents": round(d, 2),
                    "direction": "up" if d > 0 else "down",
                    "news_search": f"https://news.google.com/search?q={q}",
                    "news_check": "unverified_search_url",
                    "note": "Headline attribution requires manual verification.",
                })

    def time_price(self) -> dict:
        """Price as a function of time: slope, volatility, drift per remaining hour."""
        if len(self.observations) < 3:
            return {"n": len(self.observations), "slope_cents_per_hour": None}
        t0 = self.observations[0].ts
        xs = [(o.ts - t0) / 3600 for o in self.observations]
        ys = [o.price_cents for o in self.observations]
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        den = sum((x - mx) ** 2 for x in xs)
        slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0
        resid = [y - (my + slope * (x - mx)) for x, y in zip(xs, ys)]
        sd = statistics.pstdev(resid) if len(resid) > 1 else 0.0
        se = sd / math.sqrt(den) if den else 0.0
        return {"n": len(xs), "span_hours": round(xs[-1], 3),
                "slope_cents_per_hour": round(slope, 3),
                "resid_sd_cents": round(sd, 3),
                "slope_z": round(slope / se, 2) if se else None,
                "last_price_cents": ys[-1], "range_cents": [min(ys), max(ys)]}

    def settle(self, resolution: str, final: dict, source: str):
        if resolution not in ("yes", "no"):
            raise ValueError("resolution must be 'yes' or 'no' — verified finals only")
        self.resolution = resolution
        self.resolved_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        self.settlement_source = source
        self.final = final

    def to_dict(self) -> dict:
        d = asdict(self)
        d["time_price"] = self.time_price()
        d["observations"] = [asdict(o) for o in self.observations]
        return d

def load_tracks(path: str | Path) -> list[EventTrack]:
    p = Path(path)
    if not p.exists(): return []
    out = []
    for row in json.loads(p.read_text()):
        t = EventTrack(row["event_id"], row["title"], row["category"], row["ticker"])
        for o in row.get("observations", []):
            t.observations.append(Observation(**o))
        t.resolution = row.get("resolution")
        t.news_links = row.get("news_links", [])
        out.append(t)
    return out

def save_tracks(tracks: list[EventTrack], path: str | Path):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps([t.to_dict() for t in tracks], indent=2,
                            default=str))

def synthetic_series(seed_price: float, hours: int, drift: float = 0.02,
                     noise: float = 0.6, seed: int = 42, jump_at: int | None = None,
                     jump: float = 0.0, start_ts: int | None = None) -> list[tuple[int, float]]:
    """Deterministic synthetic series for offline testing (clearly labelled)."""
    import random
    rng = random.Random(seed)
    t0 = start_ts if start_ts is not None else int(datetime(2026, 12, 25, 0, 0, tzinfo=timezone.utc).timestamp())
    px = seed_price
    out = []
    for h in range(hours):
        px = min(99.0, max(1.0, px + drift + rng.gauss(0, noise)))
        if jump_at is not None and h == jump_at:
            px = min(99.0, max(1.0, px + jump))
        out.append((t0 + h * 3600, round(px, 2)))
    return out
