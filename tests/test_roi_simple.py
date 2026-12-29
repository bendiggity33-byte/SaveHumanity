"""Tests for savehumanity/roi.py — the simple, reproducible ROI report.

Pure-helper tests use hand-computed values; the DB tests build a tiny
fixture DB with the exact tables the loaders read (signals, validation_gates,
markets, games, market_resolutions, trades) so settlement joins, dedup,
ladder replay and --check tamper detection are all exercised offline.
"""
import csv
import sqlite3

import pytest

from savehumanity import roi

GATES = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "SAMPLE_MC",
         "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS", "EDGE_VS_MARKET",
         "EVENT_INTEGRITY"]


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def test_one_contract_pnl_hand_computed():
    # price 0.40: fee = 0.07*0.4*0.6 = 0.0168
    win = roi.one_contract_pnl(True, 0.40)
    assert win["fee_usd"] == pytest.approx(0.0168)
    assert win["net_usd"] == pytest.approx(0.5832)
    assert win["roi"] == pytest.approx(0.5832 / 0.40)
    loss = roi.one_contract_pnl(False, 0.40)
    assert loss["net_usd"] == pytest.approx(-0.4168)
    assert loss["roi"] == pytest.approx(-1.042)


def test_model_implied_matches_staking_ev_formula():
    mi = roi.model_implied(0.70, 0.40)
    assert mi["ev_per_contract_usd"] == pytest.approx(0.70 - 0.40 - 0.0168)
    assert mi["model_roi"] == pytest.approx((0.70 - 0.40 - 0.0168) / 0.40)


def test_buckets():
    assert roi.price_bucket(0.05) == "<$0.10"
    assert roi.price_bucket(0.10) == "$0.10-0.30"
    assert roi.price_bucket(0.95) == ">=$0.90"
    assert roi.prob_bucket(1.0) == "0.9-1.0"
    assert roi.prob_bucket(0.35) == "0.3-0.4"
    assert roi.ev_bucket(-0.01) == "EV<0"
    assert roi.ev_bucket(0.07) == "EV $0.05-0.10"
    assert roi.ev_bucket(None) == "unknown"


def test_pct_formats_fractions_not_percents():
    assert roi._pct(0.0901) == "+9.0%"
    assert roi._pct(-0.122) == "-12.2%"
    assert roi._pct(48.0) == "+4800.0%"   # penny-price winner: fraction, not percent
    assert roi._pct_already(9.01) == "+9.0%"


def _rows(n, games, win, price=0.50):
    out = []
    for i in range(n):
        pnl = roi.one_contract_pnl(win, price)
        out.append({"id": i + 1, "ts": float(i), "evidence_ts": float(i + 100),
                    "game_id": f"G{i % games}", "ticker": f"T{i}",
                    "win": win, "price_usd": price,
                    "net_1ct_usd": pnl["net_usd"], "gross_1ct_usd": pnl["gross_usd"],
                    "fee_1ct_usd": pnl["fee_usd"],
                    "model_ev_1ct_usd": 0.05})
    return out


def test_status_ranked_needs_both_n_and_distinct_games():
    assert roi.summarize_rows(_rows(30, 10, True))["status"] == "RANKED"
    assert roi.summarize_rows(_rows(30, 9, True))["status"] == "PROVISIONAL"
    assert roi.summarize_rows(_rows(29, 29, True))["status"] == "PROVISIONAL"


def test_rank_groups_provisional_cannot_outrank_ranked():
    ranked = _rows(30, 10, False)            # all losses, ROI ~ -103%
    prov = _rows(1, 1, True, price=0.10)     # one cheap winner, ROI ~ +800%
    ranked_rows = roi.rank_groups({"big_loser": ranked, "tiny_winner": prov})
    # tiny winner has far higher ROI but must sort BELOW the RANKED group
    assert [r["group"] for r in ranked_rows] == ["big_loser", "tiny_winner"]
    assert ranked_rows[0]["status"] == "RANKED"
    assert ranked_rows[1]["rank"] == 2


def test_dedupe_first_keeps_earliest_per_strategy_ticker_side():
    rows = [{"id": 5, "ts": 50.0, "strategy_id": "S", "ticker": "T", "side": "yes"},
            {"id": 2, "ts": 10.0, "strategy_id": "S", "ticker": "T", "side": "yes"},
            {"id": 3, "ts": 20.0, "strategy_id": "S", "ticker": "T", "side": "no"}]
    got = roi.dedupe_first(rows)
    assert [r["id"] for r in got] == [2, 3]   # other leg kept; later dup dropped


# ---------------------------------------------------------------------------
# Fixture DB
# ---------------------------------------------------------------------------

