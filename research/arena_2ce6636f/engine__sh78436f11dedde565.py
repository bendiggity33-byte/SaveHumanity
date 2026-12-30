"""Isolated Kalshi DEMO evidence, collection, and gated execution CLI.

No writes to canonical shared data/reports. `snapshot` is offline and reads the
canonical SQLite in read-only mode. `auth-check` performs only GET balance.
`collect` is public/official read-only. `live` authenticates before any order.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from .model__sh78436f11dedde565 import *
except ImportError:
    from model__sh78436f11dedde565 import *

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DOCS = ROOT / "docs" / "arena_2ce6636f"
STATE = HERE / "state__sh78436f11dedde565.sqlite3"
SNAPSHOT = HERE / "snapshot__sh78436f11dedde565.json"
BROWSER = HERE / "browser_evidence__sh78436f11dedde565.json"
READ = ("https://external-api-read.demo.kalshi.co/trade-api/v2", "https://external-api.demo.kalshi.co/trade-api/v2", "https://demo-api.kalshi.co/trade-api/v2")
WRITE = "https://external-api.demo.kalshi.co/trade-api/v2"
WS = ("wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2", "wss://demo-api.kalshi.co/trade-api/ws/v2")
UA = "SaveHumanity-Research/2ce6636f (GitHub bendiggity33-byte/SaveHumanity)"
SERIES = {"KXNBAGAME":"NBA", "KXNBAPTS":"NBA", "KXNBAREB":"NBA", "KXNBAAST":"NBA", "KXNBA3PT":"NBA", "KXNFLGAME":"NFL", "KXNFLPASS":"NFL", "KXNFLRRYDS":"NFL", "KXNFLREC":"NFL", "KXNCAAFGAME":"NCAA Football", "KXNCAAMBGAME":"NCAA Men's Basketball", "KXNCAAWBGAME":"NCAA Women's Basketball", "KXHIGHNY":"Weather", "KXLOWNY":"Weather", "KXBTC":"Crypto", "KXETH":"Crypto", "KXPRES":"Elections/Politics", "KXMENTION":"Mentions", "KXFED":"Economics", "KXCPI":"Economics", "KXGOLD":"Commodities", "KXOIL":"Commodities", "KXSPX":"Finance", "KXCOMPANY":"Companies", "KXTECH":"Tech/Science", "KXCULTURE":"Culture", "KXPERP":"Perps", "KXINVEST":"Invest"}
SPORTS = {"NBA": "basketball/nba", "NFL": "football/nfl", "NCAA Football": "football/college-football", "NCAA Men's Basketball": "basketball/mens-college-basketball", "NCAA Women's Basketball": "basketball/womens-college-basketball"}
OFFICIAL = {"NBA": "https://www.nba.com/games?date={date}", "NFL": "https://www.nfl.com/schedules/{year}/reg16", "NCAA Football": "https://www.ncaa.com/scoreboard/football/fbs/{year}/P/all-conf", "NCAA Men's Basketball": "https://www.ncaa.com/scoreboard/basketball-men/d1/{year}/{month}/{day}/all-conf", "NCAA Women's Basketball": "https://www.ncaa.com/scoreboard/basketball-women/d1/{year}/{month}/{day}/all-conf", "Weather": "https://www.weather.gov/", "Economics": "https://www.federalreserve.gov/newsevents.htm", "Crypto": "https://www.sec.gov/newsroom", "Finance": "https://www.sec.gov/newsroom", "Companies": "https://www.sec.gov/newsroom", "Elections/Politics": "https://www.fec.gov/updates/", "Tech/Science": "https://www.nasa.gov/news/", "Commodities": "https://www.eia.gov/todayinenergy/", "Culture": "https://www.oscars.org/news"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS ledger(seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL, prev_hash TEXT NOT NULL, entry_hash TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY, kind TEXT, url TEXT, retrieved_at TEXT, sha256 TEXT, status TEXT, record_count INTEGER, error TEXT, path TEXT);
CREATE TABLE IF NOT EXISTS markets(ticker TEXT PRIMARY KEY, payload TEXT NOT NULL, retrieved_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ticks(ticker TEXT, ts TEXT, source TEXT, payload TEXT, PRIMARY KEY(ticker,ts,source));
CREATE TABLE IF NOT EXISTS moves(id TEXT PRIMARY KEY, ticker TEXT, ts TEXT, payload TEXT);
CREATE TABLE IF NOT EXISTS signals(id TEXT PRIMARY KEY, payload TEXT NOT NULL, ts TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS orders(client_order_id TEXT PRIMARY KEY, ticker TEXT, status TEXT, payload TEXT NOT NULL, created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS portfolio(ts TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS injuries(id TEXT PRIMARY KEY, revision TEXT, retrieved_at TEXT, sha256 TEXT, url TEXT, path TEXT, payload TEXT);
CREATE TABLE IF NOT EXISTS injury_diffs(id TEXT PRIMARY KEY, old_hash TEXT, new_hash TEXT, retrieved_at TEXT, payload TEXT);
CREATE TABLE IF NOT EXISTS schedules(game_id TEXT PRIMARY KEY, date TEXT, league TEXT, payload TEXT NOT NULL, retrieved_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS finals(game_id TEXT PRIMARY KEY, payload TEXT NOT NULL, verified_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS players(id TEXT PRIMARY KEY, name TEXT, payload TEXT NOT NULL, retrieved_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS resolutions(ticker TEXT PRIMARY KEY, result TEXT, payload TEXT NOT NULL, verified_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS issues(id TEXT PRIMARY KEY, payload TEXT NOT NULL, ts TEXT NOT NULL);
"""


def json_text(value):
    return json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, default=str) + "\n"


def write(path, data):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json_text(data), encoding="utf-8")
    temp.replace(path)


def connect(path=STATE):
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    conn=sqlite3.connect(path); conn.row_factory=sqlite3.Row; conn.executescript(SCHEMA); return conn


def append(conn, kind, payload):
    prev=conn.execute("SELECT entry_hash FROM ledger ORDER BY seq DESC LIMIT 1").fetchone()
    previous=prev[0] if prev else "0"*64
    ts=utcnow(); encoded=json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    entry=digest(f"{previous}|{ts}|{kind}|{encoded}")
    conn.execute("INSERT INTO ledger(ts,kind,payload,prev_hash,entry_hash) VALUES(?,?,?,?,?)", (ts,kind,encoded,previous,entry)); conn.commit(); return entry


def chain(conn):
    previous="0"*64
    for row in conn.execute("SELECT * FROM ledger ORDER BY seq"):
        expected=digest(f"{previous}|{row['ts']}|{row['kind']}|{row['payload']}")
        if row["prev_hash"]!=previous or row["entry_hash"]!=expected: return {"ok":False,"seq":row["seq"]}
        previous=row["entry_hash"]
    return {"ok":True,"head":previous,"count":conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]}


def issue(conn, kind, message, url=None):
    row={"kind":kind,"message":str(message),"url":url}; key=digest(row)
    conn.execute("INSERT OR IGNORE INTO issues(id,payload,ts) VALUES(?,?,?)",(key,json_text(row),utcnow())); conn.commit()


def raw_path(kind, url, body, root=HERE):
    ext=".pdf" if body.startswith(b"%PDF") else ".json" if body.lstrip().startswith((b"{",b"[")) else ".html"
    path=Path(root)/"raw__sh78436f11dedde565"/f"{re.sub('[^a-zA-Z0-9_-]','_',kind)}__sh-{digest(body)}{ext}"
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists(): path.write_bytes(body)
    return path


class ApiError(Exception):
    def __init__(self, message, status=None): super().__init__(message); self.status=status


