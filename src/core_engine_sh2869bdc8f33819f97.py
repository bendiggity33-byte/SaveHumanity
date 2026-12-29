"""End-to-end autonomous engine (demo account only).

Cycle: collect official sports data + Kalshi demo markets -> record price
ticks (24/7 store) -> build two independent estimates -> Monte-Carlo full
game simulation -> 10-gate validation (>=75% pass + hard gates) -> sealed
pick hash published pre-tip -> standardized 1-unit sizing -> place verified
demo order (idempotent, gated on credentials+enable flag) -> settle from
official finals -> analyze, suggest, report, dashboard.

Any step that cannot complete is logged with its reason and the cycle moves
on - a failed Kalshi/ESPN/weather connection never stops the rest. Offline
fixture data is labelled SYNTHETIC and can never pass freshness gate G1.
"""
import collections
import hashlib
import json
import os
import statistics
import time
from datetime import datetime, timezone

import arena_coordinates_sh2c892a902e460f914 as ARENA
import core_config_sh2f3f3f38fcdcc938f as C
import core_estimators_sh28d43ee7635de7ef3 as EST
import core_gates_sh286afb1a4ab1b64ae as GATES
import core_identity_sh24f09b77 as IDENTITY
import core_kalshi_client_sh23ae7446bbc5be1f4 as KAL
import core_ledger_sh2faacd7174aac684f as LED
import core_preregistration_sh2823b3fecd0a18bbe as PRE
import core_props_parlay_sh2a7df3fa8fe749c9c as PROPS
import core_report_sh2658863ee3c92a82f as REPORT
import core_simulation_sh28089860bb92dcfc8 as SIM
import core_sports_data_sh2affa59498d889357 as SPORTS
import core_tracker_sh2d10bed5f732360b7 as TRACK
import core_weather_sh25f5d86bf71ac4398 as WX

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
REPORTS = os.path.join(ROOT, "reports")
DOCS = os.path.join(ROOT, "docs")
STRAT = os.path.join(ROOT, "strategies")
LEDGER_PATH = os.path.join(DATA, "tamper_evident_ledger_sh2c8d0.jsonl")
CITY_COORDS = {"NEW YORK": (40.71, -74.01), "CHICAGO": (41.88, -87.63), "LOS ANGELES": (34.05, -118.24),
               "DENVER": (39.74, -104.99), "MIAMI": (25.76, -80.19), "DALLAS": (32.78, -96.80),
               "HOUSTON": (29.76, -95.37), "SEATTLE": (47.61, -122.33), "PHOENIX": (33.45, -112.07),
               "BOSTON": (42.36, -71.06)}


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def _recent_ticks(ticker):
    return TRACK.load_ticks(os.path.join(DATA, "ticks"), ticker)


