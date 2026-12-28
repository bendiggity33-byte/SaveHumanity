"""Canonical dashboard dedupe — DEFECT #188, session sh6e70c39b.

The pipeline appends one simulations row (and one signals row) per cycle
per game. On main that accumulated 13 rows per seed game, and the public
headline rendered the same 4 SEED games 7x (28 rows). Display surfaces
must show the LATEST row per game / per signal key; raw counts stay raw.
"""
from savehumanity.config import Config
from savehumanity.dashboard import generate_dashboard
from savehumanity.db import connect

GAMES = ["SEED-NBA-20261227-HAR-LAK", "SEED-NBA-20261226-AUR-EMP"]


def _seed_dupes(conn):
    # 13 cycles of simulations for each of 2 games (ids ascend with cycle)
    for cycle in range(13):
        for g in GAMES:
            conn.execute(
                "INSERT INTO simulations(game_id,ts,estimator_a_home_win,"
                "estimator_b_home_win,disagreement,blended_home_win,"
                "market_home_win,final_home_win,n_sims) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (g, 1_700_000_000 + cycle, 0.50, 0.50, 0.0,
                 0.50 + cycle * 0.01, 0.55, 0.52, 100))
    # signals: same (game,ticker,strategy) evaluated 3x; latest decides
    rows_sig = [
        # game, ticker, strategy, decision  (insertion order = time order)
        (GAMES[0], "KX1", "STRAT-A", "REJECT"),
        (GAMES[0], "KX1", "STRAT-A", "REJECT"),
        (GAMES[0], "KX1", "STRAT-A", "BET"),       # latest for this key
        (GAMES[1], "KX2", "STRAT-A", "BET"),
        (GAMES[1], "KX2", "STRAT-A", "REJECT"),    # latest flips to REJECT
    ]
    for i, (g, t, s, d) in enumerate(rows_sig):
        conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,"
            "model_prob,market_prob,price_usd,ev_per_contract,units,"
            "decision,decision_reason,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (1_700_000_100 + i, g, t, s, "yes", 0.6, 0.5, 0.5, 0.05,
             0.5, d, f"cycle {i}", 1_700_000_100 + i))
    conn.commit()


def test_headline_shows_each_game_once_with_latest_values(tmp_path):
    conn = connect(tmp_path / "d.db")
    _seed_dupes(conn)
    out = tmp_path / "docs"
    written = generate_dashboard(conn, Config(), out)
    index = (out / "index.html").read_text()
    for g in GAMES:
        assert index.count(g) == 1, f"{g} appears {index.count(g)}x in headline"
    # latest cycle (13th, index 12) blended = 0.50 + 12*0.01 = 0.62
    assert "0.62" in index
    conn.close()


def test_display_lists_deduped_but_counts_raw(tmp_path):
    conn = connect(tmp_path / "d.db")
    _seed_dupes(conn)
    out = tmp_path / "docs"
    generate_dashboard(conn, Config(), out)
    bets = (out / "bets.html").read_text()
    projs = (out / "projections.html").read_text()
    index = (out / "index.html").read_text()
    # KX1 latest decision is BET -> appears on bets surface exactly once
    assert bets.count("KX1") == 1
    # KX2 latest decision is REJECT -> projections only, exactly once
    assert projs.count("KX2") == 1
    assert "KX2" not in bets.split("Demo trades placed")[0]
    # raw evaluation count is preserved in the headline counts line
    assert "Signals evaluated (raw, all cycles): 5" in index
    conn.close()


def test_single_cycle_dashboard_still_renders(tmp_path):
    conn = connect(tmp_path / "d.db")
    generate_dashboard(conn, Config(), tmp_path / "docs")
    assert (tmp_path / "docs" / "index.html").exists()
    conn.close()
