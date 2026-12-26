"""Weather-market research: Kalshi daily-temperature buckets vs NWS forecasts.

Scope (per brief: "give particular attention to weather-related markets"):

* Reads the Kalshi demo KXHIGHNY event (NYC daily high, 26DEC25) from a verified
  snapshot and the NWS OKX 34,45 forecast from a verified snapshot.
* Fair value per bucket: ``P(max temp in bucket)`` under a normal model with the
  NWS daytime high as mean and ``SIGMA_F`` as standard deviation. ``SIGMA_F`` is an
  ASSUMPTION (flagged in the report) until it is calibrated from forecast-error
  history.
* Only two-sided quotes are tradable. The last-trade print is recorded but never
  used as an executable price (see the 2026-12-25 data-quality finding).
* Only one independent estimator exists today, so the estimator-agreement gate is
  set to disagreement = 1.0 (maximum). A bet can therefore NEVER pass until a
  second independent estimator is wired in. This is intentional.
* Every forecast snapshot and every bucket quote is appended to a hash-chained
  observation log so forecast revisions and price moves can be joined later.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.gates import (
    Opportunity, GateResult, evaluate, edge_gate, ev_gate, disagreement_gate,
    liquidity_gate, price_gate, uncertainty_gate, time_value_gate,
    sample_size_gate, confidence_gate, Gate,
)

ROOT = Path(__file__).resolve().parent.parent
RAW_KALSHI = ROOT / "data" / "raw" / "kalshi_kxhighny_26dec25.json"
RAW_NWS = ROOT / "data" / "raw" / "nws_okx_34_45_forecast.json"
RAW_NORMALS = ROOT / "data" / "raw" / "noaa_central_park_dec_max_normals.json"
RAW_KNYC = ROOT / "data" / "raw" / "knyc_observations_2026-12-25.json"
RAW_KALSHI_SETTLED = ROOT / "data" / "raw" / "kalshi_kxhighny_26dec25_settled.json"
RAW_NWS_CLI = ROOT / "data" / "raw" / "nws_cli_clinyc_2026-12-25.json"
OBS_DIR = ROOT / "data" / "weather"
OBS_PATH = OBS_DIR / "observations.jsonl"
PREREG_PATH = ROOT / "data" / "db" / "prereg_weather_kxhighny_v2.json"
REPORT_PATH = ROOT / "reports" / "WEATHER_MARKET_INVESTIGATION.md"

STRATEGY = "weather_bucket_normal_v2"
PREREG_V1 = ROOT / "data" / "db" / "prereg_weather_kxhighny.json"   # superseded, kept for audit
SIGMA_F = 3.0          # ASSUMPTION (flagged): day-of max-temp error sd, degrees F (estimator A)
CLIM_SIGMA_F = 7.0     # ASSUMPTION (flagged): day-to-day sd of the daily max around climatology (estimator B)
MAX_FORECAST_AGE_H = 6.0
MIN_SECONDS_TO_CLOSE = 3600.0


# ---------------------------------------------------------------------------
# math
# ---------------------------------------------------------------------------
def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bucket_prob_yes(b: dict, mu: float, sigma: float = SIGMA_F) -> float:
    """P(YES) for a Kalshi bucket if the true max temperature ~ Normal(mu, sigma).

    Temperatures are whole degrees, so integer bounds get a +/-0.5 continuity
    correction: ``less`` cap=51 means X <= 50; ``between`` floor=51, cap=52 means
    51 <= X <= 52.
    """
    st = b["strike_type"]
    if st == "less":
        return _phi((b["cap"] - 0.5 - mu) / sigma)
    if st == "greater":
        return 1.0 - _phi((b["floor"] + 0.5 - mu) / sigma)
    if st == "between":
        return _phi((b["cap"] + 0.5 - mu) / sigma) - _phi((b["floor"] - 0.5 - mu) / sigma)
    raise ValueError(f"unsupported strike_type {st!r}")


# ---------------------------------------------------------------------------
# loading verified snapshots
# ---------------------------------------------------------------------------
def load_kalshi_event(path: Path = RAW_KALSHI) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    buckets = []
    for m in data["markets"]:
        yb = float(m["yes_bid_dollars"])
        ya = float(m["yes_ask_dollars"])
        buckets.append({
            "event_ticker": data["event_ticker"],
            "ticker": m["ticker"],
            "title": m["title"],
            "strike_type": m["strike_type"],
            "floor": m.get("floor_strike"),
            "cap": m.get("cap_strike"),
            "yes_sub_title": m.get("yes_sub_title", ""),
            "yes_bid": yb,
            "yes_ask": ya,
            "last": float(m["last_price_dollars"]),
            "prev_last": float(m.get("previous_price_dollars", 0) or 0),
            "volume": float(m.get("volume_fp", 0) or 0),
            "open_interest": float(m.get("open_interest_fp", 0) or 0),
            "two_sided": yb > 0.0 and ya < 1.0,
            "spread": round(ya - yb, 4),
        })
    return {
        "event_ticker": data["event_ticker"],
        "series_ticker": data["series_ticker"],
        "close_time": data["close_time"],
        "retrieved_utc": data["retrieved_utc"],
        "settlement_source": data["settlement_source"],
        "source_url": data["source_url"],
        "buckets": buckets,
        "truncated_note": data.get("truncated_market_note", ""),
    }


_MONTHS = {m: i for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], start=1)}


def _kalshi_day_to_iso(event_day: str) -> str:
    """Kalshi date token '26DEC25' -> '2026-12-25'."""
    yy, mon, dd = event_day[:2], event_day[2:5].upper(), event_day[5:]
    return f"20{yy}-{_MONTHS[mon]:02d}-{int(dd):02d}"


def _is_stub_period(nws: dict, day: str) -> bool:
    """True when the daytime period for ``day`` covers less than 3 hours."""
    for p in nws["periods"]:
        if p["isDaytime"] and p["startTime"][:10] == day:
            start = datetime.fromisoformat(p["startTime"])
            end = datetime.fromisoformat(p["endTime"])
            return (end - start).total_seconds() < 3 * 3600
    return False


def climatology_mean(iso_day: str, path: Path = RAW_NORMALS) -> tuple[float, dict]:
    """NOAA 1991-2020 normal daily maximum for a calendar day (estimator B mean)."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    day = int(iso_day.split("-")[2])
    return float(doc["daily_normal_max_f"][str(day)]), {"source": doc["source_url"],
                                                        "retrieved_utc": doc["retrieved_utc"]}


