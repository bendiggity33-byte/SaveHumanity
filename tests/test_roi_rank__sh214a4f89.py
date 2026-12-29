"""Tests for savehumanity/signal_roi.py (session arena/214a4f89-savehumanity).

The point of this suite is that the ROI page is *checkable by hand*:

* the fee and PnL arithmetic is verified against the published Kalshi
  schedule and against numbers computed in the test, not against the module;
* the universe rules (resolved / pending / synthetic / lookahead) are verified
  with a real SQLite fixture built from the canonical schema;
* reproducibility is verified by rebuilding twice and by mutating one row to
  prove ``--verify`` actually fails when the data changes;
* read-only access is verified by hashing the DB before and after.
"""
from __future__ import annotations

import hashlib
import json
import math
import sqlite3
from pathlib import Path

import pytest

from savehumanity import signal_roi as rr
from savehumanity.db import connect
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd

GATES = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
         "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]

SETTLED_AT = 1_790_000_000.0          # after every fixture signal timestamp
SIGNAL_TS = 1_789_000_000.0


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _mk_db(tmp_path: Path, signals: list[dict], resolutions: dict[str, str] | None = None,
           close_time: str = "2026-12-29T00:00:00Z") -> Path:
    """Build a canonical-schema DB with the given signals (one gate set each)."""
    path = tmp_path / "roi.db"
    conn = connect(path)
    resolutions = resolutions or {}
    for s in signals:
        conn.execute(
            "INSERT INTO signals(id, ts, game_id, ticker, strategy_id, side, model_prob, "
            "market_prob, price_usd, ev_per_contract, units, decision) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (s["id"], s.get("ts", SIGNAL_TS), s.get("game_id"), s["ticker"], s["strategy_id"],
             s.get("side", "yes"), s.get("model_prob", 0.6), s.get("market_prob", 0.55),
             s.get("price_usd", 0.5), s.get("ev", 0.05), s.get("units", 1),
             s.get("decision", "BET")))
        failed = set(s.get("failed_gates", ()))
        for name in GATES:
            conn.execute(
                "INSERT INTO validation_gates(signal_id, gate_name, passed, value, detail) "
                "VALUES(?,?,?,?,?)",
                (s["id"], name, 0 if name in failed else 1, "v", "d"))
        conn.execute(
            "INSERT OR IGNORE INTO markets(ticker, series_ticker, title, category, league, "
            "yes_bid, yes_ask, yes_mid, last_price, close_time, game_id, source, retrieved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (s["ticker"], s.get("series", "KXTEST"), "t", s.get("category", "NBA"),
             s.get("category"), 0.48, 0.52, 0.5, 0.5, close_time, s.get("game_id"),
             "kalshi_demo", SIGNAL_TS))
    for ticker, result in resolutions.items():
        conn.execute(
            "INSERT INTO market_resolutions(ticker, series_ticker, category, title, result, "
            "close_time, settlement_ts, source, retrieved_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (ticker, "KXTEST", "NBA", "t", result, close_time,
             "2026-12-29T07:02:19.041592Z", "kalshi_demo", SETTLED_AT))
    conn.commit()
    conn.close()
    return path


# ---------------------------------------------------------------------------
# arithmetic
# ---------------------------------------------------------------------------
def test_fee_matches_published_kalshi_schedule():
    """signal_roi's fee helper must be the primary-source schedule, not a guess."""
    for price in (0.02, 0.10, 0.25, 0.50, 0.73, 0.95):
        assert rr.fee_per_contract(price) == pytest.approx(float(taker_fee_usd(price, 1)))


def test_net_pnl_hand_computed_at_fifty_cents():
    """0.50 contract: win pays 0.50, loss costs 0.50, fee = 0.07*0.5*0.5 = 0.0175."""
    won, fee = rr.net_contract_pnl(0.50, True)
    lost, _ = rr.net_contract_pnl(0.50, False)
    assert fee == pytest.approx(0.0175)
    assert won == pytest.approx(0.4825)
    assert lost == pytest.approx(-0.5175)