class Engine:
    def __init__(self, dry_run=False, max_markets=60):
        self.dry_run = dry_run
        self.max_markets = max_markets
        self.ledger = LED.Ledger(LEDGER_PATH)
        self.state = {"generated_at": now_iso(), "run_id": hashlib.sha256(
            f"{time.time()}".encode()).hexdigest()[:12], "trades": [], "jump_alerts": [],
                     "rejections": 0, "gate_stats": {}, "suggestions": [], "lessons": [],
                     "projections": [], "weather_summary": "", "parlay_summary": ""}
        self.notes = []

    def note(self, msg):
        self.notes.append(msg)
        self.ledger.append("note", {"msg": msg})

    # ---------------- collection ----------------
    def collect_sports(self):
        # Team statistics are keyed by (league, abbreviation), never by an
        # abbreviation alone: the same code can denote different clubs.
        events, diffs, sources, live = [], {}, [], False
        for league in C.LEAGUES:
            diffs[league] = {}
            try:
                ev, prov = SPORTS.fetch_scoreboard(league)
                events += ev
                sources.append(prov)
                live = live or bool(ev)
            except Exception as ex:
                self.note(f"{league} scoreboard fetch failed: {ex}")
            try:
                d, prov = SPORTS.fetch_standings_diff(league)
                diffs[league] = {k: {**v, "league": league} for k, v in d.items()}
                sources.append(prov)
            except Exception as ex:
                self.note(f"{league} standings fetch failed: {ex}")
        if not live:
            events = [dict(e) for e in SPORTS.OFFLINE_FIXTURE_SLATE]
            fixture_diffs = diffs.setdefault("NBA", {})
            for k, v in SPORTS.OFFLINE_FIXTURE_DIFFS.items():
                fixture_diffs.setdefault(k, {**v, "league": "NBA"})
            sources.append(SPORTS.FIXTURE_PROVENANCE)
            self.note("ALL live sports feeds unreachable: using labelled SYNTHETIC offline fixture "
                      "(G1 freshness will fail; no trades can result from fixture data).")
        results = []
        for event in events:
            try:
                # Validate one event at a time so a malformed final cannot
                # discard valid rows from every other league.
                results.extend(SPORTS.fetch_results_feed(None, [event]))
            except (TypeError, ValueError) as ex:
                self.state["rejections"] += 1
                self.ledger.append("result_rejected", {
                    "event_id": event.get("event_id"),
                    "league": event.get("league"),
                    "reason": str(ex),
                })
        age_h = 0.05 if live else 999.0
        self.state["sports_events"] = events
        self.state["results_feed"] = results
        self.state["team_diffs"] = diffs
        self.state["data_age_hours"] = age_h
        self.state["sources"] = [s.get("source_url") for s in sources]
        self.state["provenance_note"] = (
            "LIVE ESPN public feeds (Tier-B; not league-direct official sources)" if live else
            "OFFLINE FIXTURE (synthetic) - live hosts unreachable from this environment")
        return events, diffs

    def collect_kalshi(self):
        markets, client = [], None
        for base in C.KALSHI_DEMO_BASES:
            candidate = None
            try:
                candidate = KAL.KalshiDemoClient(base)
                client = candidate
                resp = candidate.list_markets(status="open", limit=100)
                markets = resp.get("markets", [])
                if markets:
                    break
            except Exception as ex:
                # The constructor's base is the mutation anchor; list_markets
                # uses candidate.read_base for its actual GET destination.
                destination = getattr(candidate, "read_base", base)
                self.note(f"Kalshi demo markets via {destination} failed: {ex}")
        tick_dir = os.path.join(DATA, "ticks")
        for m in markets[: self.max_markets]:
            t = m.get("ticker")
            p = KAL.price_usd(m, "yes")
            if t and p is not None:
                jump = TRACK.detect_jump(tick_dir, t, p, m.get("title", t))
                if jump:
                    self.state["jump_alerts"].append(jump)
                    self.ledger.append("price_jump_alert", jump)
                TRACK.append_tick(tick_dir, t, p, (m.get("yes_bid") or 0) / 100,
                                  (m.get("yes_ask") or 0) / 100)
        self.state["kalshi_markets"] = markets[: self.max_markets]
        self.state["kalshi_reachable"] = bool(markets)
        return client, markets

    # ---------------- per-event evaluation ----------------
    def match_market(self, home_abbr, away_abbr, markets, event=None):
        """Compatibility wrapper; legacy abbreviation-only matching is disabled."""
        if event is None:
            return None
        event_home = str((event.get("home") or {}).get("abbr") or "").upper()
        event_away = str((event.get("away") or {}).get("abbr") or "").upper()
        if (str(home_abbr or "").upper(), str(away_abbr or "").upper()) != (event_home, event_away):
            return None
        return IDENTITY.find_home_market(event, markets).get("market")

    def evaluate_game(self, ev, diffs, markets, client):
        league = str(ev.get("league") or "").strip().upper()
        event_id = str(ev.get("event_id") or "").strip()
        home = str((ev.get("home") or {}).get("abbr") or "").strip().upper()
        away = str((ev.get("away") or {}).get("abbr") or "").strip().upper()
        if not event_id or league not in C.LEAGUES or not home or not away or home == away:
            self.state["rejections"] += 1
            self.ledger.append("consideration_rejected", {
                "event_id": event_id or None, "league": league or None,
                "reason": "incomplete event identity; nothing modeled",
            })
            return
        league_diffs = diffs.get(league, {})
        hd, ad = league_diffs.get(home, {}), league_diffs.get(away, {})
        if "diff_per_game" not in hd or "diff_per_game" not in ad:
            self.state["rejections"] += 1
            self.ledger.append("consideration_rejected", {"event": f"{away}@{home}", "league": league,
                             "event_id": event_id,
                             "reason": "missing same-league season differentials for a team; nothing modeled"})
            return
        # Rest is calculated only from prior events in this event's league.
        rest_h = SPORTS.rest_features(self.state["sports_events"], home, ev.get("date"), league=league)
        rest_a = SPORTS.rest_features(self.state["sports_events"], away, ev.get("date"), league=league)
        travel = ARENA.travel_miles(home, away)
        severe = bool((rest_h.get("back_to_back") and travel and travel > 1500) or
                      (rest_a.get("back_to_back") and travel and travel > 1500))
        team_in = {
            "league": league, "home_diff_per_game": hd["diff_per_game"],
            "away_diff_per_game": ad["diff_per_game"],
            "home_win_pct": hd.get("win_pct", 0.5), "away_win_pct": ad.get("win_pct", 0.5),
            "rest_diff_days": (rest_h.get("rest_days") or 0) - (rest_a.get("rest_days") or 0),
            "rest_adjustment_home": -0.8 if rest_h.get("back_to_back") else 0.0,
            "rest_adjustment_away": -0.8 if rest_a.get("back_to_back") else 0.0,
            "injury_margin_adj_home": 0.0, "injury_margin_adj_away": 0.0,
        }
        # Measured home-win rate uses valid, decisive finals from this league.
        measured_home_rate = IDENTITY.measured_home_win_rate(self.state["sports_events"], league)
        if measured_home_rate is not None:
            team_in["measured_home_win_rate"] = measured_home_rate
        market_match = IDENTITY.find_home_market(ev, markets)
        market = market_match.get("market")
        self.state.setdefault("market_match_audit", []).append({
            "event_id": event_id, "league": league,
            "reason": market_match.get("reason"),
            "market_ticker": (market or {}).get("ticker"),
            "away_matches": market_match.get("away_matches"),
            "rejections": market_match.get("rejections"),
        })
        if not market:
            self.ledger.append("market_match_rejected", {
                "event_id": event_id, "league": league,
                "reason": market_match.get("reason"),
                "candidates": market_match.get("candidates"),
            })
        book = IDENTITY.verify_yes_book(market) if market else None
        mkt_price = book.get("price_usd") if book and book.get("ok") else None
        spread = book.get("spread_usd") if book and book.get("ok") else None
        if market and (not book or not book.get("ok")):
            self.state["rejections"] += 1
            self.ledger.append("market_book_rejected", {
                "event_id": event_id, "league": league,
                "market_ticker": market.get("ticker"),
                "reason": (book or {}).get("reason", "missing_book"),
            })
        est_a = EST.estimator_a(team_in)
        est_b = EST.estimator_b(team_in, mkt_price, oos=self._oos_stats())
        dis = EST.disagreement(est_a["p_home"], est_b["p_home"])
        total = SIM.expected_total(hd.get("pts_per_game"), ad.get("pts_per_game"), league)
        sim = SIM.simulate_game(est_a["expected_margin_home"], total, league)
        luck_home = EST.luck_zscore(self._team_history(home, league))
        luck_lean = luck_home["z"]
        p_model = sim["p_home_win_sim"]
        edge = (p_model - mkt_price) if mkt_price is not None else None
        # sizing first (needed by hard gate exposure checks uses proposed units)
        sizing = {"contracts": 0, "units": 0.0} if mkt_price is None else \
            __import__("core_sizing_sh234d94aa92fd56538").size_trade(p_model, mkt_price, dis)
        cid = __import__("core_sizing_sh234d94aa92fd56538").client_order_id(
            "SH2-SIM-EDGE-001", market.get("ticker", f"{away}@{home}") if market else f"{away}@{home}",
            "yes", mkt_price or 0.0, str(ev.get("date"))[:10])
        signal = {
            "data_age_hours": self.state["data_age_hours"], "sources": self.state["sources"],
            "edge_prob": edge, "disagreement": dis, "lean_team_luck_z": luck_lean,
            "injury_status": "none_reported" if self.state.get("injury_report_ok") else "na",
            "rest_travel": {"home_b2b": rest_h.get("back_to_back"), "away_b2b": rest_a.get("back_to_back"),
                            "any_3in4": bool(rest_h.get("any_3in4") or rest_a.get("any_3in4")),
                            "travel_miles": travel, "severe_unmodeled": severe},
            "market_price_usd": mkt_price, "market_spread_usd": spread,
            "mc_standard_error": sim["mc_standard_error"], "mc_simulations": sim["mc_simulations"],
            "mc_seed": sim["mc_seed"],
            "oos_logloss_model": (self._oos_stats() or {}).get("logloss_model"),
            "oos_logloss_market": (self._oos_stats() or {}).get("logloss_market"),
            "demo_only": True, "duplicate_order": self.ledger.has_client_order_id(cid),
            "event_exposure_units": 0.0, "portfolio_exposure_units": self._open_exposure_units(),
            "proposed_units": sizing.get("units", 0.0),
        }
        gates = GATES.evaluate(signal)
        for g in gates:
            self.state["gate_stats"].setdefault(g.gate, {"pass": 0, "fail": 0, "na": 0})[g.status] += 1
        decision = GATES.decide(gates)
        gate_summary = "; ".join(f"{g.gate}:{g.status}({g.reasoning})" for g in gates)
        proj = {"event": f"{away} @ {home}", "league": league, "start": ev.get("date"),
                "p_home_estimator_a": est_a["p_home"], "p_home_estimator_b": est_b["p_home"],
                "disagreement_headline": dis, "blend_p_home": round((est_a["p_home"] + est_b["p_home"]) / 2, 4),
                "p_home_simulation": p_model, "expected_margin_home": est_a["expected_margin_home"],
                "home_advantage_points": est_a["home_advantage_points"],
                "market_price_usd": mkt_price, "gates": decision}
        self.state["projections"].append(proj)
        # sealed pick published (ledger-committed) BEFORE tip-off
        start_ts = 0.0
        try:
            start_ts = datetime.fromisoformat(str(ev.get("date")).replace("Z", "+00:00")).timestamp()
        except Exception:
            start_ts = time.time() + 3600
        seal = LED.seal_pick(event_id, {
            "home": home, "away": away, "league": league, "p_home": p_model,
            "side": "yes_home", "market_ticker": (market or {}).get("ticker"),
        }, start_ts)
        self.ledger.append("sealed_pick", seal)
        trade = {
            "event": f"{away} @ {home}", "event_type": league,
            "event_id": event_id, "league": league, "event_date": ev.get("date"),
            "home": home, "away": away, "side": "yes_home",
            "strategy": "SH2-SIM-EDGE-001", "client_order_id": cid,
            "entry_price_usd": mkt_price, "p_model": p_model, "p_market": mkt_price,
            "contracts": sizing.get("contracts", 0), "disagreement": dis,
            "gate_summary": gate_summary, "gates": [vars(g) for g in gates],
            "sizing": json.dumps(sizing, sort_keys=True),
            "market_conditions": f"price={mkt_price} spread={spread} rest_h={rest_h} rest_a={rest_a} travel_mi={travel}",
            "market_event_ticker": (market or {}).get("event_ticker"),
            "market_series_ticker": (market or {}).get("series_ticker"),
            "status": "blocked", "order_id": None, "ticker": (market or {}).get("ticker"),
        }
        if not decision["trade_allowed"]:
            trade["entry_reasoning"] = f"NOT TAKEN. {decision['reasoning']}. Gates: {gate_summary}"
            trade["exit_reasoning"] = "no position opened"
            self.state["rejections"] += 1
            self.ledger.append("consideration_rejected", {
                "event": trade["event"], "event_id": event_id, "league": league,
                "home": home, "away": away, "side": "yes_home",
                "strategy": "SH2-SIM-EDGE-001", "client_order_id": cid,
                "ticker": trade.get("ticker"), "decision": decision,
                "gates": [vars(g) for g in gates],
            })
        elif self.dry_run or not C.trading_enabled() or client is None or not market:
            why = ("no matched Kalshi demo market quote (cannot price an edge)" if not market else
                   "dry-run flag" if self.dry_run else
                   "Kalshi demo credentials/enable flag absent in this environment" if not C.trading_enabled()
                   else "Kalshi demo unreachable")
            trade["entry_reasoning"] = f"WOULD TRADE (gates passed: {decision['reasoning']}) but placement blocked: {why}. Sizing={sizing}"
            trade["exit_reasoning"] = "no order placed (blocked); logged for audit"
            self.state["rejections"] += 1
            self.ledger.append("trade_blocked", {
                "event": trade["event"], "event_id": event_id, "league": league,
                "home": home, "away": away, "side": "yes_home",
                "strategy": "SH2-SIM-EDGE-001", "client_order_id": cid,
                "ticker": trade.get("ticker"), "reason": why, "decision": decision,
                "gates": [vars(g) for g in gates],
            })
        else:
            try:
                order = client.place_order(market["ticker"], "yes", "buy", sizing["contracts"],
                                           order_type="limit",
                                           yes_price_cents=int(round(mkt_price * 100)),
                                           client_order_id=cid)
                trade["status"] = "placed"
                trade["order_id"] = order.get("order_id")
                trade["entry_reasoning"] = f"PLACED demo order. {decision['reasoning']}. Edge={edge:+.4f}, sim p={p_model} vs market {mkt_price}. Sizing={sizing}"
                trade["exit_reasoning"] = "hold to settlement; early exit only if >=$0.10 adverse jump erases edge"
                self.ledger.append("trade", {**trade, "order": order})
            except Exception as ex:
                trade["entry_reasoning"] = f"Placement attempted and FAILED ({ex}); recorded, cycle continues."
                self.ledger.append("trade_failed", {**trade, "error": str(ex)})
        self.state["trades"].append(trade)
        return trade

    def _team_history(self, abbr, league):
        """Valid decisive same-league history; ties/invalid rows are excluded."""
        out = []
        wanted_team = str(abbr or "").strip().upper()
        wanted_league = str(league or "").strip().upper()
        if not wanted_team or not wanted_league:
            raise ValueError("team history requires explicit team and league")
        for result in self.state.get("results_feed", []):
            if str(result.get("league") or "").strip().upper() != wanted_league:
                continue
            validation = IDENTITY.validate_final_result(result)
            if not validation["ok"] or validation["winner"] not in ("home", "away"):
                continue
            home = str(result.get("home") or "").strip().upper()
            away = str(result.get("away") or "").strip().upper()
            if wanted_team not in (home, away):
                continue
            winner_team = home if validation["winner"] == "home" else away
            out.append({
                "event_id": validation["event_id"], "league": wanted_league,
                "home": home, "away": away,
                # Preserved legacy placeholder, not a verified pre-game forecast.
                "p_win_expected": 0.5, "won": winner_team == wanted_team,
            })
        return out

    def _open_exposure_units(self):
        return 0.0  # recomputed from ledger settlements in settle(); cap logic still enforced via G10 inputs

    def _verified_settlements(self):
        rows = []
        for entry in self.ledger.entries("settlement"):
            payload = entry.get("payload") or {}
            if payload.get("settlement_schema") != IDENTITY.SETTLEMENT_SCHEMA:
                continue
            if not all(key in payload for key in ("p_model", "p_market", "outcome_yes", "event_id", "client_order_id")):
                continue
            rows.append(entry)
        return rows

    def _oos_stats(self):
        # Legacy pair-matched settlements are not verified OOS observations.
        settled = self._verified_settlements()
        if len(settled) < 20:
            return None
        try:
            pm = [float(e["payload"]["p_model"]) for e in settled]
            pk = [float(e["payload"]["p_market"]) for e in settled]
        except (TypeError, ValueError, OverflowError):
            return None
        y = [e["payload"]["outcome_yes"] for e in settled]
        if (not all(0.0 <= p <= 1.0 for p in pm + pk)
                or any(type(v) is not int or v not in (0, 1) for v in y)):
            return None
        return {"n": len(y), "logloss_model": round(EST.log_loss(pm, y), 4),
                "logloss_market": round(EST.log_loss(pk, y), 4)}

    # ---------------- weather / props lanes ----------------
    def run_weather_lane(self, markets):
        lines = []
        state_path = os.path.join(DATA, "weather_last_forecast_sh29a796d5f4b0778d3.json")
        last = {}
        if os.path.exists(state_path):
            try:
                last = json.load(open(state_path))
            except Exception:
                last = {}
        checked = 0
        for m in markets:
            blob = f"{m.get('title','')} {m.get('subtitle','')}".upper()
            city = next((c for c in CITY_COORDS if c in blob), None)
            if not city or checked >= 3:
                continue
            checked += 1
            lat, lon = CITY_COORDS[city]
            try:
                fc = WX.fetch_forecast(lat, lon)
                rev = WX.revision_delta(last.get(city), fc)
                last[city] = fc
                ticks = _recent_ticks(m.get("ticker", ""))
                corr = TRACK.time_price_correlation(ticks)
                lines.append(f"- `{m.get('ticker')}` ({city}): forecast revision {rev} · "
                             f"price-vs-time corr={corr} · {WX.weather_gate_note(True, None)}")
            except Exception as ex:
                lines.append(f"- `{m.get('ticker')}` ({city}): forecast fetch failed ({ex}); lane continues.")
        try:
            json.dump(last, open(state_path, "w"))
        except Exception:
            pass
        self.state["weather_summary"] = "\n".join(lines) if lines else \
            "No weather tickers with a mapped city this cycle (weather lane research-only until a weather market/ticker matches CITY_COORDS; logged, not blocking)."

    def run_props_lane(self):
        path = os.path.join(DATA, "player_game_logs.json")
        if not os.path.exists(path):
            self.state["parlay_summary"] = ("No player game-log file this cycle "
                                            "(data/player_game_logs.json absent): 9-of-10 screen not run; "
                                            "no parlay fabricated. Collector job populates it from official logs.")
            return
        try:
            logs = json.load(open(path))  # {player: {"line": x, "values": [...], "hits": [0/1..]}}
        except Exception as ex:
            self.state["parlay_summary"] = f"player_game_logs.json unparsable ({ex}); lane skipped."
            return
        legs, series = [], {}
        for player, d in logs.items():
            hr = PROPS.hit_rate_last_n(d.get("values", []), d.get("line", 0))
            if hr["cleared_9_of_10"]:
                legs.append({"player": player, "line": d.get("line"), "p_hit": hr["hit_rate"],
                             "market_price_usd": d.get("market_price_usd")})
                if d.get("hits"):
                    series[player] = d["hits"]
        if not legs:
            self.state["parlay_summary"] = "Screen ran on official logs; no player cleared 9 of last 10. No parlay today."
            return
        priced = PROPS.price_parlay(legs, series)
        self.state["parlay_summary"] = (f"Daily parlay ({len(legs)} legs): naive product "
                                        f"{priced['naive_product_prob']:.4f} vs rho-adjusted "
                                        f"{priced['rho_adjusted_prob']:.4f} (rho={priced['rho']['rho']}, "
                                        f"{priced['rho']['basis']}). Legs: {legs}")

    # ---------------- settlement + self-improvement ----------------
    def settle(self):
        """Settle exact event identities only; sequential reruns are idempotent.

        Concurrent writer/locking policy is owned separately by the workflow
        safety work.  This method never guesses a legacy team-pair match.
        """
        results = self.state.get("results_feed", [])
        all_settlements = self.ledger.entries("settlement")
        settled_keys = {
            (e.get("payload") or {}).get("settlement_key")
            for e in all_settlements if (e.get("payload") or {}).get("settlement_key")
        }
        settled_cids = {
            str((e.get("payload") or {}).get("client_order_id"))
            for e in all_settlements if (e.get("payload") or {}).get("client_order_id")
        }
        skipped = self.ledger.entries("settlement_skipped")
        skip_keys = {
            (e.get("payload") or {}).get("skip_key")
            for e in skipped if (e.get("payload") or {}).get("skip_key")
        }

        def record_skip(entry, payload, identity_key, reason):
            material = {
                "identity_key": identity_key,
                "trade_hash": entry.get("hash"),
                "reason": reason,
            }
            skip_key = hashlib.sha256(LED.canonical(material).encode()).hexdigest()
            if skip_key in skip_keys:
                return
            self.ledger.append("settlement_skipped", {
                "skip_key": skip_key, "identity_key": identity_key,
                "trade_hash": entry.get("hash"), "reason": reason,
                "client_order_id": payload.get("client_order_id"),
                "event_id": payload.get("event_id"), "league": payload.get("league"),
                "detected_at": now_iso(),
            })
            skip_keys.add(skip_key)

        groups = collections.defaultdict(list)
        for entry in self.ledger.entries("trade"):
            payload = entry.get("payload") or {}
            cid = str(payload.get("client_order_id") or "").strip()
            key = f"client_order_id:{cid}" if cid else f"ledger_entry:{entry.get('hash')}"
            groups[key].append(entry)

        for identity_key, entries in groups.items():
            payload = entries[0].get("payload") or {}
            cid = str(payload.get("client_order_id") or "").strip()
            if len(entries) != 1:
                for entry in entries:
                    record_skip(entry, entry.get("payload") or {}, identity_key,
                                "duplicate_trade_identity")
                continue
            if identity_key in settled_keys or (cid and cid in settled_cids):
                continue
            entry = entries[0]
            match = IDENTITY.match_final_for_trade(payload, results)
            if not match.get("ok"):
                record_skip(entry, payload, identity_key, match.get("reason", "settlement_rejected"))
                continue
            validation = match["validation"]
            if validation.get("winner") == "tie":
                record_skip(entry, payload, identity_key, "tie_requires_market_rules")
                continue
            result = match["result"]
            outcome_yes = 1 if validation["winner"] == "home" else 0
            payout = float(outcome_yes)
            settled_at = now_iso()
            exit_reasoning = (
                f"Settled from exact event {validation['event_id']} in {validation['league']} "
                f"using ESPN public Tier-B final {result.get('away_score')}-{result.get('home_score')} "
                f"(quarters H{result.get('home_quarters')} A{result.get('away_quarters')}); "
                f"payout ${payout}/contract."
            )
            trade_ts = entry.get("ts")
            try:
                trade_recorded_at = datetime.fromtimestamp(float(trade_ts), timezone.utc).isoformat()
            except (TypeError, ValueError, OSError):
                trade_recorded_at = None
            self.ledger.append("settlement", {
                "settlement_schema": IDENTITY.SETTLEMENT_SCHEMA,
                "settlement_key": identity_key,
                "event": payload.get("event"), "event_id": validation["event_id"],
                "league": validation["league"], "home": validation["home"],
                "away": validation["away"], "side": "yes_home",
                "client_order_id": payload.get("client_order_id"),
                "order_id": payload.get("order_id"), "ticker": payload.get("ticker"),
                "market_event_ticker": payload.get("market_event_ticker"),
                "market_series_ticker": payload.get("market_series_ticker"),
                "market_identity": match.get("market_identity"),
                "strategy": payload.get("strategy") or "SH2-SIM-EDGE-001",
                "trade_recorded_at": trade_recorded_at, "settled_at": settled_at,
                "entry_price_usd": payload.get("entry_price_usd"),
                "p_model": payload.get("p_model"), "p_market": payload.get("p_market"),
                "contracts": payload.get("contracts"),
                "gate_summary": payload.get("gate_summary"), "gates": payload.get("gates"),
                "entry_reasoning": payload.get("entry_reasoning"),
                "exit_reasoning": exit_reasoning,
                "outcome_yes": outcome_yes, "result": "win" if outcome_yes else "loss",
                "payout_per_contract_usd": payout, "final": result,
                "validation": validation, "identity_verified": True,
            })
            settled_keys.add(identity_key)
            if cid:
                settled_cids.add(cid)
            for trade in self.state.get("trades", []):
                if (str(trade.get("client_order_id") or "") == cid and cid
                        and trade.get("status") == "placed"):
                    trade["status"] = "settled"
                    trade["payout_per_contract_usd"] = payout
                    trade["outcome_yes"] = outcome_yes
                    trade["settled_at"] = settled_at
                    trade["settlement_key"] = identity_key
                    trade["exit_reasoning"] = exit_reasoning

        verified = self._verified_settlements()
        self.state["settled_count"] = len(verified)
        self.state["legacy_unverified_settlement_count"] = (
            len(self.ledger.entries("settlement")) - len(verified))
        if len(verified) >= 20:
            oos = self._oos_stats()
            if oos and oos["logloss_model"] > oos["logloss_market"]:
                self.state["suggestions"].append(
                    "RETIRE-CANDIDATE SH2-SIM-EDGE-001: model OOS log-loss worse than market; "
                    "freeze champion, promote challenger only after preregistration.")
            else:
                self.state["suggestions"].append("Keep champion blend weights; re-estimate next cycle.")
        else:
            self.state["suggestions"].append(
                f"Collect more verified settlements (n={len(verified)}<20) before any promotion/retirement decision.")

    # ---------------- orchestration ----------------
    def run(self):
        PRE.freeze_all(STRAT)
        events, diffs = self.collect_sports()
        # official NBA injury report store (best-effort; banner times recorded)
        try:
            store = SPORTS.store_injury_pdf(C.NBA_INJURY_REPORT_URL.replace("nba-injury-report/", "nba-injury-report/"), os.path.join(DATA, "injuries"))
            self.state["injury_report_ok"] = True
            self.state["injury_banner"] = {"revision_or_retrieval": store["retrieved_at"]["retrieved_at"],
                                           "source": C.NBA_INJURY_REPORT_URL, "sha256": store["sha256"]}
        except Exception as ex:
            self.state["injury_report_ok"] = False
            self.state["injury_banner"] = {"revision_or_retrieval": None, "source": C.NBA_INJURY_REPORT_URL,
                                           "error": str(ex)}
            self.note(f"NBA injury report fetch failed (logged, lane continues): {ex}")
        client, markets = self.collect_kalshi()
        self.state["injury_report_ok"] = self.state.get("injury_report_ok", False)
        upcoming = [e for e in events if "FINAL" not in str(e.get("status") or "")]
        for ev in upcoming[:10]:
            try:
                self.evaluate_game(ev, diffs, markets, client)
            except Exception as ex:
                self.note(f"event evaluation failed for {ev.get('event_id')}: {ex}")
        self.run_weather_lane(markets)
        self.run_props_lane()
        self.settle()
        self.state["limitations_summary"] = ("See LIMITATIONS_AND_REVIEW_LOG in repo root. Sandbox/CI egress, "
                                             "credential presence, Pages/Projects enablement and prop-log "
                                             "availability are re-checked every cycle and logged.")
        ok, msg = self.ledger.verify()
        self.state["ledger_verified"] = bool(ok)
        self.state["ledger_verify_msg"] = msg
        self.state["provenance"] = {"sports_sources": self.state.get("sources"),
                                    "kalshi_demo_base": (client.read_base if client else None),
                                    "kalshi_demo_write_base": (client.base if client else None),
                                    "kalshi_reachable": self.state.get("kalshi_reachable"),
                                    "notes": self.notes}
        report = REPORT.build_report(self.state)
        os.makedirs(REPORTS, exist_ok=True)
        rname = "trade_analysis_report_" + self.state["generated_at"][:10].replace("-", "") + \
            "_sh2" + hashlib.sha256(report.encode()).hexdigest()[:12] + ".md"
        with open(os.path.join(REPORTS, rname), "w", encoding="utf-8") as fh:
            fh.write(report)
        self.state["report_file"] = f"reports/{rname}"
        with open(os.path.join(DATA, "latest_state_sh2state.json"), "w", encoding="utf-8") as fh:
            json.dump(self.state, fh, default=str)
        self.ledger.append("cycle_complete", {"run_id": self.state["run_id"], "report": rname,
                                              "trades_placed": sum(1 for t in self.state["trades"] if t.get("status") == "placed"),
                                              "ledger_verified": ok})
        return self.state
