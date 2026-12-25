"""End-to-end pipeline: collect -> simulate -> gate -> seal -> trade -> report.

Runs autonomously. In the sandbox, Kalshi reads come from the verified cache and
trades are sealed to the ledger but not sent (``allow_trading`` defaults off);
in CI the secrets enable live demo trading.
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from datetime import datetime, timezone
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.collectors import (
    KalshiMarket, collect_kalshi_events, collect_all, NBAPlayer,
)
from src.executor import TradeExecutor
from src.ledger import Ledger
from src.reporting import generate_report
from src.strategy import (
    StrategyEngine, player_prop_projection, parlay_for_cleared_players,
    LEAGUE,
)

ROOT = Path(__file__).resolve().parent.parent
LOG = logging.getLogger("pipeline")


def run(allow_trading: bool = False, do_props: bool = True) -> dict:
    """One end-to-end cycle. Integrity rules enforced here:

    * trading requires BOTH the caller's ``allow_trading`` AND a PASS freshness gate;
    * a market is only sealed as a trade when an independent model produced it
      (weather today). Markets without an independent estimate are logged as
      rejections with the reason, never priced off their own mid;
    * simulated fixtures are PAPER results (no Kalshi market exists for them) and
      are never sent to the executor.
    """
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    from src.freshness import evaluate_freshness
    from src.weather import run_weather, render_report, REPORT_PATH

    t0 = time.time()
    fresh = evaluate_freshness()
    trading_ok = bool(allow_trading and fresh["status"] == "PASS")
    LOG.info("freshness gate: %s (bet surface %s)", fresh["status"], fresh["bet_surface"])

    ledger = Ledger()
    executor = TradeExecutor(ledger=ledger, allow_trading=trading_ok)
    engine = StrategyEngine()

    # 1. freeze pre-registration before the first bet
    prereg = engine.freeze_preregistration("full_game_sim")
    LOG.info("pre-registration frozen: %s", prereg)

    # 2. PAPER simulation of hypothetical NBA pairings (no Kalshi market exists)
    nba_sorted = sorted(engine.data["nba_teams"], key=lambda t: t["srs"], reverse=True)
    paper = []
    for i in range(min(6, len(nba_sorted) - 3)):
        home = nba_sorted[i]["team"]
        away = nba_sorted[i + 3]["team"]
        sim = engine.simulate_fixture(home, away, "nba", n=3000, seed=_stable_seed(home, away))
        if "error" in sim:
            LOG.warning("simulation skipped: %s", sim["error"])
            continue
        paper.append({"home": home, "away": away, "home_win_rate": sim["home_win_rate"],
                      "kind": "paper_simulation_no_market", "traded": False})

    # 3. real Kalshi markets from the verified cache: no independent model => logged rejection
    markets = collect_kalshi_events(engine_fetcher())
    unmodelled = []
    from src.prior import fit_blend_weight
    blend_fit = fit_blend_weight([], [], [], min_n=100)   # no settled OOS pairs yet
    for mk in markets:
        mid = mk.mid
        # The mid is used only as a placeholder so the decision is still logged. The
        # edge is zero by construction, and the estimator gate rejects it.
        sim = {"estimator": {"prob_yes": mid, "confidence": 0.0, "disagreement": 1.0,
                             "agreement": 0.0, "estimators": {}}}
        secs = None
        if mk.close_time:
            close = datetime.fromisoformat(mk.close_time.replace("Z", "+00:00"))
            secs = (close - datetime.now(timezone.utc)).total_seconds()
        d = engine.decide(mk, "YES", mid, sim=sim, seconds_to_resolve=secs, rho=0.0)
        res = executor.execute(d)
        unmodelled.append({"market": mk.ticker, "mid": round(mid, 4), "status": res.status,
                           "reason": ("no independent estimator; market mid is the only prior, so edge = 0 by "
                                      "construction. Market-anchored blend: "
                                      + ("fitted" if blend_fit else "NO MEASURED WEIGHT (n<100 settled OOS)"))})
        LOG.info("kalshi %s -> %s", mk.ticker, res.status)

    # 4. weather: the only market family with an independent model in this build
    wx = run_weather(executor, ledger=ledger, allow_trading=trading_ok)
    LOG.info("weather: %d sides evaluated, %d allowed, %d orders", wx["sides_evaluated"],
             wx["sides_allowed"], wx["orders_sent"])

    # 5. player props (PROXY only: no game logs in cache; see Flagged for Review)
    props = []
    parlay = {}
    if do_props:
        players = [NBAPlayer(**p) for p in engine.data["nba_players"]]
        cleared = []
        for p in players[:13]:
            line = round(p.pts - 1.5, 1)   # proxy line; NOT a book line
            proj = player_prop_projection(p, LEAGUE["nba"]["pace"], LEAGUE["nba"]["pace"], line)
            cleared.append(proj)
            props.append(proj)
        parlay = parlay_for_cleared_players(cleared)

    # 6. record price points for time-vs-price tracking
    for mk in markets:
        ledger.record_price(mk.event_ticker, mk.ticker, mk.mid, note="pipeline snapshot")
        ledger.record_event(event_ticker=mk.event_ticker, title=mk.event_title,
                            category=mk.event_category, status="open")

    # 7. settle any resolved events (needs official finals; see settlement notes)
    settle_resolved(ledger)

    # 8. reports
    report = generate_report(ledger, [])
    wx_path = REPORT_PATH
    wx_path.write_text(render_report(wx, fresh), encoding="utf-8")

    out = {
        "run_utc": fresh["checked_at_utc"],
        "freshness": {"status": fresh["status"], "bet_surface": fresh["bet_surface"],
                      "failing": fresh["failing"]},
        "trading_enabled_this_run": trading_ok,
        "preregistration": str(prereg),
        "paper_simulations": paper,
        "kalshi_markets": len(markets),
        "unmodelled_rejections": unmodelled,
        "weather": {k: wx[k] for k in ("event_ticker", "event_date", "mu_f", "sigma_f",
                                       "buckets", "two_sided_buckets", "sides_evaluated",
                                       "sides_allowed", "orders_sent", "observation_log",
                                       "prereg_sha256")},
        "player_props_proxy": len(props),
        "parlay_proxy": {k: v for k, v in parlay.items() if k != "rho"},
        "ledger_integrity": ledger.integrity_report(),
        "report": str(report),
        "weather_report": str(wx_path),
        "elapsed_s": round(time.time() - t0, 2),
    }
    (ROOT / "reports" / "PIPELINE_SUMMARY.json").write_text(
        json.dumps(out, indent=2, default=str), encoding="utf-8")
    return out


def _stable_seed(home: str, away: str) -> int:
    """Process-independent seed (Python's hash() is salted per process)."""
    import hashlib
    return int(hashlib.sha256(f"{home}|{away}".encode()).hexdigest()[:8], 16)


def engine_fetcher():
    from src.fetch_transport import Fetcher
    return Fetcher(use_cache=True)


def settle_resolved(ledger: Ledger) -> int:
    """Settle sealed trades whose market already has a Kalshi result."""
    events = {e["event_ticker"]: e for e in ledger.queries()["events"]}
    settled = 0
    for t in ledger.queries()["trades"]:
        if t.get("state") != "published":
            continue
        ev = events.get(t.get("event_ticker"))
        # markets in the snapshot carry a result; settle if present
        if ev and ev.get("settled_value"):
            ok = ledger.settle(t["record_hash"], t["entry_price"],
                               ev["settled_value"], 0.0)
            if ok:
                settled += 1
    return settled


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trade", action="store_true",
                    help="actually place Kalshi demo orders (needs secrets)")
    ap.add_argument("--no-props", action="store_true")
    args = ap.parse_args()
    out = run(allow_trading=args.trade, do_props=not args.no_props)
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