def test_net_pnl_hand_computed_at_twenty_cents():
    """0.20 contract: fee = 0.07*0.2*0.8 = 0.0112; win pays 0.80-0.0112."""
    won, fee = rr.net_contract_pnl(0.20, True)
    assert fee == pytest.approx(0.0112)
    assert won == pytest.approx(0.7888)
    assert rr.net_contract_pnl(0.20, False)[0] == pytest.approx(-0.2112)


def test_wilson_interval_matches_known_value():
    lo, hi = rr.wilson(5, 10)
    assert lo == pytest.approx(0.2366, abs=5e-4)
    assert hi == pytest.approx(0.7634, abs=5e-4)
    assert rr.wilson(0, 0) == (None, None)


def test_stats_roi_and_drawdown_hand_computed():
    rows = [
        {"id": 1, "pnl_usd": 0.4825, "stake_usd": 0.5175, "price_usd": 0.5, "evidence_ts": 1},
        {"id": 2, "pnl_usd": -0.5175, "stake_usd": 0.5175, "price_usd": 0.5, "evidence_ts": 2},
        {"id": 3, "pnl_usd": 0.4825, "stake_usd": 0.5175, "price_usd": 0.5, "evidence_ts": 3},
    ]
    st = rr.stats(rows)
    assert st["n"] == 3
    assert st["wins"] == 2 and st["losses"] == 1
    assert st["win_rate"] == pytest.approx(0.6667)
    assert st["pnl_usd"] == pytest.approx(0.4475)
    assert st["staked_usd"] == pytest.approx(1.5525)
    assert st["roi"] == pytest.approx(0.4475 / 1.5525, rel=1e-3)
    # chronological: +0.4825, -0.5175, +0.4825 -> trough needs 0.5175 of peak
    assert st["max_drawdown_usd"] == pytest.approx(0.5175)
    assert st["profit_factor"] == pytest.approx(0.965 / 0.5175, rel=1e-3)


def test_verdict_labels_are_the_documented_ones():
    assert rr.verdict(0, None, None) == "NO DATA"
    assert rr.verdict(3, 0.5, 0.01) == "NO EVIDENCE"
    assert rr.verdict(15, 0.4, 0.02).startswith("DIRECTIONAL")
    assert rr.verdict(40, -0.2, 0.001) == "RANKED (losing, significant)"
    assert rr.verdict(40, 0.2, 0.001) == "RANKED (profitable, significant)"
    assert rr.verdict(40, 0.2, 0.9) == "RANKED (not significant)"


# ---------------------------------------------------------------------------
# universe rules on a real fixture DB
# ---------------------------------------------------------------------------
def test_buckets_resolved_pending_and_synthetic(tmp_path):
    """A settled ticker scores; an unsettled one is PENDING; a -SEED- one is excluded."""
    path = _mk_db(
        tmp_path,
        signals=[
            {"id": 1, "ticker": "KXNBAGAME-26DEC27AAA", "strategy_id": "S1"},
            {"id": 2, "ticker": "KXNBAGAME-26DEC30BBB", "strategy_id": "S1"},
            {"id": 3, "ticker": "KXNRA-SEED-CCCDDD-CCC", "strategy_id": "S1"},
        ],
        resolutions={"KXNBAGAME-26DEC27AAA": "yes"},
    )
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    t = payload["totals"]
    assert t["signals_total"] == 3
    assert t["resolved"] == 1
    assert t["pending"] == 1
    assert t["excluded_synthetic"] == 1
    assert payload["rankings"]["strategies"][0]["group"] == "S1"


def test_resolution_direction_is_scored_correctly(tmp_path):
    """YES side + 'no' result is a loss worth exactly the stake, and vice versa."""
    path = _mk_db(
        tmp_path,
        signals=[
            {"id": 1, "ticker": "KX-A", "strategy_id": "S", "side": "yes", "price_usd": 0.40},
            {"id": 2, "ticker": "KX-B", "strategy_id": "S", "side": "yes", "price_usd": 0.40},
        ],
        resolutions={"KX-A": "no", "KX-B": "yes"},
    )
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    sigs = {s["ticker"]: s for s in payload["rankings"]["signals"]}
    assert sigs["KX-A"]["won"] is False
    assert sigs["KX-B"]["won"] is True
    # stake = 0.40 + ceil(0.07*0.4*0.6 to 0.0001) = 0.40 + 0.0168
    assert sigs["KX-A"]["pnl_usd"] == pytest.approx(-0.4168)
    assert sigs["KX-B"]["pnl_usd"] == pytest.approx(0.6 - 0.0168)