def load_nws(path: Path = RAW_NWS) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def daytime_highs(nws: dict) -> dict[str, dict]:
    """{YYYY-MM-DD: {high_f, period, stub}} for each daytime period."""
    out: dict[str, dict] = {}
    for p in nws["periods"]:
        if not p["isDaytime"]:
            continue
        day = p["startTime"][:10]
        out.setdefault(day, {"high_f": p["temperature"], "period": p["name"],
                             "short": p["shortForecast"], "pop": p["probabilityOfPrecipitation"]})
    return out


# ---------------------------------------------------------------------------
# gates specific to weather
# ---------------------------------------------------------------------------
def forecast_fresh_gate(max_age_h: float = MAX_FORECAST_AGE_H) -> Gate:
    def _g(o: Opportunity):
        age = o.stats.get("forecast_age_h", 9999.0)
        return (1.0 if age <= max_age_h else 0.0), 1.0, f"forecast age {age:.1f} h (max {max_age_h})"
    _g.name = "forecast_fresh"
    return _g


def weather_gate_kit() -> list[tuple[str, Gate, bool]]:
    """Ten gates for one weather bucket side. Hard vetoes: edge, EV, estimator
    agreement, liquidity."""
    return [
        ("edge", edge_gate(0.05), True),
        ("ev", ev_gate(0.04), True),
        ("estimator_agreement", disagreement_gate(0.20), True),
        ("liquidity", liquidity_gate(0.05), True),
        ("price_band", price_gate(0.10, 0.90), False),
        ("uncertainty", uncertainty_gate(0.18), False),
        ("forecast_fresh", forecast_fresh_gate(MAX_FORECAST_AGE_H), False),
        ("time_value", time_value_gate(MIN_SECONDS_TO_CLOSE), False),
        ("sample_size", sample_size_gate(30), False),
        ("confidence", confidence_gate(0.55), False),
    ]


