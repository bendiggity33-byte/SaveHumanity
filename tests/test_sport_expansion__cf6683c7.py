"""Session arena/cf6683c7 — 8-sport expansion: categorization evidence,
coverage audit, and the trades↔positions correlation guard.

Rules pinned here:
* every recategorized series is title-evidenced in the tracked demo DB
  (audited 2026-12-30, mode=ro);
* frozen mappings (KXGOLD→Commodities, KXQUICKSETTLE→Other, KXSCOTTISH*→Soccer)
  are untouched;
* the correlation audit is report-only and can never reach the order path;
* tie-capable events are never collapsed NO-A == YES-B.
"""
from __future__ import annotations

import ast
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import sports_coverage__cf6683c7 as sc
from savehumanity.config import Config, categorize_series

ROOT = Path(__file__).resolve().parents[1]

# --------------------------------------------------------------- categorize
NEW_MAPPINGS = [
    ("KXSERIECGAME-26DEC30OSPLUM-OSP", "Soccer"),
    ("KXSERIEBTOTAL-26DEC30AVE-AVE", "Soccer"),          # pre-existing mapping, regression pin
    ("KXCOPPAITALIAGAME-26JAN01MONMIL-MON", "Soccer"),
    ("KXCOPPAITALIAADVANCE-26JAN01MONMIL-MON", "Soccer"),
    ("KXCOPADOBRASILGAME-26FEB01BAREAG-BARE", "Soccer"),
    ("KXTACAPORTGAME-26JAN04FARACA-FAR", "Soccer"),
    ("KXINDSLGAME-26JAN01ODISTY-ODI", "Soccer"),
    ("KXHKPLGAME-26FEB01NORSOU-NOR", "Soccer"),
    ("KXMYSLGAME-26JAN31PENKUC-PEN", "Soccer"),
    ("KXMYSLBTTS-26JAN31PENKUC-PEN", "Soccer"),
    ("KXPGATOUR-26APRMASTERS-BKOE", "Golf"),
    ("KXBOXING-26FEB01VARGAS-JVAR", "Boxing"),
    ("KXPREMMATCH-26DEC30NORHAR-NOR", "Rugby"),
    ("KXSIXKINGSMATCH-26DEC30ZVEDOJ-NOV", "Tennis"),
    ("KXWODIMATCH-26JAN12UTTCHA-UTT", "Cricket"),
    ("KXNBBSPREAD-26DEC30UNCOR-UNCOR", "Intl Basketball"),
    ("KXNBBTOTAL-26DEC30UNCOR-OVER", "Intl Basketball"),
    ("KXBBSERIEAGAME-26DEC30VAREOLIM-OLIM", "Intl Basketball"),
    ("KXACBGAME-26DEC30VALOBR-VAL", "Intl Basketball"),
    ("KXTBLGAME-26JAN11OGMMAN-OGM", "Intl Basketball"),
    ("KXCNBLGAME-26JAN14HUBGUI-HUB", "Intl Basketball"),
    ("KXLPBCGAME-26JAN12TORSIG-TOR", "Intl Basketball"),
    ("KXWNBLGAME-26DEC28TASFYM-SYD", "Intl Basketball"),
    ("KXWKBLGAME-26DEC28BUSBUC-BUC", "Intl Basketball"),
    ("KXWCBAGAME-26DEC28SHANZHU-SHA", "Intl Basketball"),
    ("KXEASLGAME-26DEC28MACCHE-CHE", "Intl Basketball"),
    ("KXNKLGAME-26DEC28SAKJUR-SAK", "Intl Basketball"),
    ("KXKLSGAME-26DEC28TAMNIS-NIS", "Intl Basketball"),
    ("KXSESBLGAME-26DEC28UMELUL-UME", "Intl Basketball"),
    ("KXBIHD1GAME-26DEC28SIRZIV-SIR", "Intl Basketball"),
    ("KXCZENBLGAME-26DEC28USKPRB-USK", "Intl Basketball"),
    ("KXINLGAME-26DEC28IRNKLM-IRA", "Intl Basketball"),
    ("KXNBIGAME-26DEC28KAPFKC-KAP", "Intl Basketball"),
    ("KXSLBGAME-26DEC28SURNEW-SUR", "Intl Basketball"),
    ("KXSLBSPREAD-26DEC28SURNEW-SUR", "Intl Basketball"),
    ("KXLATESTGAME-26DEC28PARKEL-PAR", "Intl Basketball"),
    ("KXSKLGAME-26DEC28LASKIL-LAS", "Intl Basketball"),
    ("KXLIIGAGAME-26DEC30KOOKO-JOK", "Intl Hockey"),
    ("KXABLGAME-26JAN01SYDBRI-SYD", "Baseball"),
    ("KXNLLGAME-26DEC28GEOCOL-GEO", "Lacrosse"),
    ("KXDARTSMATCH-26JAN03CRACRA-CRA", "Darts"),
    ("KXTITLEDTUESDAY-26JAN05WIN-ZHA", "Chess"),
    ("KXTITLEDTUESTOP-26JAN05TO3-ZHA", "Chess"),
]