def test_lookahead_is_excluded_not_scored(tmp_path):
    """Resolution evidence before the signal must never produce a scored row."""
    path = _mk_db(
        tmp_path,
        signals=[{"id": 1, "ticker": "KX-LA", "strategy_id": "S"}],
        resolutions={"KX-LA": "yes"},
    )
    conn = sqlite3.connect(path)
    conn.execute("UPDATE market_resolutions SET settlement_ts='2026-08-01T00:00:00Z'")
    conn.commit()
    conn.close()
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    assert payload["totals"]["resolved"] == 0
    assert payload["totals"]["excluded_lookahead"] == 1


def test_gate_diagnostics_report_edges(tmp_path):
    signals = [
        {"id": 1, "ticker": "KX-1", "strategy_id": "S", "failed_gates": ["EDGE_EV"]},
        {"id": 2, "ticker": "KX-2", "strategy_id": "S"},
    ]
    path = _mk_db(tmp_path, signals,
                  resolutions={"KX-1": "yes", "KX-2": "no"})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    diag = {g["gate"]: g for g in payload["gate_diagnostics"]}
    assert diag["edge_ev"]["n_passed"] == 1
    assert diag["edge_ev"]["n_failed"] == 1
    # passing EDGE_EV lost, failing it won -> negative edge
    assert diag["edge_ev"]["roi_edge_when_passed"] < 0
    assert diag["freshness"]["n_failed"] == 0
    assert "never failed" in diag["freshness"]["note"]


# ---------------------------------------------------------------------------
# reproducibility contract
# ---------------------------------------------------------------------------
def test_build_is_deterministic_and_read_only(tmp_path):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    before = _sha(path)
    one = rr.build(path, finals_db_path=None, sources=("resolutions",))
    two = rr.build(path, finals_db_path=None, sources=("resolutions",))
    assert _sha(path) == before, "signal_roi must never write to the canonical DB"
    assert one["reproduce"]["input_fingerprint"] == two["reproduce"]["input_fingerprint"]
    assert one["reproduce"]["result_fingerprint"] == two["reproduce"]["result_fingerprint"]
    # generated_at is the only clock-dependent field
    assert set(one) - {"generated_at"} == set(two) - {"generated_at"}


def test_verify_matches_then_fails_when_data_changes(tmp_path):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    out = tmp_path / "payload.json"
    out.write_text(json.dumps(rr.build(path, finals_db_path=None,
                                       sources=("resolutions",)), indent=2))
    ok = rr.verify(out, path, finals_db_path=None)
    assert ok["ok"] is True
    conn = sqlite3.connect(path)
    conn.execute("UPDATE market_resolutions SET result='no'")
    conn.commit()
    conn.close()
    bad = rr.verify(out, path, finals_db_path=None)
    assert bad["ok"] is False
    assert bad["checks"]["result_fingerprint"]["match"] is False


def test_write_outputs_and_history_dedupes(tmp_path):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    first = rr.write_outputs(payload, tmp_path / "p.json", tmp_path / "p.md")
    second = rr.write_outputs(payload, tmp_path / "p.json", tmp_path / "p.md")
    assert first["history_appended"] is True
    assert second["history_appended"] is False, "identical result must not append twice"
    hist = tmp_path / "signal_roi_history.jsonl"
    assert len(hist.read_text().strip().splitlines()) == 1


def test_markdown_has_the_plain_english_front_matter(tmp_path):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    md = rr.render_markdown(rr.build(path, finals_db_path=None,
                                     sources=("resolutions",)))
    for heading in ("**Bottom line.**", "## 1. How to read this in 60 seconds",
                    "## 2. The book, in one row", "## 3. Strategies ranked by ROI",
                    "## 4. Do the validation gates help?", "## 11. Which single gates",
                    "## 14. Reproduce these exact numbers", "SHA-256"):
        assert heading in md