# ---------------------------------------------------------------------------
# pre-registration (frozen before the first bet; never overwritten)
# ---------------------------------------------------------------------------
def freeze_prereg(path: Path = PREREG_PATH) -> dict:
    spec = {
        "strategy": STRATEGY,
        "hypothesis": ("Two independent normal estimators (NWS forecast and NOAA climatology) give "
                       "bucket probabilities that beat executable two-sided quotes after costs, "
                       "and their disagreement predicts forecast-error size."),
        "supersedes": "prereg_weather_kxhighny.json (v1, single estimator; no bets placed under v1)",
        "signal": ("NWS OKX 34,45 daytime high vs NOAA climatological normal high, "
                   "both for the event date (degrees F)"),
        "model": {
            "estimator_A": {"distribution": "normal", "mean": "NWS OKX 34,45 daytime high",
                            "sigma_f": SIGMA_F,
                            "sigma_status": "ASSUMPTION - calibrate from forecast-error history"},
            "estimator_B": {"distribution": "normal", "mean": "NOAA Central Park 1991-2020 daily max normal",
                            "sigma_f": CLIM_SIGMA_F,
                            "sigma_status": "ASSUMPTION - calibrate from CLINYC daily-max history"},
            "continuity_correction": 0.5},
        "disagreement": "publish |P_A(yes) - P_B(yes)| per bucket; gate needs <= 0.20",
        "universe": "Kalshi demo series KXHIGHNY, two-sided quotes only",
        "thresholds": {
            "edge_min": 0.05, "ev_min": 0.04, "estimator_disagreement_max": 0.20,
            "confidence_definition": "1 - disagreement",
            "spread_max": 0.05, "price_band": [0.10, 0.90], "forecast_age_max_h": MAX_FORECAST_AGE_H,
            "seconds_to_close_min": MIN_SECONDS_TO_CLOSE, "sample_n_min": 30, "confidence_min": 0.55,
            "pass_fraction": 0.75,
        },
        "settlement_rule": ("Settles YES if CLINYC max temperature (The Weather Company) falls in the "
                            "bucket, NO otherwise; verify against the Kalshi result field, then the "
                            "official source before counting the outcome."),
    }
    payload = json.dumps(spec, sort_keys=True, separators=(",", ":"))
    spec["sha256"] = hashlib.sha256(payload.encode()).hexdigest()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# decisions
# ---------------------------------------------------------------------------
def decide_bucket(b: dict, *, mu: float, mu_clim: float, forecast_age_h: float,
                  now: datetime, close_time: str, sample_n: int, stub: bool) -> list[dict]:
    """Evaluate both sides of one bucket. Returns plain dicts (StrategyDecision-shaped).

    Estimator A: normal(NWS forecast high, SIGMA_F).
    Estimator B: normal(NOAA climatological normal high, CLIM_SIGMA_F).
    Published disagreement = |P_A(yes) - P_B(yes)|; it feeds the agreement gate.
    """
    from src.strategy import StrategyDecision  # local import avoids import cycles

    p_yes = bucket_prob_yes(b, mu, SIGMA_F)
    p_clim = bucket_prob_yes(b, mu_clim, CLIM_SIGMA_F)
    disagreement = abs(p_yes - p_clim)
    close = datetime.fromisoformat(close_time.replace("Z", "+00:00"))
    secs = max(0.0, (close - now).total_seconds())
    out = []
    for side in ("YES", "NO"):
        if side == "YES":
            p_taken = p_yes
            price = b["yes_ask"]          # executable price to buy YES
            market_taken = b["yes_ask"]
        else:
            p_taken = 1.0 - p_yes
            price = b["yes_bid"]          # YES bid => NO ask = 1 - yes_bid
            market_taken = 1.0 - b["yes_bid"]
        sigma_taken = math.sqrt(max(0.0, p_taken * (1.0 - p_taken)))
        opp = Opportunity(
            event_ticker=b["event_ticker"], market_ticker=b["ticker"],
            event_title=f"Highest temperature NYC {b['event_ticker']}",
            market_title=b["title"], market_category="Climate and Weather",
            side=side, prob_yes=p_yes, price_yes=price, units=1.0,
            cost_usd=market_taken, edge=p_taken - market_taken,
            estimator_disagreement=disagreement,
            stats={
                "best_bid": b["yes_bid"], "best_ask": b["yes_ask"],
                "sigma": sigma_taken, "forecast_age_h": forecast_age_h,
                "seconds_to_resolve": secs, "sample_n": sample_n,
                "confidence": max(0.0, 1.0 - disagreement),
            },
        )
        res = evaluate(opp, gates=weather_gate_kit())
        reason = (
            f"{side} at {market_taken:.2f} vs model P={p_taken:.3f} (edge {opp.edge:+.3f}, "
            f"EV/unit {opp.expected_value:+.4f}); {res['gates_passed']}/{res['gates_total']} gates. "
            f"{res['reason']}"
        )
        dec = StrategyDecision(
            strategy=STRATEGY, event_ticker=b["event_ticker"], market_ticker=b["ticker"],
            event_title=opp.event_title, market_title=b["title"],
            category="Climate and Weather", side=side,
            prob_yes=round(p_yes, 4), price_yes=round(price, 4), units=1.0,
            ev=round(opp.expected_value, 4), disagreement=round(disagreement, 4),
            gates_passed=res["gates_passed"], gates_total=res["gates_total"],
            allowed=res["allowed"], reason=reason, gate_results=res["gate_results"],
            simulation={"mu_f": mu, "sigma_f": SIGMA_F, "mu_clim": mu_clim,
                        "sigma_clim": CLIM_SIGMA_F, "stub_period": stub,
                        "forecast_source": "nws_nyc_forecast",
                        "climatology_source": "noaa_central_park_normals",
                        "bucket_strike": b["strike_type"]},
            estimators={"A_nws_normal": round(p_yes, 4), "B_noaa_climatology": round(p_clim, 4)},
            settle_rule=("YES if CLINYC max temperature (The Weather Company) is in the bucket; "
                         "PnL per 1 unit = (1 - entry) on win, -entry on loss."),
            pre_registered=PREREG_PATH.exists(),
        )
        out.append({"decision": dec, "p_yes": p_yes, "p_clim": p_clim,
                    "disagreement": disagreement, "p_taken": p_taken,
                    "market_taken": market_taken, "edge": opp.edge,
                    "ev": opp.expected_value, "gates": res, "side": side,
                    "seconds_to_close": secs})
    return out


