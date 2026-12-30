"""Session sh3907b619: category coverage extension, LIQUIDITY float-epsilon
fix, and the read-only deep-analysis module (gate ablation, Wilson-CI
rankings, calibration, time x price buckets)."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity.config import Config, categorize_series  # noqa: E402
from savehumanity.validation import evaluate_gates, evaluate_market_gates  # noqa: E402


# --- category mapping (evidence: titles already in the demo DB) -------------
def test_category_extension_from_ingested_titles():
    cfg = Config()
    cases = {
        "KXXRPD-26DEC2717-T0.8999": "Crypto",          # Ripple price...
        "KXSOLE-26DEC27": "Crypto",                    # SOL price...
        "KXBNB-26DEC27": "Crypto",
        "KXDOGED-26DEC27": "Crypto",
        "KXCRYPTOLEAD15M-26DEC26": "Crypto",
        "KXDEMOFUTHOURLY-26DEC26": "Perps/Futures",    # Demo BTC at or above...
        "KXTRUMPACTD-26DEC26": "Politics",             # presidential action
        "KXEOWEEK-26DEC27": "Politics",                # executive orders
        "KXRAINSHARD2-26DEC27": "Weather",             # Will it rain in...
        "KXWTIW-26DEC31": "Commodities",               # WTI crude settlement
        "KXDIESELD-26DEC26": "Commodities",
        "KXTSAD-26DEC25": "Economics",                 # TSA screenings
        "KXHORMUZPEAK-26DEC28": "Economics",           # Hormuz transit calls
        "KXYTVIEWSHIGH-26DEC": "Culture",              # daily views
        "KXMVEONEMISS-S2026": "Multivariate (MVE)",
        "KXNHLGAME-26DEC26": "NHL",
        "KXEPLSCORE-26DEC26": "Soccer",
        "KXLIGAMXGAME-26DEC26": "Soccer",
        "KXLIGMAGGAME-26DEC26": "Intl Hockey",
        "KXESOCCERGAME-X": "Esports",
        "KXEBASKETBALLGAME-X": "Esports",              # NBA 2K-style titles
        "KXJBLEAGUESPREAD-X": "Intl Basketball",
        "KXITFSETWINNER-X": "Tennis",
        "KXT20MATCH-X": "Cricket",
        "KXLMPGAME-X": "Baseball",
        "KXLALIGAGAME-X": "Soccer",                    # second wave
        "KXEUROLEAGUEGAME-X": "Intl Basketball",
        "KXSHLGAME-X": "Intl Hockey",
        "KXTRUMPAPPROVE-X": "Politics",
        "KXOPENSOURCESHARE-X": "Tech/Science",
        "KXDCSNOWM-X": "Weather",                      # city-suffix SNOWM: upgraded from Other in session sh_6cc22927 after verifying all 232 demo titles are "Snow in <city> ... inches"
    }
    for ticker, expected in cases.items():
        assert categorize_series(ticker, cfg) == expected, ticker


def test_category_regressions_existing_leagues_unchanged():
    cfg = Config()
    assert categorize_series("KXNBAGAME-26DEC29LACIND-LAC", cfg) == "NBA"
    assert categorize_series("KXNBATOTALPRECISE", cfg) == "NBA"
    assert categorize_series("KXNFLGAME-26DEC28", cfg) == "NFL"
    assert categorize_series("KXNCAAF-26DEC27", cfg) == "NCAA Football"
    assert categorize_series("KXNCAAMBGAME-26DEC27", cfg) == "NCAA Men's Basketball"
    assert categorize_series("KXNCAAWBGAME-26DEC27", cfg) == "NCAA Women's Basketball"
    assert categorize_series("KXBTC-26DEC27", cfg) == "Crypto"
    assert categorize_series("KXHIGHNY-26DEC27", cfg) == "Weather"


# --- LIQUIDITY float-threshold fix ------------------------------------------
def _sports_gates(spread):
    return evaluate_gates(
        cfg=Config(), freshness_hours={"schedule": 1, "stats": 1, "injuries": 1, "market": 0.1},
        provenance_ok=True, ev_usd=0.1, disagreement=0.05, luck_z_abs=0.5,
        n_sims=20_000, mc_stderr=0.001, injury_swing=0.0,
        relied_player_out_unpriced=False, spread_usd=spread, open_interest=500,
        exposure_after_fraction=0.01, units_planned=0.25, units_used_today=0,
        duplicate_open_order=False)


def _market_gates(spreads):
    return evaluate_market_gates(
        cfg=Config(), market_age_hours=0.1, ratings_age_hours=1.0,
        provenance_ok=True, provenance_reasons=[], edge_prob=0.1, ev_usd=0.1,
        disagreement=0.05, n_sims=20_000, mc_stderr=0.001,
        spreads_usd=spreads, open_interests=[500] * len(spreads),
        event_integrity=(True, "ok"), exposure_after_fraction=0.01,
        units_planned=0.25, units_used_today=0, duplicate_open_order=False)


def test_liquidity_epsilon_cent_spread_float_artifact():
    # ask-bid over cent prices is a binary float; the DB snapshot stores
    # exactly this value for true 6-cent spreads (44 rows, 2026-12-26).
    artifact = 0.06000000000000005
    assert artifact > 0.06  # the bug precondition
    by_name = {g["gate_name"]: g for g in _sports_gates(artifact)}
    assert by_name["LIQUIDITY"]["passed"] is True
    by_name = {g["gate_name"]: g for g in _sports_gates(0.061)}
    assert by_name["LIQUIDITY"]["passed"] is False  # genuinely over the limit still fails
    by_name = {g["gate_name"]: g for g in _market_gates([artifact, 0.06])}
    assert by_name["LIQUIDITY"]["passed"] is True
    by_name = {g["gate_name"]: g for g in _market_gates([0.061, 0.06])}
    assert by_name["LIQUIDITY"]["passed"] is False


# --- deep_analysis on a fixture DB ------------------------------------------
def _fixture_db(tmp_path):
    from savehumanity.db import connect
    conn = connect(tmp_path / "fix.db")
    conn.executemany(
        "INSERT INTO markets(ticker, series_ticker, category, source) VALUES(?,?,?,?)",
        [("KXXRPD-26DEC2717-T0.8999", "KXXRPD", "Other", "kalshi_demo"),
         ("KXNBAGAME-26DEC29LACIND-LAC", "KXNBAGAME", "NBA", "kalshi_demo"),
         ("KXMVEONEMISS-S1", "KXMVEONEMISS", "Other", "kalshi_demo"),
         ("KXTRUMPACTD-26DEC26A", "KXTRUMPACTD", "Other", "kalshi_demo")])
    # v2 invariant (2026-12-30): calibration scores the market-free
    # probability, so the fixture's model_prob values live in
    # independent_model_prob; legacy model_prob alone would be excluded.
    conn.executemany(
        "INSERT INTO signals(ts, ticker, strategy_id, side, model_prob,"
        " independent_model_prob, prob_kind, market_prob,"
        " price_usd, ev_per_contract, units, decision) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        [(1.0, "KXNBAGAME-26DEC29LACIND-LAC", "S1", "yes", 0.6, 0.6, "emitted_v2",
          0.5, 0.4, 0.1, 0.25, "BET"),
         (2.0, "KXNBAGAME-X", "S1", "yes", 0.4, 0.4, "emitted_v2",
          0.5, 0.55, -0.05, 0, "REJECT"),
         (3.0, "KXNBAGAME-Y", "S2", "yes", 0.5, None, "emitted_v2",
          0.5, 0.5, -0.01, 0, "REJECT")])
    names9 = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
              "SAMPLE_MC", "INJURY_RISK", "CONCENTRATION", "SAMPLE_MC"]
    gate_rows = [(1, n, 1, "ok", "") for n in names9[:8]] + [(1, "LIQUIDITY", 0, "spread=0.06000000000000005 OI=120", "")]
    # signal 2: exactly 7 passes, fails EDGE_EV + RISK_LIMITS(units=0)
    gate_rows += [(2, n, 1, "ok", "") for n in
                  ["FRESHNESS", "PROVENANCE", "AGREEMENT", "LUCK_BAND", "SAMPLE_MC", "INJURY_RISK", "CONCENTRATION"]]
    gate_rows += [(2, "EDGE_EV", 0, "-0.05", ""), (2, "LIQUIDITY", 1, "spread=0.02 OI=500", ""),
                  (2, "RISK_LIMITS", 0, "units=0.0 used_today=0 dup=False execution_ready=True", "")]
    gate_rows += [(3, "EDGE_EV", 0, "-0.01", ""), (3, "RISK_LIMITS", 0, "units=0 used_today=0 dup=False", "")]
    conn.executemany("INSERT INTO validation_gates(signal_id, gate_name, passed, value, detail)"
                     " VALUES(?,?,?,?,?)", gate_rows)
    conn.executemany(
        "INSERT INTO trades(signal_id, ticker, side, contracts, price_usd, units,"
        " strategy_id, category, status, outcome, pnl_usd) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        [(1, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 10, 0.4, 0.25, "S1", "NBA", "settled", "win", 5.0),
         (2, "KXNBAGAME-X", "yes", 10, 0.55, 0, "S1", "NBA", "settled", "loss", -5.5)])
    conn.executemany(
        "INSERT INTO price_ticks(ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, source)"
        " VALUES(?,?,?,?,?,?,?)",
        [("T1", 1.0, 100000.0, 0.39, 0.41, 0.40, "kalshi_demo"),
         ("T1", 2.0, 90000.0, 0.44, 0.46, 0.45, "kalshi_demo"),
         ("T1", 3.0, 100.0, 0.59, 0.61, 0.60, "kalshi_demo")])
    conn.commit()
    conn.close()
    return tmp_path / "fix.db"


def test_deep_analysis_fixture(tmp_path):
    from savehumanity import deep_analysis as da
    db = _fixture_db(tmp_path)
    payload = da.build_payload(db, Config())
    gp = payload["gate_profile"]
    gates = {g["gate"]: g for g in gp["gates"]}
    assert gates["RISK_LIMITS"]["failed_zero_units"] == 2
    assert gates["LIQUIDITY"]["failed_float_threshold"] == 1
    assert gates["RISK_LIMITS"]["failed_positive_ev"] == 0  # both failed on -EV signals
    near = {n["signal_id"]: n for n in gp["near_miss"]}
    assert 2 in near and near[2]["passes"] == 8  # 8 counted passes rows... 7 named + LIQUIDITY pass = 8
    cov = payload["category_coverage"]
    assert cov["stored_other"] == 3 and cov["remapped_other"] == 0
    cal = payload["calibration"]
    assert cal["n"] == 2 and cal["status"] == "OK"
    tp = payload["time_price"]
    assert tp["ticks"] == 3
    buckets = {b["bucket"]: b for b in tp["buckets"]}
    assert buckets["<1h"]["jumps"] == 1  # 0.45 -> 0.60 near close
    assert buckets["1d-7d"]["pairs"] == 1
    md = da.render_markdown(payload)
    assert "Gate ablation" in md and "Open questions" in md and "Wilson" in md
    # Wilson interval sanity
    lo, hi = da.wilson_interval(5, 10)
    assert lo < 0.5 < hi and hi - lo < 0.8
    assert da.wilson_interval(0, 0) == (0.0, 1.0)


def test_deep_analysis_cli_is_read_only(tmp_path):
    from savehumanity import deep_analysis as da
    db = _fixture_db(tmp_path)
    before = hashlib.sha256(Path(db).read_bytes()).hexdigest()
    rc = da.main(["--db", str(db), "--md-out", str(tmp_path / "out.md"),
                  "--json-out", str(tmp_path / "out.json")])
    assert rc == 0
    assert hashlib.sha256(Path(db).read_bytes()).hexdigest() == before
    payload = json.loads((tmp_path / "out.json").read_text())
    assert payload["gate_profile"]["total_signals"] == 3
    assert (tmp_path / "out.md").exists()