def test_empty_db_reports_no_data_instead_of_crashing(tmp_path):
    path = _mk_db(tmp_path, [])
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    assert payload["totals"]["resolved"] == 0
    assert "No stored signal has a verified outcome yet" in payload["headline"]
    assert "no demo" not in rr.render_markdown(payload).lower()


def test_cli_print_and_verify_exit_codes(tmp_path, capsys):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    out = tmp_path / "p.json"
    assert rr.main(["--db", str(path), "--no-finals", "--json", str(out),
                    "--md", str(tmp_path / "p.md"),
                    "--history", str(tmp_path / "h.jsonl")]) == 0
    assert rr.main(["--db", str(path), "--no-finals", "--json", str(out),
                    "--md", str(tmp_path / "p.md"), "--brief", "",
                    "--verify"]) == 0
    capsys.readouterr()


def test_history_defaults_next_to_the_payload(tmp_path):
    """A run pointed at a temp payload must not append to the repo's log."""
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    out = rr.write_outputs(payload, tmp_path / "sub" / "p.json", tmp_path / "sub" / "p.md")
    assert (tmp_path / "sub" / "signal_roi_history.jsonl").exists()
    assert out["history_appended"] is True


def test_recommendations_are_evidence_backed_and_non_mutating(tmp_path):
    """Rules must cite numbers, stay PROPOSED, and only fire when the sample supports them."""
    path = _mk_db(
        tmp_path,
        signals=[{"id": i, "ticker": f"KX-{i}", "strategy_id": "S",
                  "failed_gates": ["EDGE_EV"] if i % 2 else []} for i in range(1, 5)],
        resolutions={f"KX-{i}": "no" for i in range(1, 5)},
    )
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    recs = payload["recommendations"]
    assert recs, "a losing book must produce at least one proposal"
    for r in recs:
        assert r["status"].startswith("PROPOSED")
        assert r["finding"] and r["proposal"]
    # nothing a recommendation says may alter the scored numbers
    assert payload["totals"]["resolved"] == 4


def test_empty_universe_returns_the_no_data_recommendation(tmp_path):
    path = _mk_db(tmp_path, [])
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    assert [r["rule"] for r in payload["recommendations"]] == ["no_data"]


# ---------------------------------------------------------------------------
# multiple-comparison control
# ---------------------------------------------------------------------------
def test_bh_adjust_matches_hand_computation():
    """BH over p=[.01,.04,.03,.20], m=4 (hand-worked in the docstring)."""
    q = rr.bh_adjust([0.01, 0.04, 0.03, 0.20])
    assert q[0] == pytest.approx(0.04)
    assert q[1] == pytest.approx(0.053333, abs=1e-6)
    assert q[2] == pytest.approx(0.053333, abs=1e-6)
    assert q[3] == pytest.approx(0.20)


def test_bh_adjust_never_increases_a_p_value_or_breaks_on_missing():
    q = rr.bh_adjust([0.02, None, 0.5])
    assert q[1] is None
    assert q[0] >= 0.02 and q[2] >= 0.5
    assert q[0] is not None and q[2] is not None
    # q >= p is the defining inequality of an adjusted p-value
    assert q[0] >= 0.02 and q[2] >= 0.5


def test_verdict_prefers_the_adjusted_q_value():
    # same numbers, but the FDR correction rescues it from a false "significant"
    assert rr.verdict(40, 0.20, 0.01) == "RANKED (profitable, significant)"
    assert rr.verdict(40, 0.20, 0.01, 0.20) == "RANKED (not significant)"


def test_ranked_tables_carry_fdr_fields(tmp_path):
    signals = [{"id": i, "ticker": f"KX-{i}", "strategy_id": f"S{i % 2}"} for i in range(1, 7)]
    path = _mk_db(tmp_path, signals,
                  resolutions={f"KX-{i}": ("yes" if i % 2 else "no") for i in range(1, 7)})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    for table in ("strategies", "by_gate_count", "by_decision", "by_category",
                  "by_price_band"):
        for row in payload["rankings"][table]:
            assert "q_value" in row and "significant_fdr" in row