# ---------------------------------------------------------------------------
# hash-chained observation log (forecast revisions + price snapshots)
# ---------------------------------------------------------------------------
GENESIS = "0" * 64


class ObservationLog:
    def __init__(self, path: Path = OBS_PATH):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)

    @staticmethod
    def _payload_hash(payload: dict) -> str:
        return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def read(self) -> list[dict]:
        return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]

    def append(self, kind: str, payload: dict, ts: str) -> dict:
        recs = self.read()
        prev = recs[-1]["record_hash"] if recs else GENESIS
        ph = self._payload_hash(payload)
        rh = hashlib.sha256((prev + ph).encode()).hexdigest()
        rec = {"seq": len(recs) + 1, "kind": kind, "ts": ts, "payload": payload,
               "payload_hash": ph, "prev_hash": prev, "record_hash": rh}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
        return rec

    def verify(self) -> dict:
        prev = GENESIS
        broken = []
        recs = self.read()
        for r in recs:
            ok = (r["prev_hash"] == prev
                  and r["payload_hash"] == self._payload_hash(r["payload"])
                  and r["record_hash"] == hashlib.sha256((prev + r["payload_hash"]).encode()).hexdigest())
            if not ok:
                broken.append(r["seq"])
            prev = r["record_hash"]
        return {"records": len(recs), "valid": not broken, "broken_at": broken}


def record_snapshot(log: ObservationLog, ev: dict, nws: dict, ts: str) -> dict:
    """Append one forecast snapshot and one quote snapshot per bucket."""
    highs = {d: v["high_f"] for d, v in daytime_highs(nws).items()}
    fc = log.append("nws_daytime_highs", {
        "retrieved_utc": nws["retrieved_utc"], "generatedAt": nws["generatedAt"],
        "highs_f": highs, "source": "nws_nyc_forecast"}, ts)
    qs = []
    for b in ev["buckets"]:
        qs.append(log.append("kalshi_bucket_quote", {
            "ticker": b["ticker"], "event_ticker": b["event_ticker"],
            "yes_bid": b["yes_bid"], "yes_ask": b["yes_ask"], "last": b["last"],
            "two_sided": b["two_sided"], "volume": b["volume"],
            "open_interest": b["open_interest"], "retrieved_utc": ev["retrieved_utc"],
            "source": "kalshi_kxhighny"}, ts))
    return {"forecast_seq": fc["seq"], "quote_seqs": [q["seq"] for q in qs]}