@pytest.mark.parametrize("ticker,expected", NEW_MAPPINGS)
def test_new_evidenced_mappings(ticker, expected):
    assert categorize_series(ticker, Config()) == expected


def test_frozen_mappings_untouched():
    cfg = Config()
    assert categorize_series("KXGOLDH-26DEC30", cfg) == "Commodities"   # not Golf
    assert categorize_series("KXGOLD-26DEC30", cfg) == "Commodities"
    assert categorize_series("KXQUICKSETTLE", cfg) == "Other"
    assert categorize_series("KXSCOTTISHPREMGAME-26JAN01ABERED-ABE", cfg) == "Soccer"
    assert categorize_series("KXISRNLGAME-26DEC30HACBJE-HAP", cfg) == "Soccer"
    assert categorize_series("KXABL-26JAN01", cfg) == "Baseball"        # not basketball


def test_forward_looking_sport_tokens():
    cfg = Config()
    assert categorize_series("KX-UFC-FIGHT739", cfg) == "MMA"
    assert categorize_series("KX-MMA-EVENT", cfg) == "MMA"
    assert categorize_series("KX-NHL-EXHIBITION", cfg) == "NHL"
    assert categorize_series("KX-ATP-FINALS", cfg) == "Tennis"
    assert categorize_series("KX-RUGBY-WORLD", cfg) == "Rugby"
    assert categorize_series("KX-BOXING-UNDERCARD", cfg) == "Boxing"
    assert categorize_series("KX-CRICKET-SERIES", cfg) == "Cricket"


def test_masters_is_not_a_golf_token():
    # 'MASTERS' deliberately unmapped (too broad); only the KXPGATOUR prefix carries Golf.
    assert categorize_series("KXACADEMY-26MASTERS", Config()) == "Other"