# ---------------------------------------------------------------------------
# per-row trace + spreadsheet export
# ---------------------------------------------------------------------------
def test_explain_reproduces_the_row_arithmetic(tmp_path):
    """The trace must state the exact formula and the exact numbers for one signal."""
    path = _mk_db(tmp_path, [{"id": 7, "ticker": "KX-7", "strategy_id": "S",
                              "price_usd": 0.40}],
                  resolutions={"KX-7": "yes"})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    text = rr.explain(payload, 7)
    assert "Signal #7" in text
    assert "Calculation | (1 - 0.4000) - 0.016800" in text
    assert "$+0.583200" in text  # (1 - 0.40) - 0.0168
    assert "`strategies`" in text and "`by_price_band`" in text


def test_explain_is_honest_about_unresolved_signals(tmp_path):
    path = _mk_db(tmp_path, [{"id": 9, "ticker": "KX-9", "strategy_id": "S"}])
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    text = rr.explain(payload, 9)
    assert "no verified outcome" in text
    assert "pending" in text


def test_csv_export_has_one_row_per_resolved_signal(tmp_path):
    signals = [{"id": i, "ticker": f"KX-{i}", "strategy_id": "S"} for i in (1, 2, 3)]
    path = _mk_db(tmp_path, signals, resolutions={"KX-1": "yes", "KX-2": "no"})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    out = rr.write_csv(payload, tmp_path / "rows.csv")
    assert out["rows"] == 2
    body = (tmp_path / "rows.csv").read_text().strip().splitlines()
    assert body[0].split(",")[0] == "signal_id"
    assert len(body) == 3


def test_cli_writes_csv_next_to_the_payload(tmp_path):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-1", "strategy_id": "S"}],
                  resolutions={"KX-1": "yes"})
    out = tmp_path / "p.json"
    assert rr.main(["--db", str(path), "--no-finals", "--json", str(out),
                    "--md", str(tmp_path / "p.md"),
                    "--history", str(tmp_path / "h.jsonl")]) == 0
    assert (tmp_path / "p.csv").exists()


def test_category_readiness_demands_a_pre_close_quote(tmp_path):
    """A quote captured after settlement is lookahead, so it must not count as ready."""
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    conn = sqlite3.connect(path)
    settle = rr.to_epoch(conn.execute(
        "SELECT settlement_ts FROM market_resolutions").fetchone()[0])
    # market row fetched AFTER settlement -> lookahead, must not count
    conn.execute("UPDATE markets SET retrieved_at=?, yes_bid=0.4, yes_ask=0.45",
                 (settle + 10_000,))
    conn.commit()
    conn.close()
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    row = payload["category_readiness"][0]
    assert row["settled_markets"] == 1
    assert row["with_usable_quote"] == 1
    assert row["with_pre_close_quote"] == 0
    assert row["research_ready"] == "needs price history"


def test_category_readiness_counts_a_genuine_pre_close_quote(tmp_path):
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KX-A", "strategy_id": "S"}],
                  resolutions={"KX-A": "yes"})
    conn = sqlite3.connect(path)
    settle = rr.to_epoch(conn.execute(
        "SELECT settlement_ts FROM market_resolutions").fetchone()[0])
    conn.execute("UPDATE markets SET retrieved_at=?, yes_bid=0.4, yes_ask=0.45",
                 (settle - 10_000,))
    conn.commit()
    conn.close()
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    row = payload["category_readiness"][0]
    assert row["with_pre_close_quote"] == 1