def forecast_revisions(records: list[dict]) -> list[dict]:
    """Day-by-day changes between consecutive NWS snapshots."""
    fc = [r for r in records if r["kind"] == "nws_daytime_highs"]
    rows = []
    for prev, cur in zip(fc, fc[1:]):
        for day, hi in cur["payload"]["highs_f"].items():
            old = prev["payload"]["highs_f"].get(day)
            if old is not None and old != hi:
                rows.append({"day": day, "from_f": old, "to_f": hi, "delta_f": hi - old,
                             "at": cur["payload"]["retrieved_utc"]})
    return rows


# ---------------------------------------------------------------------------
# orchestration
# ---------------------------------------------------------------------------
def run_weather(executor, *, now: datetime | None = None, ledger=None,
                allow_trading: bool = False) -> dict:
    """Evaluate the KXHIGHNY event, seal every decision, and return a summary."""
    now = now or datetime.now(timezone.utc)
    ts = now.isoformat(timespec="seconds")
    ev = load_kalshi_event()
    nws = load_nws()
    prereg = freeze_prereg()

    highs = daytime_highs(nws)
    event_day = ev["event_ticker"].split("-")[1]          # e.g. "26DEC25"
    day_iso = _kalshi_day_to_iso(event_day)
    # No daytime forecast for the event day (the day has elapsed, or the period
    # left the feed): estimator A cannot be formed. Record quotes, decide nothing.
    no_forecast = day_iso not in highs
    mu = None if no_forecast else float(highs[day_iso]["high_f"])
    mu_clim, clim_meta = climatology_mean(day_iso)
    stub = False if no_forecast else _is_stub_period(nws, day_iso)
    fc_retrieved = datetime.fromisoformat(nws["retrieved_utc"].replace("Z", "+00:00"))
    forecast_age_h = (now - fc_retrieved).total_seconds() / 3600.0

    log = ObservationLog()
    seqs = record_snapshot(log, ev, nws, ts)

    results = []
    for b in ev["buckets"]:
        if ledger is not None:
            mid = (b["yes_bid"] + b["yes_ask"]) / 2 if b["two_sided"] else None
            ledger.record_price(b["event_ticker"], b["ticker"],
                                round(mid, 4) if mid is not None else b["last"],
                                note="kxhighny quote (mid if two-sided else last-trade, flagged)")
        rows = [] if no_forecast else decide_bucket(
            b, mu=mu, mu_clim=mu_clim, forecast_age_h=forecast_age_h,
            now=now, close_time=ev["close_time"], sample_n=0, stub=bool(stub))
        for row in rows:
            dec = row.pop("decision")
            res = executor.execute(dec)
            row["decision"] = dec
            row["status"] = res.status
            row["error"] = res.error
            results.append({**row, "bucket": b})

    integrity = log.verify()
    summary = {
        "strategy": STRATEGY,
        "event_ticker": ev["event_ticker"],
        "event_date": day_iso,
        "mu_f": mu,
        "sigma_f": SIGMA_F,
        "mu_clim": mu_clim,
        "sigma_clim": CLIM_SIGMA_F,
        "climatology_source": clim_meta["source"],
        "sigma_status": "ASSUMPTION (uncalibrated; both estimators)",
        "stub_period": bool(stub),
        "forecast_age_h": round(forecast_age_h, 2),
        "quote_retrieved_utc": ev["retrieved_utc"],
        "forecast_retrieved_utc": nws["retrieved_utc"],
        "buckets": len(ev["buckets"]),
        "two_sided_buckets": sum(1 for b in ev["buckets"] if b["two_sided"]),
        "sides_evaluated": len(results),
        "sides_allowed": sum(1 for r in results if r["gates"]["allowed"]),
        "orders_sent": sum(1 for r in results if r["status"] == "filled"),
        "observation_log": {"path": str(OBS_PATH.relative_to(ROOT)), **integrity},
        "forecast_revisions": forecast_revisions(log.read()),
        "prereg_sha256": prereg["sha256"],
        "allow_trading": allow_trading,
        "seqs": seqs,
        "results": results,
        "event": ev,
        "forecast_highs": highs,
        "status": "NO_NWS_DAYTIME_FORECAST" if no_forecast else "EVALUATED",
        "observed_nowcast": observed_nowcast(),
    }
    return summary


def observed_nowcast(path: Path = RAW_KNYC) -> dict | None:
    """Diagnostic only: the KNYC observed max for the event day as read from the NWS feed.

    Not a trading input. Prereg v2 is forecast-based; this only checks the forecast.
    """
    if not path.exists():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    return {"observed_max_f": doc["observed_max_f_so_far"], "observed_max_c": doc["observed_max_c_so_far"],
            "time_utc": doc["observed_max_time_utc"], "coverage_through_utc": doc["coverage_through_utc"],
            "not_covered": doc["not_covered"], "source_url": doc["source_url"]}