# ------------------------------------------------------- synthetic DB rig
def _mk_db(tmp_path):
    db = tmp_path / "synthetic.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE markets(ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT,
          title TEXT, category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
          last_price REAL, open_interest INTEGER, volume INTEGER, close_time TEXT,
          game_id TEXT, market_kind TEXT, side_team TEXT, line REAL,
          source TEXT, retrieved_at REAL, price_ranges TEXT);
        CREATE TABLE market_resolutions(ticker TEXT PRIMARY KEY, series_ticker TEXT,
          category TEXT, title TEXT, result TEXT NOT NULL, close_time TEXT,
          settlement_ts TEXT, source TEXT, retrieved_at REAL);
        CREATE TABLE games(game_id TEXT PRIMARY KEY, league TEXT NOT NULL,
          date TEXT NOT NULL, tip_time TEXT, away_team TEXT NOT NULL, home_team TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'scheduled', verified INTEGER DEFAULT 0);
        CREATE TABLE signals(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT,
          ticker TEXT, strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL,
          price_usd REAL, ev_per_contract REAL, units INTEGER, decision TEXT NOT NULL,
          decision_reason TEXT, created_at REAL);
        CREATE TABLE trades(id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER,
          client_order_id TEXT UNIQUE, ticker TEXT, side TEXT, contracts INTEGER,
          price_usd REAL, units INTEGER, strategy_id TEXT, category TEXT, league TEXT,
          status TEXT, placed_at REAL, source TEXT DEFAULT 'kalshi_demo',
          kalshi_order_id TEXT);
        """
    )
    return db, conn


def _ins_market(conn, ticker, series, title, category="Other"):
    event = "-".join(ticker.split("-")[:-1])
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,source)"
        " VALUES(?,?,?,?,?,'kalshi_demo')", (ticker, event, series, title, category))


def _ins_signal(conn, sid, ticker, side, decision):
    conn.execute(
        "INSERT INTO signals(id,ts,ticker,strategy_id,side,model_prob,market_prob,"
        " price_usd,ev_per_contract,units,decision,created_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (sid, 1.0, ticker, "SH-TEST", side, 0.6, 0.5, 0.5, 0.05, 1, decision, 1.0))


def _ins_trade(conn, tid, sid, ticker, side, contracts, status, order_id="ord-x"):
    conn.execute(
        "INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,price_usd,"
        " units,strategy_id,category,status,placed_at,source,kalshi_order_id)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (tid, sid, f"coid-{tid}", ticker, side, contracts, 0.5, 1, "SH-TEST",
         "NBA", status, 1.0, "kalshi_demo", order_id))


# ------------------------------------------------------------ coverage audit
def test_coverage_prefix_count_sees_rows_stored_as_other(tmp_path):
    db, conn = _mk_db(tmp_path)
    _ins_market(conn, "KXPGATOUR-26APRMASTERS-BKOE", "KXPGATOUR",
                "Masters Tournament: Brooks Koepka wins", "Other")  # not yet re-ingested
    _ins_market(conn, "KXNHLGAME-26DEC30NYRBOS-NYR", "KXNHLGAME", "NYR wins", "NHL")
    _ins_signal(conn, 1, "KXNHLGAME-26DEC30NYRBOS-NYR", "yes", "BET")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    cov = sc.coverage_audit(conn)
    conn.close()
    assert cov["sports"]["Golf"]["markets"] == 1
    assert cov["sports"]["Golf"]["verdict"] == "MARKETS_ONLY_NO_MODEL_INPUTS"
    assert cov["sports"]["NHL"]["markets"] == 1
    assert cov["aggregate"]["sports_with_markets"] == 2
    assert cov["aggregate"]["order_enablement"] == "PROHIBITED_UNTIL_MODEL_AND_PROVENANCE_GATES_PASS"


def test_coverage_mma_has_no_markets_and_invents_none(tmp_path):
    db, conn = _mk_db(tmp_path)
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    cov = sc.coverage_audit(conn)
    conn.close()
    assert cov["sports"]["MMA"]["markets"] == 0
    assert cov["sports"]["MMA"]["verdict"] == "NO_MARKETS"


def test_coverage_counts_resolutions_stored_under_other(tmp_path):
    db, conn = _mk_db(tmp_path)
    conn.execute(
        "INSERT INTO market_resolutions(ticker,series_ticker,category,title,result)"
        " VALUES('KXPREMMATCH-26DEC30NORHAR-NOR','KXPREMMATCH','Other','Northampton Saints wins','yes')")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    cov = sc.coverage_audit(conn)
    conn.close()
    assert cov["sports"]["Rugby"]["resolutions"] == 1


# --------------------------------------------------------- correlation audit
def _lacs(conn):
    _ins_market(conn, "KXNBAGAME-26DEC29LACIND-LAC", "KXNBAGAME", "Los Angeles C wins", "NBA")
    _ins_market(conn, "KXNBAGAME-26DEC29LACIND-IND", "KXNBAGAME", "Indiana wins", "NBA")
    _ins_signal(conn, 220, "KXNBAGAME-26DEC29LACIND-LAC", "yes", "BET")
    _ins_signal(conn, 321, "KXNBAGAME-26DEC29LACIND-IND", "yes", "REJECT")
    _ins_signal(conn, 320, "KXNBAGAME-26DEC29LACIND-LAC", "yes", "REJECT")


def test_opposing_exposure_flagged_like_live_case(tmp_path):
    db, conn = _mk_db(tmp_path)
    _lacs(conn)
    _ins_trade(conn, 14, 220, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 40, "executed")
    _ins_trade(conn, 29, 321, "KXNBAGAME-26DEC29LACIND-IND", "yes", 9, "resting")
    _ins_trade(conn, 30, 320, "KXNBAGAME-26DEC29LACIND-LAC", "no", 9, "resting")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    corr = sc.correlation_audit(conn)
    conn.close()
    opp = [f for f in corr["findings"] if f["code"] == "OPPOSING_EXPOSURE_REVIEW"]
    assert len(opp) == 1
    detail = json.loads(opp[0]["detail"])
    assert detail["trades"] == [14, 29, 30]
    assert detail["outcome_exposure_contracts"] == {"IND": 18.0, "LAC": 40.0}
    assert corr["summary"]["open_reject_linked"] == 2
    assert corr["summary"]["open_side_flip"] == 1  # trade 30 flipped
    assert corr["summary"]["verdict"] == "NO_AUTOMATIC_ACTION"
    assert corr["automatic_action"] == "NONE"


def test_stacked_same_outcome_is_not_flagged_opposing(tmp_path):
    db, conn = _mk_db(tmp_path)
    _lacs(conn)
    # CHIATL analogue: trade 31 yes-ATL, trade 32 no-CHI == same outcome (ATL)
    _ins_market(conn, "KXNBAGAME-26DEC29CHIATL-ATL", "KXNBAGAME", "Atlanta wins", "NBA")
    _ins_market(conn, "KXNBAGAME-26DEC29CHIATL-CHI", "KXNBAGAME", "Chicago wins", "NBA")
    _ins_signal(conn, 310, "KXNBAGAME-26DEC29CHIATL-CHI", "yes", "REJECT")
    _ins_signal(conn, 311, "KXNBAGAME-26DEC29CHIATL-ATL", "yes", "REJECT")
    _ins_trade(conn, 31, 311, "KXNBAGAME-26DEC29CHIATL-ATL", "yes", 4, "resting")
    _ins_trade(conn, 32, 310, "KXNBAGAME-26DEC29CHIATL-CHI", "no", 4, "resting")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    corr = sc.correlation_audit(conn)
    conn.close()
    codes = [f["code"] for f in corr["findings"]]
    assert "OPPOSING_EXPOSURE_REVIEW" not in codes
    assert any(f["code"] == "STACKED_OPEN_EXPOSURE" for f in corr["findings"])


def test_tie_capable_event_never_collapses(tmp_path):
    db, conn = _mk_db(tmp_path)
    _ins_market(conn, "KXMYSLGAME-26JAN31PENKUC-PEN", "KXMYSLGAME", "Tie is the result", "Soccer")
    _ins_market(conn, "KXMYSLGAME-26JAN31PENKUC-KUC", "KXMYSLGAME", "Tie is the result", "Soccer")
    _ins_signal(conn, 401, "KXMYSLGAME-26JAN31PENKUC-PEN", "yes", "BET")
    _ins_signal(conn, 402, "KXMYSLGAME-26JAN31PENKUC-KUC", "yes", "REJECT")
    _ins_trade(conn, 41, 401, "KXMYSLGAME-26JAN31PENKUC-PEN", "yes", 5, "executed")
    _ins_trade(conn, 42, 402, "KXMYSLGAME-26JAN31PENKUC-KUC", "yes", 5, "resting")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    corr = sc.correlation_audit(conn)
    conn.close()
    codes = [f["code"] for f in corr["findings"]]
    assert "OPPOSING_EXPOSURE_REVIEW" not in codes      # no unsafe collapse
    assert "OPPOSING_EXPOSURE_REVIEW_TIE_CAPABLE" in codes
    det = next(f for f in corr["findings"] if f["code"] == "OPPOSING_EXPOSURE_REVIEW_TIE_CAPABLE")
    assert json.loads(det["detail"])["tie_capable"] is True


def test_orphan_side_flip_reject_and_local_only_flags(tmp_path):
    db, conn = _mk_db(tmp_path)
    _lacs(conn)
    _ins_trade(conn, 50, 9999, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 1, "resting")  # orphan signal id
    _ins_trade(conn, 51, 220, "KXNBAGAME-26DEC29LACIND-LAC", "no", 1, "resting")    # flip
    _ins_trade(conn, 52, 220, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 1, "resting", order_id=None)  # local only
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    corr = sc.correlation_audit(conn)
    conn.close()
    by_id = {}
    for f in corr["findings"]:
        by_id.setdefault(f["code"], []).append(f.get("trade_id"))
    assert 50 in by_id.get("ORPHAN_TRADE", [])
    assert 51 in by_id.get("SIDE_FLIP", [])
    assert 52 in by_id.get("LOCAL_ONLY_ORDER", [])


def test_closed_trades_are_not_open_exposure(tmp_path):
    db, conn = _mk_db(tmp_path)
    _lacs(conn)
    _ins_trade(conn, 14, 220, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 40, "closed")
    _ins_trade(conn, 29, 321, "KXNBAGAME-26DEC29LACIND-IND", "yes", 9, "closed")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    corr = sc.correlation_audit(conn)
    conn.close()
    assert corr["summary"]["trades_open"] == 0
    assert not any(f["code"].startswith("OPPOSING") for f in corr["findings"])


# ------------------------------------------------------------- ledger audit
def _write_ledger(path, entries):
    with open(path, "w", encoding="utf-8") as f:
        for i, payload in enumerate(entries):
            f.write(json.dumps({
                "seq": i, "ts": f"2026-12-25T21:25:0{i}+00:00",
                "type": "ORDER_ATTEMPT", "payload": payload,
                "prev_hash": "0" * 16, "hash": f"h{i}",
            }) + "\n")


def test_ledger_audit_counts_and_cross_check(tmp_path):
    ledger = tmp_path / "LEDGER.jsonl"
    _write_ledger(ledger, [
        {"status": "DRY_RUN", "ticker": "KXNBAGAME-SYN-BOS-HIST0",
         "body": {"client_order_id": "c-dry", "ticker": "KXNBAGAME-SYN-BOS-HIST0",
                   "side": "bid", "count": "17", "price": "0.5800"}},
        {"status": "SENT", "ticker": "KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15",
         "body": {"client_order_id": "11111111-1111-1111-1111-111111111111",
                   "ticker": "KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15",
                   "side": "ask", "count": "30", "price": "0.5000"}},
        {"status": "FAILED_LOGGED", "ticker": "KXNBAGAME-26DEC25PHILAL-PHI",
         "body": {"client_order_id": "22222222-2222-2222-2222-222222222222",
                   "ticker": "KXNBAGAME-26DEC25PHILAL-PHI",
                   "side": "bid", "count": "18", "price": "0.5000"},
         "response": {"error": "Kalshi API HTTP 400 invalid_price"}},
        {"status": "DUPLICATE_PREVENTED", "ticker": "KXNBAGAME-26DEC25OKCMIN-OKC",
         "body": {"client_order_id": "33333333-3333-3333-3333-333333333333"}},
    ])
    db, conn = _mk_db(tmp_path)
    conn.commit()
    out = sc.ledger_audit(str(ledger), conn)
    conn.close()
    assert out["order_attempt_total"] == 4
    assert out["status_counts"] == {"DRY_RUN": 1, "SENT": 1, "FAILED_LOGGED": 1,
                                    "DUPLICATE_PREVENTED": 1}
    assert out["sent_count"] == 1
    # coid absent from trades table -> flagged as missing local record
    assert out["sent_missing_count"] == 1
    assert out["sent_missing_from_trades_table"][0]["ticker"] == "KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15"
    assert out["sent_missing_from_trades_table"][0]["client_order_id"] == "11111111-1111-1111-1111-111111111111"
    assert out["automatic_action"] == "NONE"
    # now correlate the SENT order into the trades table -> no longer missing
    conn = sqlite3.connect(db)
    _ins_trade(conn, 99, None, "KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15", "yes", 30, "executed",
               order_id="ord-legacy-1")
    conn.execute("UPDATE trades SET client_order_id='11111111-1111-1111-1111-111111111111'")
    conn.commit(); conn.close()
    conn = sc.sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    out2 = sc.ledger_audit(str(ledger), conn)
    conn.close()
    assert out2["sent_missing_count"] == 0


def test_ledger_audit_missing_file_is_soft(tmp_path):
    out = sc.ledger_audit(str(tmp_path / "absent.jsonl"))
    assert "error" in out
    assert out["automatic_action"] == "NONE"


def test_cli_prints_ledger_section(tmp_path, capsys):
    ledger = tmp_path / "LEDGER.jsonl"
    _write_ledger(ledger, [
        {"status": "SENT", "ticker": "KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15",
         "body": {"client_order_id": "44444444-4444-4444-4444-444444444444",
                   "ticker": "KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15",
                   "side": "ask", "count": "30", "price": "0.5000"}},
    ])
    db, conn = _mk_db(tmp_path)
    conn.commit(); conn.close()
    rc = sc.main(["--db", str(db), "--ledger", str(ledger)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Legacy hash-ledger" in out
    assert "SENT" in out


# ------------------------------------------------------------- ledger audit legacy marker
def test_committed_ledger_sent_orders_are_reported_not_hidden():
    """If the committed hash-ledger carries SENT orders (it does, 7 on
    2026-12-25), the audit must surface them rather than drop them."""
    ledger = ROOT / "data" / "LEDGER.jsonl"
    if not ledger.exists():
        pytest.skip("canonical ledger not present")
    out = sc.ledger_audit(str(ledger))
    assert out["order_attempt_total"] >= 597
    assert out["sent_count"] >= 7
    assert out["automatic_action"] == "NONE"


# ------------------------------------------------------------- safety pins
def test_module_has_no_order_path_imports_or_sql_writes():
    src = (ROOT / "savehumanity" / "sports_coverage__cf6683c7.py").read_text()
    tree = ast.parse(src)
    forbidden_modules = ("kalshi_client", "signing", "credentials", "pipeline",
                         "kalshi_markets", "market_slate", "staking")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert not any(alias.name.split(".")[0].startswith(f) or f in alias.name
                               for f in forbidden_modules), alias.name
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            assert not any(f in mod for f in forbidden_modules), mod
            for alias in node.names:
                assert not any(f in alias.name for f in ("place_order", "cancel_order")), alias.name
        elif isinstance(node, ast.Call):
            fn = node.func
            name = fn.id if isinstance(fn, ast.Name) else getattr(fn, "attr", "")
            assert name not in ("place_order", "cancel_order", "replace_order"), name
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            up = node.value.upper()
            for kw in ("INSERT ", "UPDATE ", "DELETE FROM", "REPLACE INTO", "DROP ", "ALTER "):
                assert kw not in up, f"write keyword {kw!r} in string constant"


def test_module_cli_runs_offline_and_never_blocks(tmp_path, capsys):
    db, conn = _mk_db(tmp_path)
    _lacs(conn)
    _ins_trade(conn, 14, 220, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 40, "executed")
    conn.commit(); conn.close()
    rc = sc.main(["--db", str(db)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "automatic_action: NONE" in out


def test_fail_on_findings_flag_is_report_only_and_exit_coded(tmp_path, capsys):
    db, conn = _mk_db(tmp_path)
    _lacs(conn)
    _ins_trade(conn, 14, 220, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 40, "executed")
    _ins_trade(conn, 29, 321, "KXNBAGAME-26DEC29LACIND-IND", "yes", 9, "resting")
    conn.commit(); conn.close()
    rc = sc.main(["--db", str(db), "--fail-on-findings"])
    assert rc == 1  # exit code only — no order was placed, cancelled or hedged


def test_committed_db_audit_is_read_only():
    db_path = ROOT / "data" / "savehumanity.db"
    if not db_path.exists():
        pytest.skip("canonical DB not present")
    before = db_path.stat().st_mtime_ns
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        cov = sc.coverage_audit(conn)
        corr = sc.correlation_audit(conn)
    finally:
        conn.close()
    after = db_path.stat().st_mtime_ns
    assert before == after  # file untouched; audit only ever SELECTs
    assert set(cov["sports"]) == set(sc.EXPANSION_SPORTS)
    assert corr["automatic_action"] == "NONE"