def _fixture_db(tmp_path):
    path = tmp_path / "roi_fixture.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
            strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
            ev_per_contract REAL, units REAL, decision TEXT, decision_reason TEXT, created_at REAL);
        CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
            gate_name TEXT, passed INTEGER, value TEXT, detail TEXT);
        CREATE TABLE markets (ticker TEXT, event_ticker TEXT, series_ticker TEXT, title TEXT,
            category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
            last_price REAL, open_interest REAL, volume REAL, close_time TEXT, game_id TEXT,
            market_kind TEXT, side_team TEXT, line REAL, source TEXT, retrieved_at REAL);
        CREATE TABLE games (game_id TEXT, league TEXT, date TEXT, tip_time TEXT, away_team TEXT,
            home_team TEXT, status TEXT, away_score INTEGER, home_score INTEGER,
            source TEXT, verified INTEGER, retrieved_at REAL);
        CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT, category TEXT,
            title TEXT, result TEXT, close_time TEXT, settlement_ts TEXT, source TEXT,
            retrieved_at REAL);
        CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,
            ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units REAL,
            strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT,
            exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
            kalshi_order_id TEXT, source TEXT);
        CREATE TABLE simulations (game_id TEXT, ts REAL, disagreement REAL);
        """)
    base_ts = 1_700_000_000.0
    # (id, ticker, strategy, side, model, price, decision, game, passed_gates)
    sigs = [
        (1, "T-WIN-1", "WINNER", "yes", 0.70, 0.40, "BET", "G1", 9),
        (2, "T-WIN-1", "WINNER", "yes", 0.70, 0.30, "BET", "G1", 9),   # later dup of 1
        (3, "T-LOSS-1", "LOSER", "yes", 0.60, 0.50, "REJECT", "G2", 5),
        (4, "T-EARLY-1", "WINNER", "yes", 0.70, 0.40, "BET", "G3", 9),  # lookahead
        (5, "X-SEED-1", "WINNER", "yes", 0.70, 0.40, "BET", "SEED-G", 9),  # seed
        (6, "T-OPEN-1", "WINNER", "yes", 0.70, 0.40, "REJECT", "G4", 8),   # unresolved
        (7, "T-S3-1", "WINNER", "yes", 0.55, 0.60, "REJECT", "G5", 8),     # S3 final win
    ]
    for sid, ticker, strat, side, mp, px, dec, game, npass in sigs:
        conn.execute(
            "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, base_ts + sid * 10, game, ticker, strat, side, mp, px, px,
             mp - px, 1.0, dec, "", base_ts + sid * 10))
        for i, gname in enumerate(GATES):
            # agreement value carries disagreement for the staking ladder
            val = "0.05" if gname == "AGREEMENT" else "1"
            conn.execute(
                "INSERT INTO validation_gates (signal_id, gate_name, passed, value, detail)"
                " VALUES (?,?,?,?,?)",
                (sid, gname, 1 if i < npass else 0, val, "fixture"))
    for ticker, cat, league, game, side_team in [
            ("T-WIN-1", "NBA", "NBA", "G1", "Home A"),
            ("T-LOSS-1", "NBA", "NBA", "G2", "Home B"),
            ("T-EARLY-1", "NBA", "NBA", "G3", "Home C"),
            ("T-OPEN-1", "NBA", "NBA", "G4", "Home D"),
            ("T-S3-1", "NBA", "NBA", "G5", "Home E")]:
        conn.execute(
            "INSERT INTO markets (ticker, category, league, game_id, side_team,"
            " yes_bid, yes_ask, yes_mid, last_price) VALUES (?,?,?,?,?,?,?,?,?)",
            (ticker, cat, league, game, side_team, 0.49, 0.51, 0.50, 0.50))
    for gid, home, away, status, hs, aws in [
            ("G1", "Home A", "Away A", "final", 100, 90),
            ("G2", "Home B", "Away B", "final", 90, 100),
            ("G3", "Home C", "Away C", "scheduled", None, None),
            ("G4", "Home D", "Away D", "scheduled", None, None),
            ("G5", "Home E", "Away E", "final", 110, 80),
            ("SEED-G", "Seed H", "Seed A", "final", 1, 0)]:
        conn.execute(
            "INSERT INTO games (game_id, league, date, away_team, home_team, status,"
            " away_score, home_score, source, verified, retrieved_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (gid, "NBA", "2026-01-01", away, home, status, aws, hs, "espn", 1,
             base_ts + 10000))
    def _iso(ts):
        from datetime import datetime, timezone
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for ticker, result, settle_offset in [
            ("T-WIN-1", "yes", 5000), ("T-LOSS-1", "no", 5000),
            ("T-EARLY-1", "yes", -100)]:   # settles before its signal -> lookahead
        conn.execute(
            "INSERT INTO market_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
            (ticker, "KXTEST", "NBA", ticker, result, _iso(base_ts + 4000),
             _iso(base_ts + settle_offset), "kalshi_demo", base_ts))
    conn.execute(
        "INSERT INTO trades (id, signal_id, ticker, side, contracts, price_usd,"
        " strategy_id, category, league, status, pnl_usd, placed_at, settled_at, source)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (1, 1, "T-WIN-1", "yes", 1, 0.40, "WINNER", "NBA", "NBA", "closed", 0.5832,
         base_ts, base_ts + 6000, "kalshi_demo"))
    conn.execute(
        "INSERT INTO trades (id, signal_id, ticker, side, contracts, price_usd,"
        " strategy_id, category, league, status, pnl_usd, placed_at, settled_at, source)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (2, 3, "T-LOSS-1", "yes", 10, 0.50, "LOSER", "NBA", "NBA", "resting", None,
         base_ts, None, "kalshi_demo"))
    conn.commit()
    conn.close()
    return path


def test_build_report_fixture_settlement_and_dedup(tmp_path):
    db = _fixture_db(tmp_path)
    p = roi.build_report(db)
    cov = p["coverage"]
    # settled raw: sigs 1,2 (dup),3,7(S3) = 4 ; deduped primary drops sig2
    assert cov["settled_raw"] == 4
    assert cov["settled_deduped"] == 3
    assert cov["seed_excluded"] == 1
    assert cov["lookahead_excluded"] == 1
    assert cov["unresolved_no_evidence"] >= 1

    ranked = p["signals_deduped_ranked_by_roi"]
    assert [s["id"] for s in ranked] == [1, 7, 3]        # ROI order, dup excluded
    assert all(s["win"] for s in ranked[:2]) and not ranked[2]["win"]
    s3 = [s for s in ranked if s["id"] == 7][0]
    assert s3["settlement_source"] == "S3_main_db_final"

    by_strat = {r["group"]: r for r in p["layer2_realized_1contract"]["slices"]["by_strategy"]}
    assert by_strat["WINNER"]["roi"] > 0 and by_strat["WINNER"]["status"] == "PROVISIONAL"
    assert by_strat["LOSER"]["roi"] < 0

    l1 = p["layer1_booked_demo_trades"]["total"]          # BOOKED layer only
    assert l1["n_settled"] == 1 and l1["total_pnl_usd"] == pytest.approx(0.5832)
    assert l1["n_resting"] == 1

    sb = p["layer2_realized_1contract"]["stored_bet_ladder"]   # sigs 1,2 ladder
    assert sb["n_bets"] == 2 and sb["total_net_pnl_usd"] > 0


def test_reproducible_and_check_detects_tampering(tmp_path):
    db = _fixture_db(tmp_path)
    out = tmp_path / "out"
    p1 = roi.build_report(db)
    written = roi.write_outputs(p1, out)
    assert written["input_sha256"] == p1["input_sha256"]

    p2 = roi.build_report(db)   # recompute: identical hashes (no timestamps inside)
    assert p2["input_sha256"] == p1["input_sha256"]
    assert p2["content_sha256"] == p1["content_sha256"]

    assert roi.check_outputs(db, out)["ok"] is True

    md = out / "ROI_SIMPLE.md"
    md.write_text(md.read_text() + "\ntampered\n")
    res = roi.check_outputs(db, out)
    assert res["ok"] is False and any("ROI_SIMPLE.md" in s for s in res["problems"])

    # restore, then tamper with the signals CSV instead
    roi.write_outputs(p1, out)
    sig_csv = out / "roi_signals.csv"
    rows = sig_csv.read_text().splitlines()
    rows[1] = rows[1].replace("T-WIN-1", "T-HACKED-1")
    sig_csv.write_text("\n".join(rows) + "\n")
    res = roi.check_outputs(db, out)
    assert res["ok"] is False and any("roi_signals.csv" in s for s in res["problems"])


def test_markdown_labels_layers_and_gives_reproduce_commands(tmp_path):
    p = roi.build_report(_fixture_db(tmp_path))
    md = roi.render_markdown(p)
    for needle in ("BOOKED", "REALIZED", "MODEL-IMPLIED", "not profit",
                   "python -m savehumanity.roi", "--check",
                   "No group is promotable yet", "roi_signals.csv"):
        assert needle in md


def test_signals_csv_is_ranked_by_roi_desc(tmp_path):
    db = _fixture_db(tmp_path)
    out = tmp_path / "out"
    roi.run(db, out)
    with (out / "roi_signals.csv").open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    rois = [float(r["roi_1ct"]) for r in rows]
    assert rois == sorted(rois, reverse=True)
    assert rows[0]["ticker"] == "T-WIN-1"
    assert all(r["signal_id"] for r in rows)   # regression: id must not be blanked


def test_canonical_db_smoke_invariants():
    """Canonical DB (if present): runs read-only, hashes stable, numbers reconcile."""
    from pathlib import Path
    db = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
    if not db.exists():
        pytest.skip("canonical DB not present")
    before = db.stat().st_mtime_ns
    p = roi.build_report(db)
    assert db.stat().st_mtime_ns == before
    cov = p["coverage"]
    assert cov["settled_raw"] >= 51            # frozen replay v2 settled 51 in this snapshot
    assert cov["settled_deduped"] <= cov["settled_raw"]
    assert cov["distinct_games_raw"] >= 14
    # stored-BET ladder must reconcile with the frozen replay headline numbers
    sb = p["layer2_realized_1contract"]["stored_bet_ladder"]
    assert sb["n_bets"] == 10
    assert sb["total_net_pnl_usd"] == pytest.approx(2.13, abs=0.01)
    assert sb["total_cost_usd"] == pytest.approx(23.70, abs=0.01)
    p2 = roi.build_report(db)
    assert p2["input_sha256"] == p["input_sha256"]
    md = roi.render_markdown(p)
    assert "python -m savehumanity.roi --check" in md