def test_synthetic_finals_rows_can_never_settle_a_signal(tmp_path):
    """Guard for a real trap found 2026-12-29.

    The legacy finals DB contains rows whose source is 'SYNTHETIC (not official)'
    and whose team pair matches live games on a *different* date. A naive
    "+/-1 day" relaxation of the date join would settle 126 pending signals from
    fiction. The shared resolver requires an official ESPN URL, and this test
    pins that requirement through roi_rank's own path.
    """
    from savehumanity.settlement_replay__sh5b82e809 import build_settlement_index
    finals_db = tmp_path / "finals.sqlite3"
    f = sqlite3.connect(finals_db)
    f.execute("CREATE TABLE finals (game_id TEXT, date TEXT, home_team TEXT, away_team TEXT, "
              "home_score INTEGER, away_score INTEGER, status TEXT, source TEXT, "
              "fetched_at REAL, sha256 TEXT)")
    f.execute("INSERT INTO finals VALUES('4019','2026-12-26','Denver Nuggets',"
              "'Minnesota Timberwolves',104,112,'final','SYNTHETIC (not official)',?,?)",
              (SETTLED_AT, "deadbeef"))
    f.commit()
    f.close()
    path = _mk_db(tmp_path, [{"id": 1, "ticker": "KXNBAGAME-26DEC28MINDEN-MIN",
                              "strategy_id": "S", "game_id": "G1"}])
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row   # build_settlement_index reads by column name
    conn.execute("INSERT OR REPLACE INTO games(game_id, league, date, away_team, home_team, "
                 "status, source, retrieved_at) VALUES('G1','NBA','2026-12-28',"
                 "'Minnesota Timberwolves','Denver Nuggets','scheduled',"
                 "'kalshi_demo_event_ticker',?)", (SETTLED_AT,))
    conn.commit()
    ctx = build_settlement_index(conn, finals_db, want_finals=True)
    conn.close()
    assert ctx["espn_finals"] == {}, "a non-official finals row must be dropped at index time"
    payload = rr.build(path, finals_db, sources=("resolutions", "finals"))
    assert payload["totals"]["resolved"] == 0
    assert payload["totals"]["pending"] == 1


def test_brief_is_short_and_self_contained(tmp_path):
    """The bottom-line page must stay short, and still carry the command to check it."""
    signals = [{"id": i, "ticker": f"KX-{i}", "strategy_id": "S"} for i in (1, 2, 3)]
    path = _mk_db(tmp_path, signals,
                  resolutions={"KX-1": "yes", "KX-2": "no", "KX-3": "yes"})
    payload = rr.build(path, finals_db_path=None, sources=("resolutions",))
    brief = rr.render_brief(payload)
    assert len(brief.splitlines()) <= 45
    assert "--verify" in brief and "--explain" in brief
    assert payload["headline"] in brief
    assert "no verified outcome" not in brief.lower()
    out = rr.write_outputs(payload, tmp_path / "p.json", tmp_path / "p.md",
                          brief_path=tmp_path / "brief.md")
    assert out["brief"].endswith("brief.md")


def test_workflow_rank_job_refreshes_before_ranking():
    """`needs:` orders jobs but does not move the checkout.

    On 2026-12-29 the rank job checked out the triggering SHA, so it re-ranked a
    DB without the resolutions the previous job had just fetched and published 51
    resolved signals when the true number was 63. The failure is invisible: every
    step is green and the report simply is not current. Pin the reset.
    """
    from pathlib import Path
    text = Path(".github/workflows/h2f9a7c3d15__roi_ranking.yml").read_text()
    assert "needs: resolutions" in text
    refresh = text.find("reset --hard")
    regenerate = text.find("Regenerate the ROI ranking")
    assert refresh != -1, "rank job must reset to origin/<branch> after checkout"
    assert refresh < regenerate, "the reset must happen before the ranking is built"


# --- DB continuity (the rows a concurrent bot commit can silently drop) -------