OFFICIAL_HOSTS={"www.nba.com","official.nba.com","cdn.nba.com","ak-static.cms.nba.com","stats.nba.com","www.nfl.com","static.www.nfl.com","www.ncaa.com","site.api.espn.com","api.weather.gov","www.weather.gov","www.federalreserve.gov","www.sec.gov","www.eia.gov","www.fec.gov","www.nasa.gov","www.oscars.org"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, public_redirect=False): self.public_redirect=public_redirect
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host=urllib.parse.urlsplit(newurl).hostname
        if self.public_redirect and host in OFFICIAL_HOSTS and urllib.parse.urlsplit(newurl).scheme=="https":
            return super().redirect_request(req,fp,code,msg,headers,newurl)
        raise ApiError("redirect refused")


def fetch(url, *, method="GET", headers=None, body=None, timeout=8, public_redirect=False):
    h={"User-Agent":UA,"Accept":"application/json, text/html;q=0.9, application/pdf;q=0.8"}; h.update(headers or {})
    req=urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.build_opener(NoRedirect(public_redirect)).open(req, timeout=timeout) as response:
            body=response.read(20_000_001)
            if len(body)>20_000_000: raise ApiError("response exceeds 20 MB safety cap")
            return response.status, body, dict(response.headers)
    except urllib.error.HTTPError as e:
        data=e.read().decode(errors="replace")[:400]
        raise ApiError(f"HTTP {e.code}: {data}", e.code) from e
    except ApiError: raise
    except Exception as e: raise ApiError(f"network: {e}") from e


def public(url, conn=None, kind="public", timeout=8):
    at=utcnow()
    try:
        status, body, headers=fetch(url,timeout=timeout,public_redirect=True)
        if status>=400: raise ApiError(f"HTTP {status}",status)
        if body.startswith(b"%PDF"):
            payload={"format":"pdf","sha256":digest(body),"bytes":len(body)}
        elif body.lstrip().startswith((b"{",b"[")):
            payload=json.loads(body)
        else: payload=body.decode(errors="replace")
        path=raw_path(kind,url,body) if len(body)<20_000_000 else None
        if conn:
            conn.execute("INSERT OR REPLACE INTO sources VALUES(?,?,?,?,?,?,?,?,?)",(digest(url),kind,url,at,digest(body),"ok",len(payload) if isinstance(payload,(dict,list)) else None,None,str(path.relative_to(ROOT)) if path else None)); conn.commit()
        return payload,{"url":url,"retrieved_at":at,"sha256":digest(body),"status":"ok","path":str(path.relative_to(ROOT)) if path else None,"headers":headers}
    except Exception as e:
        if conn:
            conn.execute("INSERT OR REPLACE INTO sources VALUES(?,?,?,?,?,?,?,?,?)",(digest(url),kind,url,at,None,"error",None,str(e),None)); conn.commit(); issue(conn,kind,str(e),url)
        return None,{"url":url,"retrieved_at":at,"status":"error","error":str(e)}


def key_material():
    raw=os.environ.get("KALSHI_PRIVATE_KEY","").strip().strip('"').strip("'")
    raw=raw.replace("\\r\\n","\n").replace("\\n","\n").replace("\r\n","\n")
    m=re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----",raw,re.S)
    if m:
        body=re.sub(r"[^A-Za-z0-9+/=]","",m.group(2)); lines=[body[i:i+64] for i in range(0,len(body),64)]
        raw=f"-----BEGIN {m.group(1)}-----\n"+'\n'.join(lines)+f"\n-----END {m.group(1)}-----\n"
    elif raw:
        body=re.sub(r"[^A-Za-z0-9+/=]","",raw); lines=[body[i:i+64] for i in range(0,len(body),64)]
        raw="-----BEGIN PRIVATE KEY-----\n"+'\n'.join(lines)+"\n-----END PRIVATE KEY-----\n"
    return raw


class Demo:
    def __init__(self, key_id=None, private=None, timeout=8, transport=fetch):
        self.key_id=key_id; self.private=private; self.timeout=timeout; self.transport=transport; self.signer=None
        if private:
            from cryptography.hazmat.primitives import serialization
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
            k=serialization.load_pem_private_key(private.encode(),password=None)
            if not isinstance(k,Ed25519PrivateKey): raise ApiError("KALSHI_PRIVATE_KEY is not Ed25519; no request sent")
            self.signer=k.sign

    @classmethod
    def from_env(cls, timeout=8):
        key=os.environ.get("KALSHI_KEY_ID","").strip(); private=key_material()
        if not key or not private: return None
        return cls(key,private,timeout)

    def headers(self, method, path, timestamp=None, signed=True):
        out={"Accept":"application/json","Content-Type":"application/json"}
        if not signed or not self.key_id or not self.signer: return out
        ts=str(timestamp if timestamp is not None else int(time.time()*1000)); clean=path.split("?",1)[0]
        if not clean.startswith("/trade-api/"): clean="/trade-api/v2"+clean
        out.update({"KALSHI-ACCESS-KEY":self.key_id,"KALSHI-ACCESS-TIMESTAMP":ts,"KALSHI-ACCESS-SIGNATURE":base64.b64encode(self.signer(f"{ts}{method.upper()}{clean}".encode())).decode()})
        return out

    def request(self, method, path, *, body=None, signed=False):
        if not path.startswith("/") or path.startswith("//") or "://" in path: raise ApiError("invalid demo path")
        method=method.upper(); hosts=READ if method=="GET" else (WRITE,)
        if method!="GET" and not signed: raise ApiError("private POST requires signing")
        if signed and (not self.key_id or not self.signer): raise ApiError("missing demo key")
        data=json.dumps(body,separators=(",",":")).encode() if body is not None else None
        last=None
        for host in hosts:
            for attempt in range(3 if method=="GET" else 1):
                try:
                    status, raw, _=self.transport(host+path,method=method,headers=self.headers(method,path,signed=signed),body=data,timeout=self.timeout)
                    if status>=400: raise ApiError(f"HTTP {status}",status)
                    return json.loads(raw) if raw else {}
                except ApiError as e:
                    last=e
                    if method!="GET" or e.status not in (429,500,502,503,504): break
                    time.sleep(.3*(2**attempt))
            if method!="GET": break
            if isinstance(last,ApiError) and last.status in (400,401,403,404): break
        raise last or ApiError("demo request failed")

    def auth(self):
        data=self.request("GET","/portfolio/balance",signed=True)
        return {"authenticated":True,"balance_usd":numeric(data.get("balance_dollars"),numeric(data.get("balance"))/100 if numeric(data.get("balance")) is not None else None),"portfolio_value_usd":numeric(data.get("portfolio_value_dollars"),numeric(data.get("portfolio_value"))/100 if numeric(data.get("portfolio_value")) is not None else None)}

    def order(self, ticker, side, count, price, client_id, action="buy"):
        if not (0<price<1) or count<1 or side not in ("yes","no") or action not in ("buy","sell"): raise ApiError("invalid order")
        book="bid" if (action,side) in (("buy","yes"),("sell","no")) else "ask"
        return self.request("POST","/portfolio/events/orders",signed=True,body={"ticker":ticker,"side":book,"count":str(count),"price":f"{price if side=='yes' else 1-price:.4f}","time_in_force":"good_till_canceled","self_trade_prevention_type":"taker_at_cross","client_order_id":client_id})