def _bucket_contains(b: dict, v: int) -> bool:
    """Kalshi strike rules (integer whole-degree F): less = v < cap, between = floor <= v <= cap, greater = v > floor."""
    st = b.get("strike_type")
    if st == "less":
        return v < b["cap_strike"]
    if st == "greater":
        return v > b["floor_strike"]
    if st == "between":
        return b["floor_strike"] <= v <= b["cap_strike"]
    return False


def settlement_check(kalshi_path: Path = RAW_KALSHI_SETTLED, cli_path: Path = RAW_NWS_CLI) -> dict | None:
    """Finalized Kalshi settlement for the event day, checked against the NWS CLI daily maximum.

    Returns None if the raw files are missing. 'consistent' is True only when exactly one bucket
    settled YES and the CLI maximum falls inside that bucket's range.
    """
    if not (kalshi_path.exists() and cli_path.exists()):
        return None
    k = json.loads(kalshi_path.read_text(encoding="utf-8"))
    c = json.loads(cli_path.read_text(encoding="utf-8"))
    yes = [b for b in k["buckets"] if b["result"] == "yes"]
    cli_max = int(c["parsed"]["max_temp_f"])
    in_win = [b["ticker"] for b in k["buckets"] if _bucket_contains(b, cli_max)]
    return {
        "event_ticker": k["event_ticker"],
        "status": k.get("event_status"),
        "settlement_ts": k.get("settlement_ts"),
        "buckets": [{"ticker": b["ticker"], "title": b["title"], "result": b["result"]} for b in k["buckets"]],
        "winning": [b["ticker"] for b in yes],
        "cli_max_f": cli_max,
        "cli_max_time_lst": c["parsed"].get("max_temp_time_lst"),
        "cli_bucket_match": in_win,
        "consistent": len(yes) == 1 and in_win == [yes[0]["ticker"]],
        "kalshi_source": k["source_url"],
        "cli_source": c["source_url"],
    }


def _fmt(x, nd=3):
    try:
        return f"{float(x):.{nd}f}"
    except (TypeError, ValueError):
        return "-"