def _continuity():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "db_continuity", "scripts/h1d5c3e8a96__db_continuity.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _toy_db(path, resolutions, ticks):
    import sqlite3
    conn = sqlite3.connect(path)
    conn.execute("""create table market_resolutions (
        ticker text primary key, series_ticker text, category text, title text,
        result text not null, close_time text, settlement_ts text,
        source text default 'kalshi_demo', retrieved_at real)""")
    conn.execute("""create table price_ticks (
        id integer primary key autoincrement, ticker text not null, ts real not null,
        seconds_to_close real, yes_bid real, yes_ask real, yes_mid real,
        last_price real, source text)""")
    conn.execute("create table signals (id integer primary key, ticker text)")
    conn.executemany("insert into market_resolutions (ticker,result,source) values (?,?,?)",
                     resolutions)
    conn.executemany("insert into price_ticks (ticker,ts,yes_mid) values (?,?,?)", ticks)
    conn.commit()
    conn.close()


def test_continuity_check_flags_a_shrinking_table(tmp_path):
    """A later commit that carries fewer settlement rows must not pass silently."""
    mod = _continuity()
    old = tmp_path / "old.db"
    new = tmp_path / "new.db"
    _toy_db(old, [("A", "yes", "kalshi_demo"), ("B", "no", "kalshi_demo")],
            [("A", 1.0, 0.5), ("A", 2.0, 0.6)])
    _toy_db(new, [("A", "yes", "kalshi_demo")], [("A", 1.0, 0.5)])
    rep = mod.check(str(old), str(new))
    assert rep["ok"] is False
    assert "market_resolutions" in rep["lost_tables"]
    assert "price_ticks" in rep["lost_tables"]
    grown = mod.check(str(new), str(old))
    assert grown["ok"] is True


def test_continuity_union_restores_only_missing_rows(tmp_path):
    """Insert-only: a missing verdict comes back, an existing one is never rewritten."""
    mod = _continuity()
    donor = tmp_path / "donor.db"
    target = tmp_path / "target.db"
    _toy_db(donor, [("A", "yes", "kalshi_demo"), ("B", "no", "kalshi_demo")],
            [("A", 1.0, 0.5)])
    _toy_db(target, [("A", "no", "kalshi_demo")], [])       # A differs on purpose

    dry = mod.union(str(donor), str(target), apply=False)
    assert dry["inserted"] == 0
    assert dry["by_table"] == {"market_resolutions": 1, "price_ticks": 1}, dry["by_table"]

    rep = mod.union(str(donor), str(target), apply=True)
    assert rep["inserted"] == 2
    import sqlite3
    conn = sqlite3.connect(target)
    rows = dict(conn.execute("select ticker, result from market_resolutions"))
    assert rows["A"] == "no", "an existing verdict must never be overwritten"
    assert rows["B"] == "no"
    assert conn.execute("select count(*) from market_resolutions").fetchone()[0] == 2
    # price_ticks.id is AUTOINCREMENT: the donor id must not be copied
    assert conn.execute("select id from price_ticks").fetchone()[0] == 1
    conn.close()
    assert mod.union(str(donor), str(target), apply=True)["inserted"] == 0  # idempotent


def test_write_outputs_never_touches_repo_paths_by_default(tmp_path, monkeypatch):
    """A caller passing only json/md must not write the repo's brief/history.

    This exact bug shipped: `write_outputs` defaulted `brief_path` to
    reports/ROI_BOTTOM_LINE.md, so the CI test run (which calls it with tmp paths
    only) overwrote the published page with 3-signal fixture data and said
    "No stored signal has a verified outcome yet" on `main`. Same trap the
    history path had. Defaults must be inert.
    """
    monkeypatch.chdir(tmp_path)
    (tmp_path / "reports").mkdir()
    guard = tmp_path / "reports" / "ROI_BOTTOM_LINE.md"
    guard.write_text("PUBLISHED CONTENT — must not change\n")

    signals = [{"id": i, "ticker": f"KX-{i}", "strategy_id": "S"} for i in (1, 2)]
    db = _mk_db(tmp_path, signals, resolutions={"KX-1": "yes", "KX-2": "no"})
    payload = rr.build(db, finals_db_path=None, sources=("resolutions",))

    out = rr.write_outputs(payload, tmp_path / "p.json", tmp_path / "p.md")
    assert out["brief"] is None
    assert guard.read_text() == "PUBLISHED CONTENT — must not change\n"
    assert not (tmp_path / "data" / "roi" / "signal_roi_history.jsonl").exists()