def auth_check(conn, client=None):
    try:
        client=client or Demo.from_env()
        if not client:
            message="KALSHI_KEY_ID and KALSHI_PRIVATE_KEY not available in this environment; no order attempted"
            issue(conn,"kalshi_auth",message); append(conn,"auth_check",{"status":"missing_secrets","authenticated":False,"at":utcnow()})
            return {"status":"missing_secrets","authenticated":False,"error":message}
        data=client.auth(); data.update({"status":"ok","at":utcnow()}); append(conn,"auth_check",{"authenticated":True,"at":data["at"]}); return data
    except Exception as e:
        issue(conn,"kalshi_auth",str(e),READ[0]+"/portfolio/balance")
        return {"status":"error","authenticated":False,"error":str(e),"at":utcnow()}


def collect_markets(conn, client=None, max_pages=2, timeout=8):
    client=client or Demo(timeout=timeout); out={}
    def one(item):
        series,league=item; found=[]; cursor=None; seen=set(); error=None; batches=[]
        for _ in range(max_pages):
            query=urllib.parse.urlencode({"series_ticker":series,"status":"open","limit":100,"mve_filter":"exclude",**({"cursor":cursor} if cursor else {})})
            try:
                data=client.request("GET","/markets?"+query,signed=False); rows=data.get("markets",[])
                batch=digest(data); batches.append((READ[0]+"/markets?"+query,batch,len(rows),utcnow(),data))
                for row in rows:
                    m=normalize_market(row,utcnow(),source_url=READ[0]+"/markets?"+query)
                    if m: m["batch_sha256"]=batch; found.append(m)
                next_cursor=data.get("cursor")
                if not next_cursor or next_cursor in seen: break
                seen.add(next_cursor); cursor=next_cursor
            except Exception as e:
                error=(str(e),READ[0]+"/markets?"+query); break
        return series,found,error,batches
    with ThreadPoolExecutor(max_workers=4) as pool:
        for series,rows,error,batches in pool.map(one,SERIES.items()):
            if error: issue(conn,"kalshi_markets",f"{series}: {error[0]}",error[1])
            for url,batch,n,at,data in batches:
                raw=raw_path("kalshi_batch",url,json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())
                conn.execute("INSERT OR REPLACE INTO sources VALUES(?,?,?,?,?,?,?,?,?)",(digest(url),"kalshi_batch",url,at,batch,"ok",n,None,str(raw.relative_to(ROOT))))
                append(conn,"kalshi_batch",{"url":url,"sha256":batch,"hash_type":"canonical_json","records":n,"at":at})
            for m in rows:
                previous=conn.execute("SELECT payload FROM ticks WHERE ticker=? AND source='kalshi_demo_rest' ORDER BY ts DESC LIMIT 1",(m["ticker"],)).fetchone()
                if previous:
                    jump=detect_jump(json.loads(previous[0]),m)
                    if jump:
                        jump["news_urls"]=news(m["ticker"],m["category"],m.get("title"),m.get("event_date"))
                        conn.execute("INSERT OR IGNORE INTO moves VALUES(?,?,?,?)",(digest(jump),m["ticker"],m["retrieved_at"],json_text(jump)))
                out[m["ticker"]]=m
                conn.execute("INSERT OR REPLACE INTO markets VALUES(?,?,?)",(m["ticker"],json_text(m),m["retrieved_at"]))
                conn.execute("INSERT OR IGNORE INTO ticks VALUES(?,?,?,?)",(m["ticker"],m["retrieved_at"],"kalshi_demo_rest",json_text(m)))
    conn.commit(); return list(out.values())


def nba_stats(conn, timeout=8, date=None):
    out={}; provenance={}; season=nba_season(date)
    for kind,measure in (("traditional","Base"),("opponent","Opponent"),("advanced","Advanced")):
        api="https://stats.nba.com/stats/leaguedashteamstats?"+urllib.parse.urlencode({"LeagueID":"00","Season":season,"SeasonType":"Regular Season","MeasureType":measure,"PerMode":"PerGame"})
        data,prov=public(api,conn,kind="nba_stats_"+kind,timeout=timeout)
        rows=nba_api(data) if isinstance(data,dict) else {}
        if not rows:
            url=f"https://www.nba.com/stats/teams/{kind}?Season={season}"
            data,prov=public(url,conn,kind="nba_stats_"+kind,timeout=timeout)
            rows=nba_html(data,kind) if isinstance(data,str) else {}
        if rows:
            provenance[kind]=prov
            for team,record in rows.items():
                out.setdefault(team,{}).update({k:v for k,v in record.items() if v is not None})
        else: issue(conn,"nba_stats",f"{kind}: no current-season official rows",api)
    return out,provenance


def save_schedule(conn, games, prov):
    for g in games:
        g.update({"source_url":prov["url"],"sha256":prov.get("sha256"),"retrieved_at":prov["retrieved_at"]})
        conn.execute("INSERT OR REPLACE INTO schedules VALUES(?,?,?,?,?)",(g["game_id"],g["date"],g["league"],json_text(g),prov["retrieved_at"]))
    conn.commit()


def nba_official_schedule(conn,date,timeout=8,history_games=0):
    static="https://cdn.nba.com/static/json/staticData/scheduleLeagueV2_1.json"
    data,prov=public(static,conn,kind="nba_full_schedule",timeout=timeout)
    games=nba_schedule(data) if isinstance(data,dict) else []
    if games: save_schedule(conn,games,prov)
    daily="https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json"
    today,tp=public(daily,conn,kind="nba_scoreboard",timeout=timeout)
    today_games=nba_schedule(today) if isinstance(today,dict) else []
    today_games=[g for g in today_games if g.get("date")==date]
    if today_games: save_schedule(conn,today_games,tp)
    if isinstance(today,dict):
        for game in today.get("scoreboard",{}).get("games",[]):
            if str(game.get("gameStatus"))=="3" and game.get("gameId"):
                gid=str(game["gameId"]); box=f"https://cdn.nba.com/static/json/liveData/boxscore/boxscore_{gid}.json"
                body,bp=public(box,conn,kind="nba_final",timeout=timeout)
                if isinstance(body,dict): save_finals(conn,body,bp)
    historical=[]
    if history_games>0 and games:
        historical=[g for g in games if g.get("date")<=date and str(g.get("status"))=="3" and g.get("neutral") is not True]
        historical.sort(key=lambda g:(g.get("date",""),g.get("start") or ""),reverse=True)
        historical=historical[:history_games]
        historical=[g for g in historical if not conn.execute("SELECT 1 FROM finals WHERE game_id=?",(g["game_id"],)).fetchone()]
        def fetch_final(g):
            gid=g["game_id"]
            box=f"https://cdn.nba.com/static/json/liveData/boxscore/boxscore_{gid}.json"
            return public(box,None,kind="nba_final",timeout=timeout)
        with ThreadPoolExecutor(max_workers=6) as pool:
            for (g,result) in zip(historical,pool.map(fetch_final,historical)):
                if not result: continue
                body,bp=result
                if isinstance(body,dict): save_finals(conn,body,bp)
                elif bp.get("error"): issue(conn,"nba_final",bp["error"],bp["url"])
    return {"url":static,"status":prov["status"],"retrieved_at":prov["retrieved_at"],"games":len(games),"today_games":len(today_games),"history_requested":len(historical),"sha256":prov.get("sha256"),"error":prov.get("error")}


def save_finals(conn,body,prov):
    for final in nba_finals(body):
        final.update({"source_url":prov["url"],"retrieved_at":prov["retrieved_at"],"sha256":prov.get("sha256")})
        conn.execute("INSERT OR REPLACE INTO finals VALUES(?,?,?)",(final["game_id"],json_text(final),utcnow()))
    conn.commit()


def pdf_text(path):
    if not path or not Path(path).exists(): return None
    try:
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    except Exception: return None


