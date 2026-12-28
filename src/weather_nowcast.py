"""Dec 26 KXHIGHNY nowcast check: observed-maximum floor, candidate NO outcomes, and decision log.

Logic (deterministic, not a forecast):
  * The daily maximum can only rise during the local day. If KNYC already read T F at some time,
    the final daily maximum is >= T. Any bucket whose upper bound is below T therefore settles NO.
  * That deduction is only worth trading if the quote is current and executable. Every candidate
    is checked against: quote age, an authenticated executor (not available in this sandbox), and a
    frozen pre-registration for the nowcast rule (none exists yet). Candidates that fail any check are
    logged as REJECTED with reasons, and nothing is sent.

Inputs are verbatim raw snapshots in data/raw/. Outputs: data/weather/decisions.jsonl (hash-chained)
and reports/WEATHER_KXHIGHNY_26DEC26_NOWCAST.md.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from src.weather import ObservationLog, _bucket_contains

ROOT = Path(__file__).resolve().parent.parent
RAW_QUOTES = ROOT / "data" / "raw" / "kalshi_kxhighny_26dec26_quotes.json"
RAW_KNYC = ROOT / "data" / "raw" / "knyc_observations_2026-12-26.json"
RAW_NWS = ROOT / "data" / "raw" / "nws_okx_34_45_forecast_2026-12-26.json"
RAW_SETTLED = ROOT / "data" / "raw" / "kalshi_kxhighny_26dec26_settled__3ET4G77GK6TTKD8AY12N0GNK72.json"
DECISIONS = ROOT / "data" / "weather" / "decisions.jsonl"
REPORT = ROOT / "reports" / "WEATHER_KXHIGHNY_26DEC26_NOWCAST.md"

MAX_QUOTE_AGE_H = 2.0
NOT_IMPLEMENTED = "no authenticated executor in the sandbox (GitHub Actions secrets only)"
NO_PREREG = "no frozen pre-registration for the nowcast-floor rule"


def _parse_utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def observed_floor(knyc: dict) -> dict:
    """Max of the served readings. Rounds the way the table does (whole degrees F)."""
    readings = knyc["readings_degC"]
    best = max(readings, key=lambda r: r["degC"])
    f = round(best["degC"] * 9 / 5 + 32)
    times = [r["utc"] for r in readings if round(r["degC"] * 9 / 5 + 32) == f]
    return {"floor_f": f, "floor_c": best["degC"], "times_utc": times,
            "coverage_through_utc": knyc["coverage_through_utc"], "n_readings": len(readings)}


def candidates(quotes: dict, floor_f: int, now: datetime) -> list[dict]:
    out = []
    upd = _parse_utc(quotes["buckets"][0]["updated_time"])
    age_h = round((now - upd).total_seconds() / 3600, 2)
    for b in quotes["buckets"]:
        # Kalshi strike rules, integer F: less = v < cap (top is cap-1); between = floor <= v <= cap (top is cap);
        # greater = v > floor (no upper bound).
        if b["strike_type"] == "less":
            upper = b["cap_strike"] - 1
        elif b["strike_type"] == "between":
            upper = b["cap_strike"]
        else:
            upper = None
        certain_no = upper is not None and upper < floor_f
        # Only the NO side is logically certain when the floor is above the bucket. Price the NO leg.
        if certain_no:
            side, ask = "NO", b["no_ask"]
            reasons = []
            if age_h > MAX_QUOTE_AGE_H:
                reasons.append(f"quote {age_h} h old (limit {MAX_QUOTE_AGE_H} h); updated_time {b['updated_time']}")
            reasons.append(NOT_IMPLEMENTED)
            reasons.append(NO_PREREG)
            decision = "REJECTED"
        else:
            side, ask = None, None
            reasons = ["bucket top is at or above the floor (still reachable)" if upper is None or upper >= floor_f
                       else "bucket top below floor but not NO-certain"]
            decision = "NOT_CANDIDATE"
        out.append({"ticker": b["ticker"], "title": b["title"], "certain_no_given_floor": certain_no,
                    "side": side, "ask": ask, "yes_ask": b["yes_ask"], "yes_bid": b["yes_bid"],
                    "quote_age_h": age_h, "decision": decision, "reasons": reasons})
    return out


def _top(b: dict) -> int | None:
    """Inclusive top of a bucket in whole F; None if unbounded above."""
    if b["strike_type"] == "less":
        return b["cap_strike"] - 1
    if b["strike_type"] == "between":
        return b["cap_strike"]
    return None


def check_settlement(settled: dict, floor_f: int, candidates_: list[dict]) -> dict:
    """Compare the finalized Kalshi result with the floor and with each certain-NO candidate."""
    winners = [b["ticker"] for b in settled["buckets"] if b["result"] == "yes"]
    if len(winners) != 1:
        raise ValueError(f"expected exactly one YES bucket, found {len(winners)}")
    win = next(b for b in settled["buckets"] if b["result"] == "yes")
    win_top = _top(win)
    floor_consistent = win_top is None or win_top >= floor_f   # the winning bucket cannot sit below the floor
    cand_results = []
    for c in candidates_:
        if not c["certain_no_given_floor"]:
            continue
        res = next(b["result"] for b in settled["buckets"] if b["ticker"] == c["ticker"])
        cand_results.append({"ticker": c["ticker"], "side": "NO", "settled_result": res,
                             "outcome_correct": res == "no", "ask_at_snapshot": c["ask"]})
    return {"winning": winners, "floor_f": floor_f, "floor_consistent": floor_consistent,
            "candidates": cand_results, "all_candidates_correct": all(r["outcome_correct"] for r in cand_results)}


def record_outcome(res: dict, settled_path: Path = RAW_SETTLED, log_path: Path = DECISIONS) -> dict:
    """Append one outcome record per event; refuse duplicates."""
    settled = json.loads(settled_path.read_text(encoding="utf-8"))
    log = ObservationLog(log_path)
    if any(r["kind"] == "weather_event_settled" and r["payload"].get("event") == settled["event_ticker"]
           for r in log.read()):
        return {"skipped": "already recorded", "event": settled["event_ticker"]}
    chk = check_settlement(settled, res["floor"]["floor_f"], res["candidates"])
    log.append("weather_event_settled", {"event": settled["event_ticker"], **chk,
               "settlement_ts": settled["settlement_ts"]}, settled["settlement_ts"].replace(".152735", ""))
    return chk



def record_considered(event: str, ticker: str, snapshot_ref: str, *, side: str, price: float,
                      reasons: list[str], ts: str, log_path: Path = DECISIONS) -> dict:
    """Log a position that was considered and NOT taken, with reasons (brief requirement).

    Idempotent per (event, ticker, snapshot_ref). Nothing is sent to Kalshi.
    """
    log = ObservationLog(log_path)
    for r in log.read():
        pl = r.get("payload", {})
        if r.get("kind") == "weather_considered_not_taken" and pl.get("event") == event \
                and pl.get("ticker") == ticker and pl.get("snapshot_ref") == snapshot_ref:
            return {"skipped": "already recorded", "event": event, "ticker": ticker}
    payload = {"event": event, "ticker": ticker, "snapshot_ref": snapshot_ref, "side": side,
               "price_considered": price, "decision": "NOT_TAKEN", "reasons": reasons}
    return log.append("weather_considered_not_taken", payload, ts)


def run(now: datetime | None = None, log_path: Path = DECISIONS, report_path: Path | None = REPORT) -> dict:
    now = now or datetime.now(timezone.utc)
    quotes = json.loads(RAW_QUOTES.read_text(encoding="utf-8"))
    knyc = json.loads(RAW_KNYC.read_text(encoding="utf-8"))
    nws = json.loads(RAW_NWS.read_text(encoding="utf-8"))
    fl = observed_floor(knyc)
    cands = candidates(quotes, fl["floor_f"], now)
    log = ObservationLog(log_path)
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    for c in cands:
        if c["decision"] == "REJECTED":
            log.append("weather_candidate_rejected", {"event": quotes["event_ticker"], **c,
                       "floor_f": fl["floor_f"]}, ts)
    res = {"event": quotes["event_ticker"], "now_utc": ts, "floor": fl, "candidates": cands,
           "nws_generated_at": nws["generatedAt"], "log_verify": log.verify()}
    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(render(res, quotes), encoding="utf-8")
    return res


def render(res: dict, quotes: dict) -> str:
    fl = res["floor"]
    L = ["# KXHIGHNY-26DEC26 nowcast check (generated)", "",
         f"_Generated by `src/weather_nowcast.py` at {res['now_utc']}. Demo account only; nothing was sent to Kalshi._", "",
         "## 1. Observed floor", "",
         f"KNYC (Central Park ASOS) maximum so far: **{fl['floor_f']} F** ({fl['floor_c']} C) at "
         f"{', '.join(fl['times_utc'])}. Coverage through {fl['coverage_through_utc']}; {fl['n_readings']} readings.",
         "The daily maximum can only rise during the local day, so every bucket whose top is below this floor "
         "settles NO. This is a logical deduction, not a forecast.",
         "", f"NWS forecast for the afternoon was 45 F (generated {res['nws_generated_at']}); the observed 46 F is above it.",
         "", "## 2. Candidates", "",
         "| Bucket | Side | Ask (USD) | Quote age (h) | Decision | Reasons |", "|---|---|---|---|---|---|"]
    for c in res["candidates"]:
        if c["certain_no_given_floor"]:
            L.append(f"| `{c['ticker']}` ({c['title']}) | NO | {c['ask']:.2f} | {c['quote_age_h']} | **{c['decision']}** | "
                     + "; ".join(c["reasons"]) + " |")
    L += ["", "Buckets not listed are still reachable given the floor and were not candidates.", "",
          "## 3. Limitations", "",
          "- Quotes are stale: every market's `updated_time` is 2026-12-25T11:06Z, about 35 hours before the check. "
          "The API does not say whether the book is live, so no current price is known.",
          "- Settlement uses The Weather Company CLINYC, not the KNYC ASOS feed. The Dec 25 settlement (55 F) matched "
          "the NWS CLI, which is evidence that the two agree, but a 1 F difference at the floor is not excluded.",
          "- The 09:51Z reading is missing from the feed. The floor does not depend on it, because the floor "
          "comes from the highest reading.",
          "- No authenticated order path exists in this sandbox. Orders can only come from the GitHub Actions workflow with the demo secrets, "
          "and that workflow is not registered for this branch (dispatch returns 404).",
          "- The rule was derived after the Dec 26 observations were read. Its first real test is any event "
          "where the rule is frozen before the bet. It is not out-of-sample evidence for Dec 26.",
          "", "## 4. Decision log", "",
          f"Hash-chained log `data/weather/decisions.jsonl`: chain valid = **{res['log_verify']['valid']}**, "
          f"records = {res['log_verify'].get('records', 'n/a')}.", ""]
    if res.get("settlement"):
        st = res["settlement"]
        L += ["## 5. Settlement (finalized)", "",
              f"Kalshi finalized {res['event']} at `settlement_ts` {st.get('settlement_ts', 'n/a')}. "
              f"Winning bucket: **{', '.join(st['winning'])}**. Floor-consistent: **{st['floor_consistent']}**.", ""]
        for c in st["candidates"]:
            L.append(f"- {c['ticker']}: NO certain-given-floor; settled `{c['settled_result']}`; "
                     f"NO ask at snapshot {c['ask_at_snapshot']} (stale); outcome correct = {c['outcome_correct']}. "
                     "Not traded.")
        L += ["", "Settlement source: The Weather Company CLINYC (https://weather.com/kalshi). Raw: data/raw/kalshi_kxhighny_26dec26_settled__3ET4G77GK6TTKD8AY12N0GNK72.json.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    out = run()
    print(json.dumps({"floor_f": out["floor"]["floor_f"],
                      "candidates": [(c["ticker"], c["decision"]) for c in out["candidates"] if c["certain_no_given_floor"]],
                      "log": out["log_verify"]}, indent=2))
