"""Isolated, pre-registered research math for arena/2ce6636f (demo only)."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import statistics
from datetime import datetime, timezone
from html.parser import HTMLParser

STRATEGY = "SH-2CE6636F-FULLGAME-DUAL-v1"
PROP_STRATEGY = "SH-2CE6636F-PROP-9OF10-v1"
WEATHER_STRATEGY = "SH-2CE6636F-WEATHER-REVISION-v1"
GATES = ("FRESHNESS", "PROVENANCE", "EDGE", "EV", "AGREEMENT", "SAMPLE", "INJURY", "LIQUIDITY", "CONCENTRATION", "RISK")
HARD = ("PROVENANCE", "RISK")
THRESHOLD = 0.75
SIMS = 10_000
SD = {"NBA": 12.0, "NFL": 14.0, "NCAA Football": 17.0, "NCAA Men's Basketball": 13.0, "NCAA Women's Basketball": 13.0}
FEE_RATE = 0.07


def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def stamp(value):
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()
    except (ValueError, TypeError):
        return None


def iso(value):
    return datetime.fromtimestamp(float(value), timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z") if value is not None else None


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode()
    return hashlib.sha256(value).hexdigest()


def numeric(value, default=None):
    try:
        if value is None or isinstance(value, bool):
            return default
        if isinstance(value, str):
            value = value.strip().replace(",", "")
        v = float(value)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def dollars(row, field):
    if row.get(field + "_dollars") not in (None, ""):
        return numeric(row.get(field + "_dollars"))
    if row.get(field + "_cents") not in (None, ""):
        n = numeric(row.get(field + "_cents"))
        return n / 100 if n is not None else None
    n = numeric(row.get(field))
    return n / 100 if n is not None and n > 1 else n


def quote(row):
    bid, ask = dollars(row, "yes_bid"), dollars(row, "yes_ask")
    # A zero-size boundary quote is not a tradable side. Keep it as a value,
    # but never silently turn an absent quote into zero or 0.50.
    bid_size = numeric(row.get("yes_bid_size_fp"), numeric(row.get("yes_bid_size")))
    ask_size = numeric(row.get("yes_ask_size_fp"), numeric(row.get("yes_ask_size")))
    if bid == 0 and (bid_size is None or bid_size <= 0):
        bid = None
    if ask == 1 and (ask_size is None or ask_size <= 0):
        ask = None
    mid = (bid + ask) / 2 if bid is not None and ask is not None else None
    return {"yes_bid": bid, "yes_ask": ask, "yes_mid": mid,
            "last_price": dollars(row, "last_price"), "bid_size": bid_size, "ask_size": ask_size,
            "spread": round(ask - bid, 6) if bid is not None and ask is not None else None,
            "two_sided": bid is not None and ask is not None and 0 < bid < ask < 1 and (bid_size is None or bid_size > 0) and (ask_size is None or ask_size > 0)}


def category(ticker, explicit=None):
    t = (ticker or "").upper()
    if explicit and explicit.lower() not in ("other", "unknown", "sports", "", "none"):
        aliases={"ncaa-fb":"NCAA Football","ncaaf":"NCAA Football","ncaa-mb":"NCAA Men's Basketball","ncaam":"NCAA Men's Basketball","ncaab":"NCAA Men's Basketball","ncaa-wb":"NCAA Women's Basketball","ncaaw":"NCAA Women's Basketball"}
        return aliases.get(explicit.lower(),explicit)
    rules = [("KXNCAAF", "NCAA Football"), ("KXNCAAW", "NCAA Women's Basketball"), ("KXNCAAM", "NCAA Men's Basketball"),
             ("KXNCAAB", "NCAA Men's Basketball"), ("KXNFL", "NFL"), ("KXNBA", "NBA"), ("KXNRA", "NBA"),
             ("KXHIGH", "Weather"), ("KXLOW", "Weather"), ("KXPRECIP", "Weather"), ("KXWIND", "Weather"),
             ("KXBTC", "Crypto"), ("KXETH", "Crypto"), ("KXSOL", "Crypto"), ("KXDOGE", "Crypto"),
             ("KXPRES", "Elections/Politics"), ("KXPRIM", "Elections/Politics"), ("KXELECT", "Elections/Politics"),
             ("KXMENTION", "Mentions"), ("KXGOLD", "Commodities"), ("KXOIL", "Commodities"),
             ("KXFED", "Economics"), ("KXCPI", "Economics"), ("KXGDP", "Economics"), ("KXJOBS", "Economics"),
             ("KXCOMPANY", "Companies"), ("KXSPX", "Finance"), ("KXINX", "Finance"), ("KXNASDAQ", "Finance"),
             ("KXPERP", "Perps"), ("KXINVEST", "Invest"), ("KXTECH", "Tech/Science"), ("KXSCI", "Tech/Science"),
             ("KXCULTURE", "Culture"), ("KXOSCAR", "Culture"), ("KXGRAMMY", "Culture")]
    for prefix, name in rules:
        if t.startswith(prefix):
            return name
    return "Other"


def market_kind(ticker):
    t = (ticker or "").upper()
    if "GAME-" in t and not t.startswith(("KXNBA1Q","KXNBA2Q","KXNBA3Q","KXNBA4Q","KXNBA1H","KXNBA2H","KXNFL1Q","KXNFL2Q","KXNFL3Q","KXNFL4Q","KXNFL1H","KXNFL2H")):
        return "full_game"
    if t.startswith(("KXNBAPTS","KXNBAREB","KXNBAAST","KXNBA3PT","KXNBAPRA","KXNBAPR","KXNBAPA","KXNBARA","KXNFLPASS","KXNFLRRYDS","KXNFLREC","KXNFLTD","KXNFLRUSH","KXNFLPRYDS")):
        return "player_prop"
    if any(p in t for p in ("TOTAL", "SPREAD", "HANDICAP")):
        return "game_market"
    if not t.startswith(("KXNBATEAM","KXNBA1Q","KXNBA1H","KXNBA2Q","KXNBA2H","KXNBA3Q","KXNBA4Q")) and any(p in t for p in ("PTS", "REB", "AST", "3PT", "RRYDS", "PRYDS", "REC", "TD", "PASS", "YDS", "RUSH", "SACK", "TACKLE", "STL", "BLK")):
        return "player_prop"
    return "event"


def nba_season(date=None):
    value=datetime.fromisoformat(date).date() if date else datetime.now(timezone.utc).date()
    year=value.year if value.month>=7 else value.year-1
    return f"{year}-{str(year+1)[-2:]}"


def event_date(ticker):
    m = re.search(r"-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})", ticker or "", re.I)
    if not m:
        return None
    months = {n: i for i, n in enumerate(("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1)}
    return f"20{m.group(1)}-{months[m.group(2).upper()]:02}-{int(m.group(3)):02}"


def normalize_market(row, retrieved, source="kalshi_demo", source_url=None):
    q = quote(row)
    ticker = row.get("ticker") or row.get("market_ticker")
    if not ticker:
        return None
    event = row.get("event_ticker") or (ticker.rsplit("-", 1)[0] if "-" in ticker else ticker)
    close = row.get("close_time") or row.get("latest_expiration_time")
    occurrence = row.get("occurrence_datetime") or row.get("expected_expiration_time")
    return {"ticker": ticker, "event_ticker": event, "series_ticker": row.get("series_ticker") or event.split("-")[0],
            "title": row.get("title") or row.get("yes_sub_title") or ticker, "category": category(ticker, row.get("category")),
            "market_kind": market_kind(ticker), "event_date": event_date(ticker), "status": row.get("status"), "result": row.get("result") or None,
            "close_time": close, "occurrence_datetime": occurrence, "seconds_to_close": int(stamp(close) - stamp(retrieved)) if stamp(close) is not None and stamp(retrieved) is not None else None,
            "seconds_to_event": int(stamp(occurrence) - stamp(retrieved)) if stamp(occurrence) is not None and stamp(retrieved) is not None else None,
            "retrieved_at": retrieved, "source": source, "source_url": source_url or f"https://external-api.demo.kalshi.co/trade-api/v2/markets/{ticker}",
            "open_interest": numeric(row.get("open_interest_fp"), numeric(row.get("open_interest"))),
            "volume": numeric(row.get("volume_fp"), numeric(row.get("volume"))), "rules": row.get("rules_primary"), **q}


def ev(p, price, fee=FEE_RATE):
    return p - price - fee * price * (1 - price) if p is not None and price is not None else None


def fee_estimate(price, fee=FEE_RATE):
    return fee * price * (1 - price) if price is not None else None


def units(disagreement, edge_ev, bankroll=1000.0):
    if edge_ev is None or edge_ev <= 0:
        return {"units": 0.0, "tier": "none", "unit_usd": round(bankroll * .01, 2)}
    if disagreement is not None and disagreement <= .03 and edge_ev >= .05:
        n, tier = 1.0, "high"
    elif disagreement is not None and disagreement <= .08 and edge_ev >= .02:
        n, tier = .5, "medium"
    else:
        n, tier = .25, "low"
    return {"units": n, "tier": tier, "unit_usd": round(bankroll * .01, 2)}


def contracts(unit, unit_usd, price):
    return int(math.floor(unit * unit_usd / price)) if unit and price and 0 < price < 1 else 0


def normal_cdf(value):
    return .5 * (1 + math.erf(value / math.sqrt(2)))


def home_rate(finals):
    usable = [r for r in finals if r.get("verified") and r.get("league","NBA")=="NBA" and not r.get("neutral") and r.get("home_score") is not None and r.get("away_score") is not None and r["home_score"] != r["away_score"]]
    if len(usable) < 30:
        return None
    return sum(r["home_score"] > r["away_score"] for r in usable) / len(usable)


def luck(wins, losses, point_differential):
    if wins is None or losses is None or point_differential is None:
        return None
    n = wins + losses
    if n < 10:
        return None
    expected = normal_cdf(point_differential / 13.0)
    return (wins / n - expected) / math.sqrt(max(expected * (1 - expected) / n, 1e-9))


def monte_carlo(margin, sd, n=SIMS, seed=20261226):
    if not math.isfinite(margin) or not math.isfinite(sd) or sd <= 0 or n < 1:
        return None
    rng = random.Random(seed)
    hits = sum(rng.gauss(margin, sd) > 0 for _ in range(n))
    p = hits / n
    return {"probability": p, "n": n, "stderr": math.sqrt(p * (1 - p) / n)}


def independent(home, away, league, hca=None, seed=20261226):
    if not home or not away:
        return None
    hp, ap = numeric(home.get("points_for")), numeric(away.get("points_for"))
    hd, ad = numeric(home.get("points_against")), numeric(away.get("points_against"))
    if None in (hp, ap, hd, ad):
        return None
    h_off, a_off = numeric(home.get("off_rating")), numeric(away.get("off_rating"))
    h_def, a_def = numeric(home.get("def_rating")), numeric(away.get("def_rating"))
    h_pace, a_pace = numeric(home.get("pace")), numeric(away.get("pace"))
    if None in (h_off, a_off, h_def, a_def, h_pace, a_pace):
        return None
    sd = SD.get(league, 13.0)
    hca_points = statistics.NormalDist().inv_cdf(min(.99999, max(.00001, hca))) * sd if hca is not None and 0 <= hca <= 1 else None
    a_margin = (hp + ad - ap - hd) / 2 + (hca_points or 0)
    b_margin = ((h_pace + a_pace) / 2) / 100 * ((h_off + a_def) - (a_off + h_def)) / 2 + (hca_points or 0)
    a = normal_cdf(a_margin / sd)
    b = monte_carlo(b_margin, sd, seed=seed)
    if b is None:
        return None
    return {"estimator_a": a, "estimator_b": b["probability"], "disagreement": abs(a - b["probability"]),
            "blend": (a + b["probability"]) / 2, "margin_a": a_margin, "margin_b": b_margin,
            "n": b["n"], "stderr": b["stderr"], "hca_rate": hca, "hca_points": hca_points, "hca_pinned": hca_points is not None,
            "method": "A=traditional/opponent points; B=advanced pace/offense/defense Monte Carlo"}


def correlation(xs, ys):
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    return statistics.correlation(xs, ys)


def prop_form(logs, line, inclusive=True):
    if line is None or len(logs) < 10:
        return None
    values = [numeric(r.get("value") if isinstance(r,dict) else r) for r in logs[:10]]
    if any(v is None for v in values):
        return None
    hits=sum(v>=line if inclusive else v>line for v in values)
    return {"hits": hits, "n": 10, "qualified": hits >= 9,
            "mean": statistics.mean(values), "sd": statistics.pstdev(values),"inclusive":inclusive}


def parlay(legs, rho=None):
    if len(legs) < 2 or any(not 0 < x < 1 for x in legs):
        return None
    naive = math.prod(legs)
    if rho is None:
        return {"naive": naive, "rho": None, "joint": None, "status": "rho_not_measured"}
    joint = min(1.0, max(0.0, naive + rho * (min(legs) - naive)))
    return {"naive": naive, "rho": rho, "joint": joint, "status": "measured_rho_required"}


def gate(name, passed, value, detail):
    return {"name": name, "passed": bool(passed), "value": value, "detail": detail}


def gates(ctx):
    p = ctx.get("model") or {}
    q = ctx.get("market") or {}
    price = q.get("yes_ask")
    disagreement = p.get("disagreement")
    edge = p.get("blend") - price if p.get("blend") is not None and price is not None else None
    value = ev(p.get("blend"), price)
    tier = units(disagreement, value, ctx.get("bankroll", 1000))
    planned = tier["units"]
    age = ctx.get("age_hours", {})
    limits = {"market": 1, "schedule": 24, "stats": 168, "injuries": 12}
    fresh = all(age.get(k) is not None and 0 <= age[k] <= limits[k] for k in ("market", "schedule", "stats"))
    official = bool(ctx.get("official_schedule") and ctx.get("official_stats") and ctx.get("market_provenance")
                    and (ctx.get("league") != "NBA" or ctx.get("hca_pinned")))
    hard_risk = bool(ctx.get("demo_only") and ctx.get("authenticated") and ctx.get("reconciled",True) and ctx.get("pregame",True) and not ctx.get("duplicate") and planned > 0
                     and ctx.get("daily_units", 0) + planned <= 20 and 0 < (price or 0) < 1)
    result = [
        gate("FRESHNESS", fresh, age, "market ≤1h, official schedule ≤24h, stats ≤168h; missing is not fresh"),
        gate("PROVENANCE", official, official, "HARD: official schedule + official team stats + hashed Kalshi demo batch"),
        gate("EDGE", edge is not None and edge >= .03, edge, "model minus executable YES ask ≥0.03; never use mid"),
        gate("EV", value is not None and value >= .03, value, "after estimated 7% × price × (1-price), minimum $0.03; verify official fee table before live use"),
        gate("AGREEMENT", disagreement is not None and disagreement <= .15, disagreement, "independent estimator disagreement |A-B| ≤0.15; headline confidence"),
        gate("SAMPLE", p.get("n", 0) >= SIMS and p.get("stderr", 1) <= .005, p.get("n"), "at least 10,000 independent simulations and standard error ≤0.005"),
        gate("INJURY", bool(ctx.get("injury_known") and age.get("injuries") is not None and 0 <= age["injuries"] <= 12), ctx.get("injury_known"), "official injury revision ≤12h; missing injuries are not assumed clear"),
        gate("LIQUIDITY", bool(q.get("two_sided") and q.get("spread") is not None and q["spread"] <= .06 and (q.get("open_interest") or 0) >= 50), {"spread": q.get("spread"), "oi": q.get("open_interest")}, "two-sided, spread ≤$0.06 and OI ≥50"),
        gate("CONCENTRATION", ctx.get("exposure_after", 1) <= .20, ctx.get("exposure_after"), "event exposure incl. new order ≤20% bankroll"),
        gate("RISK", hard_risk, {"demo": ctx.get("demo_only"), "authenticated": ctx.get("authenticated"), "reconciled": ctx.get("reconciled",True), "pregame":ctx.get("pregame",True), "duplicate": ctx.get("duplicate"), "units": planned}, "HARD: demo-only, authenticated, reconciled, pre-tip, no duplicate, positive 1-unit ladder and daily ≤20u")]
    return result, {"passed": sum(g["passed"] for g in result), "total": len(result), "threshold": THRESHOLD,
                    "hard_ok": all(next(g["passed"] for g in result if g["name"] == name) for name in HARD),
                    "edge": edge, "ev": value, **tier}


def decision(ctx):
    result, metrics = gates(ctx)
    metrics["allowed"] = metrics["passed"] / metrics["total"] >= THRESHOLD and metrics["hard_ok"]
    metrics["decision"] = "BET" if metrics["allowed"] else "REJECT"
    metrics["reason"] = f"{metrics['passed']}/10; hard={'PASS' if metrics['hard_ok'] else 'FAIL'}; failed=" + ", ".join(g["name"] for g in result if not g["passed"])
    return result, metrics


def order_id(strategy, ticker, side, event_date_value):
    return "sh2ce6636f-" + digest(f"{strategy}|{ticker}|{side}|{event_date_value}")[:32]


def exit_decision(entry,bid,model_prob=None):
    if entry is None or bid is None or entry<=0 or bid<=0: return {"action":"HOLD","rule":"NO_TRADABLE_BID","reason":"No executable held-side bid; no exit order."}
    adverse=round(entry-bid,4); gain=round(bid-entry,4); value=ev(model_prob,bid)
    if bid<=entry*.5: rule="HARD_STOP"
    elif adverse>=.10: rule="STOP_LOSS"
    elif value is not None and value<0: rule="THESIS_INVALIDATED"
    elif gain>=.30 or bid>=.90: rule="TAKE_PROFIT"
    else: rule="HOLD"
    return {"action":"EXIT" if rule!="HOLD" else "HOLD","rule":rule,"reason":f"{rule}: entry=${entry:.2f}, held-side executable bid=${bid:.2f}, adverse=${adverse:.2f}, gain=${gain:.2f}, current EV={value}","adverse":adverse,"gain":gain,"ev":value}


def detect_jump(previous, current, threshold=.10):
    if not previous or not current or previous.get("ticker") != current.get("ticker"):
        return None
    a, b = previous.get("yes_mid"), current.get("yes_mid")
    if a is None or b is None or not previous.get("two_sided") or not current.get("two_sided"):
        return None
    delta = round(b - a, 6)
    if abs(delta) + 1e-12 < threshold:
        return None
    return {"ticker": current["ticker"], "previous": a, "current": b, "delta": delta,
            "from_at": previous.get("retrieved_at"), "at": current.get("retrieved_at"),
            "news_urls": [], "causation": "unverified; timestamp proximity is not causation"}


class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.tables=[]; self.links=[]; self.table=None; self.row=None; self.cell=None; self.table_links=None; self.row_links=None; self.cell_links=None
    def handle_starttag(self, tag, attrs):
        if tag == "table": self.table=[]; self.table_links=[]
        if tag == "tr" and self.table is not None: self.row=[]; self.row_links=[]
        if tag in ("td", "th") and self.row is not None: self.cell=[]; self.cell_links=[]
        if tag == "a" and self.cell_links is not None:
            href=dict(attrs).get("href")
            if href: self.cell_links.append(href)
    def handle_data(self, data):
        if self.cell is not None: self.cell.append(data)
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split())); self.row_links.append(self.cell_links); self.cell=None; self.cell_links=None
        if tag == "tr" and self.row is not None:
            if self.row: self.table.append(self.row); self.table_links.append(self.row_links)
            self.row=None; self.row_links=None
        if tag == "table" and self.table is not None:
            if self.table: self.tables.append(self.table); self.links.append(self.table_links)
            self.table=None; self.table_links=None


def nba_html(html, kind):
    parser=Tables(); parser.feed(html)
    for table in parser.tables:
        header=table[0]
        norm=[re.sub(r"[^A-Z0-9]", "", x.upper()) for x in header]
        if not any(x in norm for x in ("TEAM", "TEAMNAME")):
            continue
        def idx(*names):
            return next((norm.index(n) for n in names if n in norm), None)
        team=idx("TEAM", "TEAMNAME"); gp=idx("GP", "GAMESPLAYED")
        fields={"points_for": idx("PTS", "POINTS"), "points_against": idx("OPPPTS", "OPPPOINTS"), "off_rating": idx("OFFRTG", "OFFENSIVERATING"), "def_rating": idx("DEFRTG", "DEFENSIVERATING"), "pace": idx("PACE")}
        if kind == "traditional": fields={"points_for": fields["points_for"]}
        if kind == "opponent": fields={"points_against": fields["points_against"]}
        if kind == "advanced": fields={k: fields[k] for k in ("off_rating", "def_rating", "pace")}
        if team is None or not any(v is not None for v in fields.values()): continue
        out={}
        for row in table[1:]:
            if len(row) <= team or not row[team]: continue
            name=row[team].strip(); name=re.sub(r"\s+", " ", name)
            if len(name)<3: continue
            record={k: numeric(row[v]) for k,v in fields.items() if v is not None and v<len(row)}
            if gp is not None and gp<len(row): record["games_played"]=numeric(row[gp])
            if record and any(v is not None for v in record.values()): out[name]=record
        if out: return out
    return {}


def nba_player_logs(html):
    parser=Tables(); parser.feed(html)
    for ti,table in enumerate(parser.tables):
        norm=[re.sub(r'[^A-Z0-9]','',x.upper()) for x in table[0]]
        if 'MATCHUP' not in norm or 'PTS' not in norm: continue
        idx={k:norm.index(k) for k in ('MATCHUP','PTS','REB','AST','3PM') if k in norm}
        out=[]
        for ri,row in enumerate(table[1:],1):
            if len(row)<=max(idx.values()): continue
            m=re.match(r'([A-Za-z]+ \d{1,2}, \d{4})',row[idx['MATCHUP']])
            if not m: continue
            try: date=datetime.strptime(m.group(1),'%b %d, %Y').date().isoformat()
            except ValueError: continue
            rec={'date':date,'matchup':row[idx['MATCHUP']],'value':numeric(row[idx['PTS']])}
            for key,name in (('REB','rebounds'),('AST','assists'),('3PM','threes')):
                if key in idx: rec[name]=numeric(row[idx[key]])
            links=parser.links[ti][ri][idx['MATCHUP']] if ri<len(parser.links[ti]) and idx['MATCHUP']<len(parser.links[ti][ri]) else []
            for link in links:
                game=re.search(r'/(?:game|games)/(?:[a-z0-9-]*-)?(\d{10})(?:/|$)',link,re.I)
                if game: rec['game_id']=game.group(1); break
            if rec['value'] is not None: out.append(rec)
        if out: return out
    return []


def nba_player_career(html):
    parser=Tables(); parser.feed(html)
    for table in parser.tables:
        norm=[re.sub(r'[^A-Z0-9]','',x.upper()) for x in table[0]]
        if 'BYYEAR' not in norm or 'PTS' not in norm or 'GP' not in norm: continue
        idx={k:norm.index(k) for k in ('BYYEAR','TEAM','GP','PTS','REB','AST') if k in norm}
        out=[]
        for row in table[1:]:
            if len(row)<=max(idx.values()) or not re.fullmatch(r'\d{4}-\d{2}',row[idx['BYYEAR']]): continue
            out.append({'season':row[idx['BYYEAR']],'team':row[idx['TEAM']] if 'TEAM' in idx else None,'games':numeric(row[idx['GP']]),'ppg':numeric(row[idx['PTS']]),'rpg':numeric(row[idx['REB']]) if 'REB' in idx else None,'apg':numeric(row[idx['AST']]) if 'AST' in idx else None})
        if out: return out
    return []


def nba_api(payload):
    sets=payload.get("resultSets") or payload.get("resultSet") or []
    if isinstance(sets, dict): sets=[sets]
    for item in sets:
        headers=item.get("headers", []); rows=item.get("rowSet", [])
        if not headers or not rows: continue
        if "TEAM_NAME" not in headers: continue
        out={}
        for row in rows:
            d=dict(zip(headers,row)); name=d.get("TEAM_NAME")
            if not name: continue
            out[name]={"team_id": d.get("TEAM_ID"), "games_played": numeric(d.get("GP")), "wins": numeric(d.get("W")), "losses": numeric(d.get("L")),
                       "points_for": numeric(d.get("PTS")), "points_against": numeric(d.get("OPP_PTS")), "off_rating": numeric(d.get("OFF_RATING")),
                       "def_rating": numeric(d.get("DEF_RATING")), "pace": numeric(d.get("PACE"))}
        return out
    return {}


def nba_finals(payload):
    out=[]
    game=payload.get("game") or payload
    if str(game.get("gameStatus")) != "3" or not str(game.get("gameId","")).startswith("002"): return out
    home, away=game.get("homeTeam", {}), game.get("awayTeam", {})
    if not home or not away: return out
    def quarters(team): return [numeric(p.get("score")) for p in team.get("periods", []) if numeric(p.get("period"),0)<=4]
    def all_periods(team): return [numeric(p.get("score")) for p in team.get("periods", [])]
    hs, aws=numeric(home.get("score")), numeric(away.get("score"))
    if hs is None or aws is None: return out
    hq, aq=quarters(home), quarters(away); hp,ap=all_periods(home),all_periods(away)
    if len(hq)<4 or len(aq)<4 or any(v is None for v in hp+ap): return out
    if sum(hp)!=hs or sum(ap)!=aws: return out
    out.append({"game_id": str(game.get("gameId")), "league":"NBA", "date": (game.get("gameTimeLocal") or game.get("gameEt") or "")[:10],
                "home": f"{home.get('teamCity','')} {home.get('teamName','')}".strip(), "away": f"{away.get('teamCity','')} {away.get('teamName','')}".strip(),
                "home_score": hs, "away_score": aws, "home_quarters": hq, "away_quarters": aq, "home_periods":hp,"away_periods":ap,"home_code":home.get("teamTricode"),"away_code":away.get("teamTricode"),"neutral":game.get("isNeutral",False),"verified": True})
    return out


NBA_CODES={"ATL":"Atlanta Hawks","BOS":"Boston Celtics","BKN":"Brooklyn Nets","CHA":"Charlotte Hornets","CHI":"Chicago Bulls","CLE":"Cleveland Cavaliers","DAL":"Dallas Mavericks","DEN":"Denver Nuggets","DET":"Detroit Pistons","GSW":"Golden State Warriors","HOU":"Houston Rockets","IND":"Indiana Pacers","LAC":"LA Clippers","LAL":"Los Angeles Lakers","MEM":"Memphis Grizzlies","MIA":"Miami Heat","MIL":"Milwaukee Bucks","MIN":"Minnesota Timberwolves","NOP":"New Orleans Pelicans","NYK":"New York Knicks","OKC":"Oklahoma City Thunder","ORL":"Orlando Magic","PHX":"Phoenix Suns","PHI":"Philadelphia 76ers","POR":"Portland Trail Blazers","SAC":"Sacramento Kings","SAS":"San Antonio Spurs","TOR":"Toronto Raptors","UTA":"Utah Jazz","WAS":"Washington Wizards"}
NBA_ALIASES={"GS":"GSW","GSW":"GSW","NY":"NYK","NYK":"NYK","NO":"NOP","NOP":"NOP","SA":"SAS","SAS":"SAS","WSH":"WAS","WAS":"WAS","PHO":"PHX","PHX":"PHX","UTAH":"UTA","UTA":"UTA","CHO":"CHA","CHA":"CHA","BRK":"BKN","BKN":"BKN","LA":"LAL","LAL":"LAL","LAC":"LAC"}


def nba_schedule(payload):
    data=payload.get("scoreboard",payload.get("leagueSchedule",payload))
    dates=data.get("gameDates",[])
    games=data.get("games",[]) if isinstance(data.get("games",[]),list) else []
    for day in dates:
        games.extend(day.get("games",[]))
    out=[]
    for g in games:
        home=g.get("homeTeam",{}); away=g.get("awayTeam",{})
        if not home or not away or not g.get("gameId") or not str(g["gameId"]).startswith("002"):
            continue
        dt=g.get("gameEt") or g.get("gameDateTimeEst") or g.get("gameDateEst") or ""
        if not dt: continue
        if "/" in dt:
            try: dt=datetime.strptime(dt,"%m/%d/%Y %H:%M:%S").date().isoformat()
            except ValueError: continue
        date=dt[:10]
        hc=home.get("teamTricode") or ""; ac=away.get("teamTricode") or ""
        out.append({"game_id":str(g["gameId"]),"date":date,"league":"NBA","home":f"{home.get('teamCity','')} {home.get('teamName','')}".strip(),"away":f"{away.get('teamCity','')} {away.get('teamName','')}".strip(),"home_code":hc,"away_code":ac,"start":g.get("gameTimeUTC") or g.get("gameDateTimeUTC"),"status":g.get("gameStatus"),"neutral":g.get("isNeutral",False),"arena":g.get("arenaName"),"city":g.get("arenaCity"),"home_score":home.get("score"),"away_score":away.get("score"),"verified":False})
    return out


def match_nba(event_ticker, schedules):
    m=re.search(r"-(\d{2}[A-Z]{3}\d{2})([A-Z]+)$",event_ticker or "",re.I)
    if not m: return None
    date=event_date(event_ticker); pair=m.group(2).upper()
    found=[]
    for g in schedules:
        if g.get("league")!="NBA" or g.get("date")!=date: continue
        a=g.get("away_code",""); h=g.get("home_code","")
        a_codes={a}|{k for k,v in NBA_ALIASES.items() if v==a}
        h_codes={h}|{k for k,v in NBA_ALIASES.items() if v==h}
        if any(pair==x+y for x in a_codes for y in h_codes): found.append(g)
    return found[0] if len(found)==1 else None


def injury_revision(url):
    m=re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2})_(\d{2})(AM|PM)",url or "",re.I)
    if not m: return None
    from zoneinfo import ZoneInfo
    date,hour,minute,period=m.groups(); hour=int(hour)%12+(12 if period.upper()=="PM" else 0)
    return datetime.fromisoformat(f"{date}T{hour:02}:{int(minute):02}:00").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")


def windows_safe(path):
    return (not re.search(r'[<>:"|?*]', path) and not any(ord(c)<32 for c in path) and len(path)<240
            and not any(part.endswith((".", " ")) or part.split('.')[0].upper() in {"CON","PRN","AUX","NUL","COM1","COM2","COM3","COM4","COM5","COM6","COM7","COM8","COM9","LPT1","LPT2","LPT3","LPT4","LPT5","LPT6","LPT7","LPT8","LPT9"} for part in path.split('/')))