def injury_history(conn,date,timeout=8):
    injury=f"https://official.nba.com/nba-injury-report-{nba_season(date)}-season/"
    data,prov=public(injury,conn,kind="injury_index",timeout=timeout)
    if not isinstance(data,str): return {"url":injury,"status":prov["status"],"error":prov.get("error")}
    from html import unescape
    links=re.findall(r'https://ak-static\.cms\.nba\.com/[^"\s<>]+\.pdf',unescape(data))
    today=[u for u in links if date in u and injury_revision(u) and stamp(injury_revision(u))<=stamp(utcnow())]
    if not today: return {"url":injury,"status":"no_revision_for_date","retrieved_at":prov["retrieved_at"]}
    latest=max(today,key=lambda u:stamp(injury_revision(u))); revision=injury_revision(latest)
    body,ip=public(latest,conn,kind="injury_pdf",timeout=timeout)
    if not ip.get("sha256"): return {"url":latest,"revision_time":revision,"status":ip["status"],"error":ip.get("error")}
    path=ROOT/ip["path"] if ip.get("path") else None
    text=pdf_text(path); previous=conn.execute("SELECT * FROM injuries WHERE revision IS NOT NULL AND revision<? ORDER BY revision DESC LIMIT 1",(revision,)).fetchone()
    result={"url":latest,"retrieved_at":ip["retrieved_at"],"sha256":ip["sha256"],"revision_time":revision,"text_extracted":bool(text),"path":ip.get("path")}
    if previous and previous["sha256"]!=ip["sha256"]:
        old=json.loads(previous["payload"]); old_text=old.get("text")
        diff=None
        if old_text and text:
            import difflib
            diff=list(difflib.unified_diff(old_text.splitlines(),text.splitlines(),fromfile=previous["revision"],tofile=revision,lineterm=""))
        diff_id=digest({"old":previous["sha256"],"new":ip["sha256"]})
        conn.execute("INSERT OR IGNORE INTO injury_diffs VALUES(?,?,?,?,?)",(diff_id,previous["sha256"],ip["sha256"],utcnow(),json_text({"old_revision":previous["revision"],"new_revision":revision,"diff":diff,"hash_changed":True})))
        result["diff_id"]=diff_id
    if text: result["text"]=text
    conn.execute("INSERT OR REPLACE INTO injuries VALUES(?,?,?,?,?,?,?)",(ip["sha256"],revision,ip["retrieved_at"],ip["sha256"],latest,ip.get("path"),json_text(result))); conn.commit()
    if text: result.pop("text")
    return result


def official_feeds(conn, date, timeout=8, history_games=0):
    year,month,day=date.split("-"); output={}
    for league,url in OFFICIAL.items():
        if league not in SPORTS: continue
        url=url.format(date=date,year=year,month=month,day=day)
        data,prov=public(url,conn,kind="official_schedule_"+league,timeout=timeout)
        output[league]={"url":url,"status":prov["status"],"retrieved_at":prov["retrieved_at"],"error":prov.get("error"),"sha256":prov.get("sha256")}
    for league,path in SPORTS.items():
        url=f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={date.replace('-','')}&limit=200"
        data,prov=public(url,conn,kind="secondary_schedule_"+league,timeout=timeout)
        if isinstance(data,dict): output[league]["secondary_events"]=len(data.get("events",[])); output[league]["secondary_url"]=url
    output["injury"]=injury_history(conn,date,timeout=timeout)
    output["nba_schedule"]=nba_official_schedule(conn,date,timeout=timeout,history_games=history_games)
    return output


PLAYER_IDS={"Devin Booker":"1626164","Pascal Siakam":"1627783","Keyonte George":"1641718","Cooper Flagg":"1642843","Naz Reid":"1629675","Grant Williams":"1629684"}