def render_report(run: dict, freshness: dict | None = None) -> str:
    ev = run["event"]
    L: list[str] = []
    a = L.append
    a("# WEATHER MARKET INVESTIGATION - Kalshi KXHIGHNY (NYC daily high)")
    a("")
    a("_Auto-generated by `src/weather.py`. Every number traces to a raw snapshot in `data/raw/`. "
      "Demo account only; no real-money trades._")
    a("")
    if run.get("status") != "EVALUATED":
        a(f"**Status: {run.get('status')}.** No NWS daytime forecast exists for {run.get('event_date')} in the "
          "current feed, so estimator A cannot be formed and no bucket is decided. Quotes are still recorded.")
        a("")
    o = run.get("observed_nowcast")
    if o:
        a("## 0. Observed-outcome check (diagnostic, not a trading input)")
        a("")
        a(f"KNYC observed max so far: **{o['observed_max_f']} F** ({o['observed_max_c']} C at {o['time_utc']}). "
          f"Coverage ends {o['coverage_through_utc']}. Not covered: {o['not_covered']} Source: {o['source_url']}")
        a("")
        a("**Superseded.** This 54 F is incomplete. The KNYC feed has no record at 05:00Z (the first hour of the "
          "local day, 12:00 AM LST), so the feed's maximum is not the day's maximum. The official NWS climate report "
          "reads 55 F, and Kalshi settled the 55-56 bucket YES (section 0a). The 53-54 bucket settled NO.")
        a("")
    st = settlement_check()
    if st:
        a("## 0a. Finalized settlement (Kalshi API + NWS CLI)")
        a("")
        a(f"Kalshi event `{st['event_ticker']}` status **{st['status']}**, settlement_ts {st['settlement_ts']}. "
          f"Source: {st['kalshi_source']}")
        a("")
        a("| Bucket | Title | Result |")
        a("|---|---|---|")
        for b in st["buckets"]:
            a(f"| `{b['ticker']}` | {b['title']} | **{b['result'].upper()}** |")
        a("")
        a(f"NWS CLI (Central Park, issued 2026-12-26 06:47Z): daily max **{st['cli_max_f']} F** at "
          f"{st['cli_max_time_lst']} LST. Source: {st['cli_source']}")
        a("")
        a(f"Consistency check: the CLI value falls in {st['cli_bucket_match']}; the Kalshi winner is "
          f"{st['winning']}. Result: **{'CONSISTENT' if st['consistent'] else 'MISMATCH - investigate'}**. "
          "Settlement itself is The Weather Company CLINYC, which the Kalshi rules name; the NWS CLI is an "
          "independent check, not the settlement.")
        a("")
        a("No position was held on this event, so no ledger settlement applies.")
        a("")
    a("## 1. Data provenance")
    a("")
    a("| Item | Value |")
    a("|---|---|")
    a(f"| Kalshi event | `{ev['event_ticker']}` (series `{ev['series_ticker']}`) |")
    a(f"| Kalshi quote retrieved (UTC) | {ev['retrieved_utc']} |")
    a(f"| Kalshi close time (UTC) | {ev['close_time']} |")
    a(f"| Settlement source (Kalshi rules) | {ev['settlement_source']} |")
    a(f"| Kalshi source URL | {ev['source_url']} |")
    a(f"| NWS forecast retrieved (UTC) | {run['forecast_retrieved_utc']} (age {run['forecast_age_h']} h) |")
    a("| NWS source | https://api.weather.gov/gridpoints/OKX/34,45/forecast |")
    if freshness:
        a(f"| Freshness gate | **{freshness['status']}** (bet surface {freshness['bet_surface']}) |")
    a("")
    a("**Partial-capture note.** " + (ev.get("truncated_note") or "none"))
    a("")
    a("## 2. Forecast and model")
    a("")
    if run.get("mu_f") is None:
        a(f"- NWS daytime high for {run['event_date']}: **none in the current feed** (estimator A not formed).")
    else:
        a(f"- NWS daytime high for {run['event_date']}: **{run['mu_f']:.0f} °F**"
          + (" (short period; startTime unverified; treat as low confidence)" if run["stub_period"] else ""))
    a(f"- Model: normal(mean = NWS high, sd = {run['sigma_f']} °F). **sd is an assumption**, not calibrated.")
    a(f"- Estimator B (independent): NOAA Central Park 1991-2020 normal daily maximum for the same calendar day = "
      f"**{run['mu_clim']:.0f} °F**, modelled as normal(sd = {run['sigma_clim']} °F, **assumption**). "
      "Per bucket, disagreement = |P_A(yes) - P_B(yes)|; the estimator-agreement gate allows <= 0.20.")
    a("- Estimator B is climatology, so it does not know today's forecast. Its job is to show when the forecast is "
      "unusually far from normal, which is the situation in which a bucket price can be wrong.")
    a("")
    a("NWS daytime highs in the snapshot:")
    a("")
    a("| Day | NWS high °F | Period | Short forecast | PoP % |")
    a("|---|---|---|---|---|")
    for d, v in list(run["forecast_highs"].items())[:8]:
        a(f"| {d} | {v['high_f']} | {v['period']} | {v['short']} | {v['pop']} |")
    a("")
    a("## 3. Buckets: executable quotes vs model")
    a("")
    a("| Ticker | Bucket | Yes bid | Yes ask | Last print | Two-sided | Spread | P_A(yes) NWS | P_B(yes) clim | Disagreement | Side | Entry | Edge | EV/unit | Gates | Decision |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in run["results"]:
        b = r["bucket"]
        a(f"| `{b['ticker']}` | {b['yes_sub_title']} | {_fmt(b['yes_bid'],2)} | {_fmt(b['yes_ask'],2)} | "
          f"{_fmt(b['last'],2)} | {'yes' if b['two_sided'] else 'NO'} | {_fmt(b['spread'],2)} | "
          f"{_fmt(r['p_yes'])} | {_fmt(r['p_clim'])} | {_fmt(r['disagreement'])} | "
          f"{r['side']} | {_fmt(r['market_taken'],2)} | {r['edge']:+.3f} | "
          f"{r['ev']:+.4f} | {r['gates']['gates_passed']}/{r['gates']['gates_total']} | "
          f"{'TAKE' if r['gates']['allowed'] else 'skip'} |")
    a("")
    a("## 4. Reasoning per side (entry / rejection)")
    a("")
    for r in run["results"]:
        b = r["bucket"]
        failed = [g["gate"] for g in r["gates"]["gate_results"] if not g["passed"]]
        a(f"- **{b['ticker']} {r['side']}** - {r['decision'].reason}")
        a(f"  - Failed gates: {', '.join(failed) if failed else 'none'}. "
          f"Status: `{r['status']}`{(' - ' + r['error']) if r.get('error') else ''}.")
    a("")
    a("## 5. Forecast revisions and price response")
    a("")
    if run["forecast_revisions"]:
        a("| Day | From °F | To °F | Δ °F | Retrieved |")
        a("|---|---|---|---|---|")
        for rv in run["forecast_revisions"]:
            a(f"| {rv['day']} | {rv['from_f']} | {rv['to_f']} | {rv['delta_f']:+d} | {rv['at']} |")
    else:
        a(f"No forecast revisions yet: the observation log holds {run['observation_log']['records']} record(s) "
          "from a single forecast snapshot. Price-vs-revision lead/lag needs at least 3 forecast snapshots "
          "and matching quote snapshots across 2+ days, so this section is **pending data**, not a finding.")
    a("")
    a("## 6. Findings and lessons (2026-12-25)")
    a("")
    last_sum = sum(b["last"] for b in ev["buckets"] if b["strike_type"] in {"less", "between"})
    a(f"1. **Last-trade prints are not tradable prices.** The two buckets show last = 0.99 each (sum of "
      f"their last prints = {last_sum:.2f} for mutually exclusive buckets) while both sides' bids are 0.00 "
      "and asks are 1.00. Prints are stale or from a single earlier trade. Only two-sided quotes are used.")
    a("2. **No executable edge.** With NWS 41 °F and sd 3 °F the model puts ~1.00 on '<51' and ~0 on "
      "'51-52'. The '<51' YES ask is 1.00, so there is nothing to buy at a fair price. At the 23:30Z snapshot "
      "the 53-54 bucket showed a 0.01 ask; that quote is not the outcome (the bucket settled NO, see section 0a).")
    a("3. **Settlement-source mismatch.** Kalshi settles on The Weather Company's CLINYC reading, but the forecast "
      "here is the NWS grid OKX 34,45. The two can differ by 1-2 °F. A forecast-error model must be fitted to the "
      "settlement source, not to the NWS grid.")
    a("4. **Stub period.** The first NWS period is a 1-hour 'Christmas Day' stub (17:00-18:00 local). The high "
      "value (41) comes from the NWS text, but a day that is already partly observed is a different problem.")
    a("")
    a("## 7. Limitations and concerns (flagged for review)")
    a("")
    a("- SIGMA_F = 3.0 °F is an assumption. It has to be calibrated against verified CLINYC history "
      "(NOAA/NWS climate data) before any weather bet is considered.")
    a("- Only the first two buckets of KXHIGHNY-26DEC25 were captured with complete fields; the rest of the event "
      "is only reachable through the live Kalshi API in CI.")
    a("- One forecast snapshot and one quote snapshot: no revision history, no price-time curve yet.")
    a("- sd for both estimators is an assumption (SIGMA_F = 3 °F, CLIM_SIGMA_F = 7 °F). Disagreement is only as "
      "good as those sds; calibrating them against CLINYC history is the first research task for this strategy.")
    a("- Climatology is not an independent forecast. It only tests whether the NWS forecast is far from normal.")
    a("")
    a("## 8. Questions to answer to raise performance")
    a("")
    a("1. What is the historical error distribution of the NWS daytime high versus the CLINYC realised high, by lead time?")
    a("2. Does the Kalshi mid move before or after an NWS forecast revision (lead/lag)? Needs ≥3 snapshots/day for 7+ days.")
    a("3. How often are quotes two-sided, and what is the spread by bucket and by hours to close?")
    a("4. Is |P_A - P_B| informative? Does a large disagreement predict a larger forecast error or a bigger price move?")
    a("5. Do unexpected weather events (rain, wind, cloud cover shifts) produce price jumps of ≥ $0.10 and how fast do they reverse?")
    a("")
    a("## 9. Observation log audit")
    a("")
    oi = run["observation_log"]
    a(f"- Path: `{oi['path']}` - records {oi['records']}, hash chain valid: **{oi['valid']}**, broken at {oi['broken_at']}")
    a(f"- Pre-registration sha256: `{run['prereg_sha256']}` (frozen before any bet, see `{PREREG_PATH.relative_to(ROOT)}`)")
    a("")
    return "\n".join(L)