def player_feeds(conn,markets,timeout=8,date=None):
    season=nba_season(date)
    names={name for name in PLAYER_IDS if any(name.casefold() in (m.get("title") or "").casefold() for m in markets)}
    if not names: names=set(PLAYER_IDS)
    def one(name):
        pid=PLAYER_IDS[name]; base=f"https://www.nba.com/stats/player/{pid}"; box=base+f"/boxscores-traditional?Season={season}"
        career_html,cp=public(base,None,kind="nba_player_career",timeout=timeout); logs_html,lp=public(box,None,kind="nba_player_logs",timeout=timeout)
        career=nba_player_career(career_html) if isinstance(career_html,str) else []; logs=nba_player_logs(logs_html) if isinstance(logs_html,str) else []
        return name,pid,career,logs,cp,lp
    out={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,pid,career,logs,cp,lp in pool.map(one,sorted(names)):
            for prov,kind in ((cp,"nba_player_career"),(lp,"nba_player_logs")):
                conn.execute("INSERT OR REPLACE INTO sources VALUES(?,?,?,?,?,?,?,?,?)",(digest(prov["url"]),kind,prov["url"],prov["retrieved_at"],prov.get("sha256"),prov["status"],None,prov.get("error"),prov.get("path")))
                if prov.get("error"): issue(conn,kind,prov["error"],prov["url"])
            rows=[m for m in markets if name.casefold() in (m.get("title") or "").casefold()]
            lines={}
            for m in rows:
                match=re.search(r'(\d+)\+\s+points',m.get("title") or "",re.I)
                if not match: continue
                line=int(match.group(1)); eligible=[r for r in logs if not m.get("event_date") or r.get("date","9999")<m["event_date"]]
                form=prop_form(eligible,line)
                if form: lines[str(line)]={"ticker":m["ticker"],"form":form,"source_url":m.get("source_url")}
            payload={"name":name,"player_id":pid,"career":career,"logs":logs,"lines":lines,"career_source":cp,"logs_source":lp,"retrieved_at":utcnow()}
            out[name]=payload
            conn.execute("INSERT OR REPLACE INTO players VALUES(?,?,?,?)",(pid,name,json_text(payload),utcnow()))
    conn.commit(); return out


def collect_weather(conn, timeout=8):
    url="https://api.weather.gov/points/40.78,-73.97"; data,prov=public(url,conn,kind="weather_point",timeout=timeout)
    if isinstance(data,dict) and data.get("properties",{}).get("forecast"):
        forecast=data["properties"]["forecast"]; f,fp=public(forecast,conn,kind="weather_forecast",timeout=timeout)
        if isinstance(f,dict):
            props=f.get("properties",{}); periods=props.get("periods",[])
            return {"url":forecast,"retrieved_at":fp["retrieved_at"],"sha256":fp.get("sha256"),"status":fp["status"],"updated":props.get("updateTime") or props.get("updated"),"generated_at":props.get("generatedAt"),"periods":[{"name":p.get("name"),"start":p.get("startTime"),"end":p.get("endTime"),"temperature":p.get("temperature"),"unit":p.get("temperatureUnit"),"daytime":p.get("isDaytime"),"forecast":p.get("shortForecast")} for p in periods]}
    return {"url":url,"status":prov["status"],"error":prov.get("error")}


def ws_record(conn, client, tickers, seconds=20):
    if not client or not tickers or seconds<=0: return {"status":"skipped","reason":"no authenticated client, tickers or duration"}
    try:
        import websockets
    except ImportError: return {"status":"unavailable","reason":"websockets not installed"}
    async def run():
        last=None
        for url in WS:
            try:
                async with websockets.connect(url,additional_headers=client.headers("GET","/trade-api/ws/v2"),open_timeout=8) as ws:
                    await ws.send(json.dumps({"id":1,"cmd":"subscribe","params":{"channels":["ticker","market_lifecycle_v2"],"market_tickers":tickers[:20]}}))
                    count=0; end=time.monotonic()+seconds
                    while time.monotonic()<end:
                        try: message=json.loads(await asyncio.wait_for(ws.recv(),timeout=max(.1,end-time.monotonic())))
                        except asyncio.TimeoutError: break
                        m=message.get("msg") or {}; ticker=m.get("market_ticker")
                        if not ticker: continue
                        if message.get("type")=="ticker":
                            row=normalize_market({**m,"ticker":ticker},utcnow(),source="kalshi_demo_ws",source_url=url)
                            if row:
                                conn.execute("INSERT OR IGNORE INTO ticks VALUES(?,?,?,?)",(ticker,row["retrieved_at"],"kalshi_demo_ws",json_text(row))); conn.commit(); count+=1
                        if message.get("type")=="market_lifecycle_v2" and m.get("result") in ("yes","no"):
                            conn.execute("INSERT OR REPLACE INTO resolutions VALUES(?,?,?,?)",(ticker,m["result"],json_text(m),utcnow())); conn.commit()
                    return {"status":"ok","url":url,"ticks":count}
            except Exception as e: last=e
        return {"status":"error","error":str(last)}
    return asyncio.run(run())


def reconcile(conn, client, local_only=False):
    if not client: return {"status":"not_checked"}
    try:
        def pages(path,key):
            rows=[]; cursor=None; seen=set(); truncated=False
            for _ in range(3):
                query=path+"?limit=100"+("&cursor="+urllib.parse.quote(cursor) if cursor else "")
                data=client.request("GET",query,signed=True); rows.extend(data.get(key,[])); next_cursor=data.get("cursor")
                if not next_cursor: break
                if next_cursor in seen: raise ApiError("repeated reconciliation cursor")
                seen.add(next_cursor); cursor=next_cursor
                if len(seen)>=3: truncated=True
            return rows,truncated
        orders,orders_truncated=pages("/portfolio/orders","orders"); fills,fills_truncated=pages("/portfolio/fills","fills")
        own=[]
        for order in orders:
            coid=order.get("client_order_id")
            if coid and coid.startswith("sh2ce6636f-"):
                row=conn.execute("SELECT * FROM orders WHERE client_order_id=?",(coid,)).fetchone()
                payload=json.loads(row["payload"]) if row else {"client_order_id":coid,"ticker":order.get("ticker"),"status":"imported"}
                payload.update({"exchange_order":order,"exchange_verified":bool(order.get("order_id")),"status":order.get("status","unknown")})
                if row: conn.execute("UPDATE orders SET status=?,payload=?,updated_at=? WHERE client_order_id=?",(payload["status"],json_text(payload),utcnow(),coid))
                else: conn.execute("INSERT INTO orders VALUES(?,?,?,?,?,?)",(coid,order.get("ticker"),payload["status"],json_text(payload),utcnow(),utcnow()))
                own.append(coid)
        own_ids={coid for coid in own}
        for row in conn.execute("SELECT * FROM orders"):
            obj=json.loads(row["payload"]); oid=(obj.get("exchange_order") or {}).get("order_id") or obj.get("exchange_order_id")
            if not oid: continue
            matched=[f for f in fills if f.get("order_id")==oid]
            if matched:
                obj["fills"]=matched; obj["filled_quantity"]=sum(numeric(f.get("count_fp"),numeric(f.get("count"),0)) or 0 for f in matched); obj["fill_verified"]=obj["filled_quantity"]>0
                conn.execute("UPDATE orders SET payload=?,updated_at=? WHERE client_order_id=?",(json_text(obj),utcnow(),row["client_order_id"]))
        conn.commit(); return {"status":"incomplete" if orders_truncated or fills_truncated else "ok","orders":len(orders),"fills":len(fills),"orders_truncated":orders_truncated,"fills_truncated":fills_truncated,"session_orders":len(own_ids),"session_verified_fills":sum(len(json.loads(r[0]).get("fills",[])) for r in conn.execute("SELECT payload FROM orders") if json.loads(r[0]).get("fill_verified"))}
    except Exception as e:
        issue(conn,"kalshi_reconcile",str(e),READ[0]+"/portfolio/orders"); return {"status":"error","error":str(e)}


def place(conn, client, signal, max_orders=10):
    if not signal.get("allowed") or not client or signal.get("strategy")!=STRATEGY: return None
    schedule=signal.get("schedule") or {}; start=schedule.get("start")
    if not start or stamp(start) is None or stamp(start)<=stamp(utcnow()) or str(schedule.get("status"))!="1": return None
    existing=conn.execute("SELECT COUNT(*) FROM orders WHERE status!='rejected'").fetchone()[0]
    if existing>=max_orders: return None
    coid=order_id(STRATEGY,signal["ticker"],"yes",signal.get("event_date"))
    if conn.execute("SELECT 1 FROM orders WHERE client_order_id=?",(coid,)).fetchone(): return None
    count=contracts(signal["units"],signal["unit_usd"],signal["price"])
    if count<1: return None
    intent={"client_order_id":coid,"ticker":signal["ticker"],"side":"yes","count":count,"price":signal["price"],"signal":signal}
    append(conn,"order_intent",intent)
    conn.execute("INSERT INTO orders VALUES(?,?,?,?,?,?)",(coid,signal["ticker"],"intent",json_text(intent),utcnow(),utcnow())); conn.commit()
    try:
        response=client.order(signal["ticker"],"yes",count,signal["price"],coid)
        order=response.get("order",response); intent["exchange_response"]=order; intent["exchange_order"]=order; intent["exchange_order_id"]=order.get("order_id"); intent["exchange_verified"]=bool(order.get("order_id")); intent["status"]=order.get("status","acknowledged")
        conn.execute("UPDATE orders SET status=?,payload=?,updated_at=? WHERE client_order_id=?",(intent["status"],json_text(intent),utcnow(),coid)); conn.commit(); append(conn,"demo_order",intent); return intent
    except Exception as e:
        intent.update({"status":"unknown","error":str(e),"exchange_verified":False})
        conn.execute("UPDATE orders SET status=?,payload=?,updated_at=? WHERE client_order_id=?",("unknown",json_text(intent),utcnow(),coid)); conn.commit(); append(conn,"order_error",intent); return intent


def settle(conn,markets):
    finals=[json.loads(r[0]) for r in conn.execute("SELECT payload FROM finals")]
    for row in conn.execute("SELECT * FROM orders"):
        obj=json.loads(row["payload"]); ticker=row["ticker"]
        event=ticker.rsplit("-",1)[0]; match=match_nba(event,finals)
        if not match: continue
        if not match.get("verified") or obj.get("settlement_verified") or obj.get("exit_for") or not ticker.startswith("KXNBAGAME-"): continue
        winner=match.get("home_code") if match["home_score"]>match["away_score"] else match.get("away_code") if match["away_score"]>match["home_score"] else None
        suffix=ticker.split("-")[-1]; home=match.get("home_code"); away=match.get("away_code")
        aliases={winner}|{k for k,v in NBA_ALIASES.items() if v==winner} if winner else set()
        known={home,away}|{k for k,v in NBA_ALIASES.items() if v in (home,away)}
        if suffix not in known: continue
        market=next((m for m in markets if m["ticker"]==ticker),None); outcome="yes" if suffix in aliases else "no" if winner else "unresolved"; market_result=market.get("result") if market else None
        obj.update({"official_final":match,"outcome":outcome,"market_result":market_result,"market_result_conflict":bool(market_result and outcome!="unresolved" and market_result!=outcome),"settlement_verified":bool(winner)})
        conn.execute("UPDATE orders SET payload=?,updated_at=? WHERE client_order_id=?",(json_text(obj),utcnow(),row["client_order_id"]))
        append(conn,"settlement",{"ticker":ticker,"official_final":match["game_id"],"outcome":obj["outcome"],"market_result":obj["market_result"]})
    conn.commit()


def manage_exits(conn,client,markets,signals):
    out=[]; by_ticker={m["ticker"]:m for m in markets}; by_signal={s["ticker"]:s for s in signals}
    for row in conn.execute("SELECT * FROM orders"):
        obj=json.loads(row["payload"]); ticker=row["ticker"]
        if not obj.get("fill_verified") or not obj.get("signal") or obj.get("settlement_verified") or obj.get("exit_id") or obj.get("exit_for"): continue
        filled=sum(numeric(f.get("count_fp"),numeric(f.get("count"),0)) or 0 for f in obj.get("fills",[])); count=int(filled) if filled>0 else 0
        if count<1: continue
        market=by_ticker.get(ticker); signal=by_signal.get(ticker,{}); bid=market.get("yes_bid") if market else None
        if not market or not market.get("two_sided"): bid=None
        model=signal.get("model") or {}; entry=obj.get("price"); d=exit_decision(entry,bid,model.get("blend"))
        if d["action"]=="EXIT" and client and obj.get("exchange_order_id") and bid and bid>0:
            coid=order_id(STRATEGY+"-EXIT",ticker,"yes",obj.get("signal",{}).get("event_date"))
            if conn.execute("SELECT 1 FROM orders WHERE client_order_id=?",(coid,)).fetchone(): continue
            exit_intent={"client_order_id":coid,"ticker":ticker,"side":"yes","count":count,"price":bid,"exit_for":row["client_order_id"],"status":"intent"}
            conn.execute("INSERT INTO orders VALUES(?,?,?,?,?,?)",(coid,ticker,"intent",json_text(exit_intent),utcnow(),utcnow())); conn.commit(); append(conn,"exit_intent",exit_intent)
            try:
                response=client.order(ticker,"yes",count,bid,coid,action="sell")
                d.update({"exchange_response":response,"exchange_verified":bool((response.get("order",response)).get("order_id"))})
                obj["exit_id"]=coid; exit_intent.update({"exchange_response":response,"exchange_order":response.get("order",response),"exchange_order_id":response.get("order",response).get("order_id"),"status":response.get("order",response).get("status","acknowledged")})
                conn.execute("UPDATE orders SET status=?,payload=?,updated_at=? WHERE client_order_id=?",(exit_intent["status"],json_text(exit_intent),utcnow(),coid)); conn.commit(); append(conn,"demo_exit",exit_intent)
            except Exception as e:
                d.update({"error":str(e),"action":"EXIT_FAILED"}); exit_intent.update({"status":"unknown","error":str(e)}); obj["exit_id"]=coid
                conn.execute("UPDATE orders SET status=?,payload=?,updated_at=? WHERE client_order_id=?",("unknown",json_text(exit_intent),utcnow(),coid)); conn.commit(); append(conn,"exit_error",exit_intent)
        obj["last_exit_decision"]=d
        conn.execute("UPDATE orders SET payload=?,updated_at=? WHERE client_order_id=?",(json_text(obj),utcnow(),row["client_order_id"]))
        append(conn,"exit_decision",{"ticker":ticker,**d}); out.append({"ticker":ticker,**d})
    conn.commit(); return out


def stat_for(stats,name,code=None):
    if not stats: return None
    if name in stats: return stats[name]
    if code and NBA_CODES.get(code) in stats: return stats[NBA_CODES[code]]
    aliases={"Los Angeles Clippers":"LA Clippers","LA Clippers":"Los Angeles Clippers","New Orleans Pelicans":"New Orleans Pelicans"}
    if name in aliases and aliases[name] in stats: return stats[aliases[name]]
    return next((v for k,v in stats.items() if k.casefold()==(name or "").casefold()),None)


def age_hours(at):
    if not at or stamp(at) is None: return None
    return max(0,(stamp(utcnow())-stamp(at))/3600)


def rest_travel(schedules,game):
    if not game or not game.get("start"): return {}
    now=stamp(game["start"]); out={}
    for role in ("home","away"):
        code=game.get(role+"_code")
        prior=[g for g in schedules if g.get("start") and stamp(g["start"]) is not None and stamp(g["start"])<now and code in (g.get("home_code"),g.get("away_code"))]
        if not prior: out[role]={"rest_hours":None,"travel":None}; continue
        prev=max(prior,key=lambda g:stamp(g["start"])); rest=(now-stamp(prev["start"]))/3600
        out[role]={"rest_hours":round(rest,2),"back_to_back":rest<36,"travel":None if not prev.get("city") or not game.get("city") else ("location_change" if prev["city"]!=game["city"] else "same_city"),"previous_city":prev.get("city"),"current_city":game.get("city"),"previous_game_id":prev.get("game_id")}
    return out


def evaluate(conn, markets, stats, feeds, auth, date, stats_provenance=None, reconciled=False):
    finals=[json.loads(r[0]) for r in conn.execute("SELECT payload FROM finals")]
    schedules=[json.loads(r[0]) for r in conn.execute("SELECT payload FROM schedules")]
    hca=home_rate(finals); stats_provenance=stats_provenance or {}
    for m in markets:
        if m["market_kind"]!="full_game": continue
        if m["category"]!="NBA":
            metrics={"ticker":m["ticker"],"event_date":m["event_date"],"price":m.get("yes_ask"),"category":m["category"],"allowed":False,"decision":"OBSERVE","reason":"Independent official model not preregistered for this league; no order.","strategy":STRATEGY,"gates":[],"model":None}
            sid=digest({"ticker":m["ticker"],"at":m["retrieved_at"],"strategy":STRATEGY})
            conn.execute("INSERT OR REPLACE INTO signals VALUES(?,?,?)",(sid,json_text(metrics),utcnow())); append(conn,"signal",metrics); conn.commit(); yield metrics; continue
        game=match_nba(m["event_ticker"],schedules)
        home=stat_for(stats,game.get("home"),game.get("home_code")) if game else None
        away=stat_for(stats,game.get("away"),game.get("away_code")) if game else None
        p=independent(home,away,"NBA",hca)
        if p and game and m["ticker"].split("-")[-1] in {game.get("away_code"),*(k for k,v in NBA_ALIASES.items() if v==game.get("away_code"))}:
            p={**p,"estimator_a":1-p["estimator_a"],"estimator_b":1-p["estimator_b"],"blend":1-p["blend"],"side":"away"}
        elif p: p={**p,"side":"home"}
        injury=feeds.get("injury",{}); injury_age=age_hours(injury.get("revision_time")); injury_known=bool(injury.get("sha256") and injury.get("text_extracted"))
        schedule_age=age_hours(game.get("retrieved_at")) if game else None
        stat_ages=[age_hours(stats_provenance.get(k,{}).get("retrieved_at")) for k in ("traditional","opponent","advanced")]
        stats_age=max(stat_ages) if stat_ages and all(x is not None for x in stat_ages) else None
        balance=numeric(auth.get("balance_usd"),0); unit=balance*.01
        prior_units=0; prior_event=0
        for row in conn.execute("SELECT ticker,payload,status,created_at FROM orders"):
            obj=json.loads(row["payload"]); s=obj.get("signal",{}); cost=(obj.get("count",0) or 0)*(obj.get("price",0) or 0)
            if row["status"] not in ("rejected","canceled","cancelled","expired") and (row["created_at"] or "")[:10]==date:
                if not obj.get("exit_for"): prior_units+=s.get("units",0) or 0
                if not obj.get("settlement_verified") and not obj.get("exit_for") and row["ticker"].rsplit("-",1)[0]==m["event_ticker"]: prior_event+=cost
        duplicate=bool(conn.execute("SELECT 1 FROM orders WHERE client_order_id=?",(order_id(STRATEGY,m["ticker"],"yes",m.get("event_date")),)).fetchone())
        ctx={"model":p,"market":m,"league":"NBA","bankroll":balance,"age_hours":{"market":age_hours(m.get("retrieved_at")),"schedule":schedule_age,"stats":stats_age,"injuries":injury_age},"official_schedule":bool(game and game.get("sha256")),"official_stats":bool(home and away and len(stats_provenance)>=3),"market_provenance":bool(m.get("source")=="kalshi_demo" and m.get("batch_sha256")),"hca_pinned":hca is not None,"injury_known":injury_known,"demo_only":True,"authenticated":auth.get("authenticated",False),"reconciled":reconciled,"pregame":bool(game and stamp(game.get("start")) is not None and stamp(game["start"])>stamp(utcnow()) and str(game.get("status"))=="1"),"duplicate":duplicate,"daily_units":prior_units,"exposure_after":(prior_event+unit)/balance if balance>0 else 1}
        gs,metrics=decision(ctx); metrics.update({"ticker":m["ticker"],"event_date":m["event_date"],"category":m["category"],"price":m.get("yes_ask"),"model":p,"gates":gs,"strategy":STRATEGY,"schedule":game,"rest_travel":rest_travel(schedules,game),"injury_revision":injury.get("revision_time"),"hca_rate":hca,"hca_sample":len(finals),"market_source":m.get("source_url")})
        if not game: metrics["reason"]+="; exact official NBA home/away mapping unavailable"
        if hca is None: metrics["reason"]+="; fewer than 30 verified official final samples for HCA"
        if not home or not away: metrics["reason"]+="; missing official team statistics"
        if not injury_known: metrics["reason"]+="; official injury PDF not parsed; not assumed clear"
        if not reconciled: metrics["reason"]+="; remote order/fill reconciliation unavailable"
        sid=digest({"ticker":m["ticker"],"at":m["retrieved_at"],"strategy":STRATEGY})
        conn.execute("INSERT OR REPLACE INTO signals VALUES(?,?,?)",(sid,json_text(metrics),utcnow())); append(conn,"signal",metrics); conn.commit()
        yield metrics


def news(ticker, category_name, title="", date=None):
    date=date or event_date(ticker) or datetime.now(timezone.utc).date().isoformat(); year,month,day=date.split("-")
    official=OFFICIAL.get(category_name,"https://news.google.com/").format(date=date,year=year,month=month,day=day)
    query=urllib.parse.quote_plus(title or ticker.replace("-"," "))
    return [official,"https://news.google.com/search?q="+query]


def canonical_snapshot(root=ROOT, date=None):
    date=date or datetime.now(timezone.utc).date().isoformat(); db=Path(root)/"data"/"savehumanity.db"
    if not db.exists(): return {"error":"canonical database absent"}
    conn=sqlite3.connect(f"file:{db}?mode=ro",uri=True); conn.row_factory=sqlite3.Row; conn.execute("PRAGMA query_only=ON")
    def rows(sql,args=()): return [dict(r) for r in conn.execute(sql,args).fetchall()]
    def gates_for(sid): return rows("SELECT gate_name AS name,passed,value,detail FROM validation_gates WHERE signal_id=? ORDER BY gate_name",(sid,))
    trades=rows("SELECT t.*,s.model_prob,s.market_prob,s.ev_per_contract,s.decision_reason FROM trades t LEFT JOIN signals s ON s.id=t.signal_id ORDER BY t.id")
    for t in trades:
        t["gates"]=gates_for(t["signal_id"]); t["passed_gates"]=sum(bool(g["passed"]) for g in t["gates"]); t["gate_count"]=len(t["gates"])
        t["placed_iso"]=iso(t.get("placed_at")); t["settled_iso"]=iso(t.get("settled_at")); t["source_url"]="https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/2ce6636f-savehumanity/data/savehumanity.db"
        t["exchange_verification"]="not_checked_in_this_session"; t["fill_verification"]="not_checked_in_this_session"; t["recorded_roi"]=(t["pnl_usd"]/(t["contracts"]*t["price_usd"])) if t.get("pnl_usd") is not None and t.get("contracts") and t.get("price_usd") else None
        t["outcome"] = t.get("outcome") or None
    signals=rows("SELECT * FROM signals ORDER BY ts DESC LIMIT 180")
    for s in signals:
        s["gates"]=gates_for(s["id"]); s["passed_gates"]=sum(bool(g["passed"]) for g in s["gates"]); s["gate_count"]=len(s["gates"]); s["at"]=iso(s.get("ts"))
    pattern="%"+date[2:4]+datetime.strptime(date,"%Y-%m-%d").strftime("%b").upper()+date[8:10]+"%"
    markets=rows("SELECT * FROM markets WHERE source='kalshi_demo' AND ticker LIKE ? ORDER BY CASE WHEN market_kind='moneyline' THEN 0 ELSE 1 END,ticker",(pattern,))
    markets += [r for r in rows("SELECT * FROM markets WHERE ticker IN (SELECT ticker FROM trades) AND source='kalshi_demo'") if r["ticker"] not in {m["ticker"] for m in markets}]
    normalized=[]
    for m in markets:
        at=iso(m.get("retrieved_at")); n=normalize_market(m,at,"canonical_checked_in_kalshi_demo_snapshot",f"https://external-api.demo.kalshi.co/trade-api/v2/markets/{m['ticker']}")
        if n:
            if m.get("market_kind") == "moneyline": n["market_kind"]="full_game"
            if m.get("market_kind") == "prop": n["market_kind"]="player_prop"
            if m.get("league") and n["category"]=="Other": n["category"]=m["league"]
            normalized.append(n)
    moves=rows("SELECT * FROM price_moves WHERE ABS(move_usd)>=0.10 ORDER BY ts DESC LIMIT 50")
    for m in moves:
        m["at"]=iso(m.get("ts")); m["news_urls"]=news(m["ticker"],category(m["ticker"]),m["ticker"],date); m["causation"]="unverified; official context and search only"; m["boundary_quote"]=(m.get("from_price") in (0,1) or m.get("to_price") in (0,1,.995,.005))
    portfolio=rows("SELECT * FROM portfolio_snapshots ORDER BY ts DESC LIMIT 8")
    for p in portfolio: p["at"]=iso(p.get("ts")); p["verification"]="canonical local snapshot; balance may be configured baseline"
    ingestions=rows("SELECT source,kind,MAX(retrieved_at) AS ts,COUNT(*) AS n FROM ingestions GROUP BY source,kind ORDER BY ts DESC")
    for i in ingestions: i["at"]=iso(i.get("ts"))
    ticks=conn.execute("SELECT COUNT(*) n,COUNT(DISTINCT ticker) tickers,MIN(ts) first,MAX(ts) last FROM price_ticks WHERE source='kalshi_demo'").fetchone()
    canonical={"source":"checked_in_canonical_sqlite_read_only","db_sha256":hashlib.sha256(db.read_bytes()).hexdigest(),"date":date,"trades":trades,"signals":signals,"markets":normalized,"moves":moves,"portfolio":portfolio,"ingestions":ingestions,"ticks":{"count":ticks["n"],"tickers":ticks["tickers"],"first":iso(ticks["first"]),"last":iso(ticks["last"])}}
    conn.close(); return canonical


def browser_snapshot():
    if not BROWSER.exists(): return {}
    raw=json.loads(BROWSER.read_text()); at=raw["retrieval_window_utc"][-1]
    for m in raw.get("markets",[]):
        m.update(normalize_market(m,at,"browser_verified_kalshi_demo",m.get("source_url")))
        m["capture_precision"]="window_end_used_as_retrieval_marker_not_exact_quote_timestamp"
    return raw


def build_snapshot(root=ROOT,date=None):
    data=canonical_snapshot(root,date); browser=browser_snapshot(); date=date or data.get("date") or datetime.now(timezone.utc).date().isoformat()
    markets={m["ticker"]:m for m in data.get("markets",[])}
    for m in browser.get("markets",[]): markets[m["ticker"]]=m
    data["markets"]=sorted(markets.values(),key=lambda m:(m.get("market_kind")!="full_game",m.get("category",""),m.get("ticker","")))
    data["browser"]=browser; data["generated_at"]=utcnow(); data["session"]="arena/2ce6636f-savehumanity"; data["date"]=date
    data["summary"]={"canonical_trade_records":len(data.get("trades",[])),"canonical_closed_local":sum(t.get("status") in ("closed","settled") for t in data.get("trades",[])),"canonical_recorded_pnl":sum(t.get("pnl_usd") or 0 for t in data.get("trades",[])),"market_rows":len(data["markets"]),"full_game":sum(m.get("market_kind")=="full_game" for m in data["markets"]),"player_props":sum(m.get("market_kind")=="player_prop" for m in data["markets"]),"session_orders":0,"session_verified_fills":0}
    data["limitations"]=["Sandbox shell TLS to public non-GitHub hosts failed; the browser fetch tool verified selected public official/demo URLs. GitHub Actions uses its own network and secrets.","KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are absent from this sandbox; private account authentication and fills were not independently reverified here.","Canonical prior order IDs are local repository evidence only; an order acknowledgment is not a fill, and local P&L is not independently reconciled.","GitHub connector is unsupported; gh CLI works. GitHub Projects v2 returned no projects; Issues #25/#104 are the coordination fallback.","Canonical GitHub Actions run 51982389969: auth and cycle steps succeeded; artifact commit/push failed. This isolated workflow uploads artifacts without writing shared outputs.","Root file_registry.json was already stale in the base checkout: the baseline test failed before this session changed files. The registry is owned/shared; this isolated scope does not overwrite it."]
    return data


def main(argv=None):
    p=argparse.ArgumentParser(); p.add_argument("--mode",choices=("snapshot","auth-check","collect","live"),default="snapshot"); p.add_argument("--date",default=datetime.now(timezone.utc).date().isoformat()); p.add_argument("--state",type=Path,default=STATE); p.add_argument("--output",type=Path,default=SNAPSHOT); p.add_argument("--max-pages",type=int,default=2); p.add_argument("--timeout",type=float,default=8); p.add_argument("--ws-seconds",type=int,default=0); p.add_argument("--max-orders",type=int,default=10); p.add_argument("--history-games",type=int,default=35); p.add_argument("--skip-players",action="store_true"); args=p.parse_args(argv)
    conn=connect(args.state)
    if args.mode=="snapshot":
        data=build_snapshot(date=args.date); data["session_ledger"]=chain(conn); data["session_orders"]=sum(1 for _ in conn.execute("SELECT 1 FROM orders WHERE client_order_id LIKE 'sh2ce6636f-%'")); data["session_verified_fills"]=sum(len(json.loads(r[0]).get("fills",[])) for r in conn.execute("SELECT payload FROM orders") if json.loads(r[0]).get("fill_verified")); data["summary"].update({"session_orders":data["session_orders"],"session_verified_fills":data["session_verified_fills"]})
        auth_row=conn.execute("SELECT payload FROM ledger WHERE kind='auth_check' ORDER BY seq DESC LIMIT 1").fetchone(); issue_counts={row[0]:row[1] for row in conn.execute("SELECT json_extract(payload,'$.kind'),COUNT(*) FROM issues GROUP BY 1 ORDER BY 1")}; source_counts={row[0]:row[1] for row in conn.execute("SELECT status,COUNT(*) FROM sources GROUP BY status ORDER BY status")}
        player_rows=[json.loads(r[0]) for r in conn.execute("SELECT payload FROM players")]
        data["session_runtime"]={"auth":json.loads(auth_row[0]) if auth_row else {"status":"not_requested","authenticated":False},"issues":issue_counts,"issue_total":sum(issue_counts.values()),"sources":source_counts,"isolated_markets":conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0],"isolated_player_attempts":len(player_rows),"isolated_players_with_logs":sum(bool(p.get("logs")) for p in player_rows),"isolated_finals":conn.execute("SELECT COUNT(*) FROM finals").fetchone()[0]}
        write(args.output,data); print(json.dumps({"mode":"snapshot","markets":data["summary"]["market_rows"],"trades":data["summary"]["canonical_trade_records"],"path":str(args.output)})); return 0
    auth={"status":"not_requested","authenticated":False}
    if args.mode in ("auth-check","live"):
        try: client=Demo.from_env(args.timeout)
        except Exception as e: client=None; auth={"status":"error","authenticated":False,"error":str(e)}; issue(conn,"kalshi_auth",str(e))
        if not auth.get("error"): auth=auth_check(conn,client)
        if args.mode=="auth-check":
            print(json.dumps(auth)); write(args.output,auth); return 0
    else: client=Demo(timeout=args.timeout)
    markets=collect_markets(conn,client,max_pages=args.max_pages,timeout=args.timeout)
    feeds=official_feeds(conn,args.date,timeout=args.timeout,history_games=args.history_games if args.mode=="live" else 0); stats,prov=nba_stats(conn,timeout=args.timeout,date=args.date); weather=collect_weather(conn,timeout=args.timeout)
    players={} if args.skip_players else player_feeds(conn,markets,timeout=args.timeout,date=args.date)
    if args.ws_seconds and auth.get("authenticated"): ws=ws_record(conn,client,[m["ticker"] for m in markets if m.get("market_kind")=="full_game"],args.ws_seconds)
    else: ws={"status":"skipped","reason":"read-only collection or no authenticated client"}
    reconciliation=reconcile(conn,client) if auth.get("authenticated") else {"status":"not_checked"}
    signals=[]; exits=[]
    if args.mode=="live":
        settle(conn,markets)
        signals=list(evaluate(conn,markets,stats,feeds,auth,args.date,stats_provenance=prov,reconciled=reconciliation.get("status")=="ok"))
        exits=manage_exits(conn,client,markets,signals)
        for signal in signals:
            if signal.get("allowed") and reconciliation.get("status")=="ok": place(conn,client,signal,args.max_orders)
    session_orders=sum(1 for _ in conn.execute("SELECT 1 FROM orders WHERE client_order_id LIKE 'sh2ce6636f-%'")); session_fills=sum(len(json.loads(r[0]).get("fills",[])) for r in conn.execute("SELECT payload FROM orders") if json.loads(r[0]).get("fill_verified"))
    data={"mode":args.mode,"generated_at":utcnow(),"date":args.date,"auth":auth,"market_count":len(markets),"stats_teams":len(stats),"stats_provenance":prov,"feeds":feeds,"weather":weather,"players":players,"websocket":ws,"reconciliation":reconciliation,"signals":signals,"exits":exits,"session_orders":session_orders,"session_verified_fills":session_fills,"ledger":chain(conn)}
    write(args.output,data); print(json.dumps({"mode":args.mode,"markets":len(markets),"stats_teams":len(stats),"players":len(players),"signals":len(signals),"auth":auth.get("status"),"reconciliation":reconciliation.get("status"),"session_orders":session_orders,"session_verified_fills":session_fills,"ledger":data["ledger"],"path":str(args.output)})); return 0


if __name__=="__main__": raise SystemExit(main())
