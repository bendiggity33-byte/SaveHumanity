"""Offline regressions for the session-isolated reproducible ROI ranking."""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_ranking__1191d303 as roi
from savehumanity.db import SCHEMA


def _signal(i: int, ticker: str, **changes) -> dict:
    row = {
        "id": i, "ts": 1000 + i, "created_at": 1000 + i, "game_id": f"G{i}",
        "ticker": ticker, "strategy_id": "S", "side": "yes", "model_prob": 0.60,
        "market_prob": 0.50, "price_usd": 0.40, "ev_per_contract": 0.10,
        "units": 1, "decision": "BET", "decision_reason": "",
        "market_source": "kalshi_demo", "category": "NBA", "market_league": "NBA",
        "market_kind": "binary", "gates_passed": 8, "gates_total": 10,
    }
    row.update(changes)
    return row


def _make_db(path: Path, signals: list[dict], resolutions: list[dict] | None = None,
             trades: list[dict] | None = None, ticks: list[dict] | None = None) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    for signal in signals:
        conn.execute(
            "INSERT OR REPLACE INTO games(game_id,league,date,away_team,home_team,source) VALUES(?,?,?,?,?,?)",
            (signal["game_id"], signal["market_league"], "2026-12-26", "Away", "Home",
             signal.get("game_source", signal["market_source"])),
        )
        conn.execute(
            "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
            "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (signal["id"], signal["ts"], signal["game_id"], signal["ticker"], signal["strategy_id"],
             signal["side"], signal["model_prob"], signal["market_prob"], signal["price_usd"],
             signal["ev_per_contract"], signal["units"], signal["decision"], signal["decision_reason"],
             signal["created_at"]),
        )
        conn.execute(
            "INSERT OR REPLACE INTO markets(ticker,category,league,market_kind,source) VALUES(?,?,?,?,?)",
            (signal["ticker"], signal["category"], signal["market_league"], signal["market_kind"],
             signal["market_source"]),
        )
        passed = int(signal.get("gates_passed", 0))
        total = int(signal.get("gates_total", 10))
        for gate in range(total):
            conn.execute(
                "INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) VALUES(?,?,?,?,?)",
                (signal["id"], f"GATE_{gate:02d}", int(gate < passed), "{}", "fixture"),
            )
    for resolution in resolutions or []:
        conn.execute(
            "INSERT INTO market_resolutions(ticker,result,source) VALUES(?,?,?)",
            (resolution["ticker"], resolution["result"], resolution.get("source", "fixture_db")),
        )
    for trade in trades or []:
        conn.execute(
            "INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
            "strategy_id,category,league,status,placed_at,settled_at,pnl_usd) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (trade["id"], trade.get("signal_id"), trade.get("client_order_id", f"coid-{trade['id']}"),
             trade["ticker"], trade.get("side", "yes"), trade.get("contracts", 1),
             trade.get("price_usd", 0.4), trade.get("units", 1), trade.get("strategy_id", "S"),
             trade.get("category", "NBA"), trade.get("league", "NBA"), trade.get("status", "closed"),
             trade.get("placed_at", 1000), trade.get("settled_at", 2000), trade.get("pnl_usd")),
        )
    for tick in ticks or []:
        conn.execute(
            "INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,yes_mid,last_price,source) VALUES(?,?,?,?,?,?,?)",
            (tick["ticker"], tick["ts"], tick.get("yes_bid"), tick.get("yes_ask"),
             tick.get("yes_mid"), tick.get("last_price"), "fixture"),
        )
    conn.commit()
    conn.close()


def _resolutions(path: Path, rows: list[dict]) -> Path:
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            value = {"status": "finalized", "source": "fixture_archive", **row}
            fh.write(json.dumps(value) + "\n")
    return path


def _finals(path: Path, rows: list[dict]) -> Path:
    fields = ["game_id", "league", "date", "home_team", "home_abbr", "away_team", "away_abbr",
              "home_score", "away_score", "verified_official_final", "source"]
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fields})
    return path


def _capture(root: Path, rows: list[dict], run_id: str = "run-1") -> Path:
    root.mkdir(parents=True, exist_ok=True)
    relative = f"markets/markets_{run_id}.jsonl.gz"
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    generated = "2026-12-29T00:00:00Z"
    manifest = {"run_id": run_id, "generated_at": generated, "kalshi_complete": False,
                "artifacts": {"markets": relative}, "counts": {"markets": len(rows)}}
    (root / "latest_manifest.json").write_text(json.dumps(manifest))
    (root / "index.json").write_text(json.dumps({"runs": [{
        "run_id": run_id, "generated_at": generated, "artifacts": {"markets": relative},
        "counts": manifest["counts"],
    }]}))
    return root


def _capture_row(ticker: str, category: str = "Weather", result: str = "yes") -> dict:
    return {"ticker": ticker, "category_group": category, "category": category, "league": "NBA",
            "market_kind": "binary", "status": "settled", "result": result,
            "yes_bid": 0.30, "yes_ask": 0.40, "yes_mid": 0.35, "close_time": "2026-12-30T00:00:00Z"}


def test_signal_economics_yes_no_and_fee() -> None:
    yes = roi.signal_economics({"side": "yes", "resolution_result": "yes", "price_usd": 0.50,
                                "model_prob": 0.60}, fee_mode="taker-estimate")
    assert yes["win"] is True
    assert yes["gross_pc"] == 0.5
    assert yes["fee_pc"] == pytest.approx(0.0175)
    assert yes["net_pc"] == pytest.approx(0.4825)
    no = roi.signal_economics({"side": "no", "resolution_result": "no", "price_usd": 0.50,
                               "model_prob": 0.60}, fee_mode="none")
    assert no["win"] is True and no["model_side_prob"] == pytest.approx(0.40)
    loss = roi.signal_economics({"side": "yes", "resolution_result": "no", "price_usd": 0.50,
                                 "model_prob": 0.60}, fee_mode="none")
    assert loss["win"] is False and loss["net_pc"] == -0.5
    assert loss["roi_net_pct"] == -100.0


def test_dedup_earliest_and_raw_audit() -> None:
    rows = [
        _signal(2, "T", ts=20, price_usd=0.50),
        _signal(1, "T", ts=10, price_usd=0.40),
        _signal(3, "T", ts=30, price_usd=0.60),
        _signal(4, "T", ts=5, side="no"),
        _signal(5, "T", ts=5, strategy_id="OTHER"),
    ]
    kept, duplicates = roi._dedup(rows[:3])
    assert [r["id"] for r in kept] == [1]
    assert [r["id"] for r in duplicates] == [2, 3]
    roi._attach_raw_ids(rows[:3])
    assert kept[0]["raw_count"] == 3
    assert kept[0]["duplicate_signal_ids"] == [2, 3]
    assert len(roi._dedup(rows)[0]) == 3  # side and strategy remain distinct legs
    iso_rows = [
        _signal(8, "ISO", ts="2026-12-29T00:00:00Z", created_at=None),
        _signal(7, "ISO", ts="2026-12-28T23:59:59Z", created_at=None),
    ]
    assert roi._dedup(iso_rows)[0][0]["id"] == 7


def test_conflicting_resolutions_are_excluded(tmp_path: Path) -> None:
    db = tmp_path / "t.db"
    _make_db(db, [_signal(1, "T-CONFLICT")])
    archive = _resolutions(tmp_path / "res.jsonl", [
        {"ticker": "T-CONFLICT", "result": "yes"},
        {"ticker": "T-CONFLICT", "result": "no"},
    ])
    loaded = roi.load_inputs(db, archive, None, None)
    payload = roi.build_payload(loaded, fee_mode="none")
    assert payload["coverage"]["resolved_raw_signals"] == 0
    assert payload["coverage"]["excluded_resolution_conflicts"] == 1
    assert payload["resolution_conflicts"][0]["ticker"] == "T-CONFLICT"
    assert any(r["inclusion_status"] == "EXCLUDED_RESOLUTION_CONFLICT" for r in payload["signals"])


def test_official_final_conflict_is_not_silently_settled(tmp_path: Path) -> None:
    ticker = "KXNBAGAME-26DEC25PHILAL-LAL"
    db = tmp_path / "t.db"
    _make_db(db, [_signal(1, ticker)])
    archive = _resolutions(tmp_path / "res.jsonl", [{"ticker": ticker, "result": "yes"}])
    finals = _finals(tmp_path / "finals.csv", [{
        "game_id": "401909099", "league": "NBA", "home_abbr": "LAL", "away_abbr": "PHI",
        "home_score": 104, "away_score": 126, "verified_official_final": "true",
    }])
    payload = roi.build_payload(roi.load_inputs(db, archive, finals, None), fee_mode="none")
    assert payload["coverage"]["excluded_official_conflicts"] == 1
    assert payload["coverage"]["settled_deduped_signals"] == 0
    assert payload["signals"][0]["official_crosscheck"] == "conflict"


def _payload_fixture(tmp_path: Path) -> tuple[dict, dict, Path, Path, Path, Path]:
    signals = [
        _signal(1, "T-A", ts=10, price_usd=0.40, gates_passed=9),
        _signal(2, "T-A", ts=20, price_usd=0.50, gates_passed=8),
        _signal(3, "T-B", ts=30, side="no", price_usd=0.30, decision="REJECT", gates_passed=7),
        _signal(4, "T-C", ts=40, price_usd=0.20, decision="REJECT", gates_passed=6),
        _signal(5, "SYN-T", ts=50, market_source="SEED_SYNTHETIC", gates_passed=10),
    ]
    db = tmp_path / "t.db"
    _make_db(db, signals, trades=[
        {"id": 1, "signal_id": 1, "ticker": "T-A", "contracts": 2, "price_usd": 0.40,
         "status": "closed", "pnl_usd": 0.25},
        {"id": 2, "signal_id": 3, "ticker": "T-B", "contracts": 1, "price_usd": 0.30,
         "status": "executed", "pnl_usd": None},
    ])
    archive = _resolutions(tmp_path / "res.jsonl", [
        {"ticker": "T-A", "result": "yes"}, {"ticker": "T-B", "result": "yes"},
        {"ticker": "SYN-T", "result": "yes"},
    ])
    capture = _capture(tmp_path / "capture", [_capture_row("T-A", "Weather")])
    loaded = roi.load_inputs(db, archive, None, capture)
    payload = roi.build_payload(loaded, fee_mode="none")
    return payload, loaded, db, archive, capture, tmp_path


def test_payload_dedup_capture_demo_book_and_verification(tmp_path: Path) -> None:
    payload, loaded, db, archive, capture, root = _payload_fixture(tmp_path)
    assert payload["coverage"]["synthetic_excluded"] == 1
    assert payload["coverage"]["audit_rows"] == 5
    assert payload["coverage"]["audit_complete"] is True
    assert len({r["id"] for r in payload["signals"]}) == 5
    assert any(r["inclusion_status"] == "DUPLICATE_SETTLED" for r in payload["signals"])
    assert any(r["inclusion_status"] == "EXCLUDED_SYNTHETIC" for r in payload["signals"])
    assert payload["coverage"]["resolved_raw_signals"] == 3
    assert payload["coverage"]["settled_deduped_signals"] == 2
    assert payload["coverage"]["duplicate_settled_signals_removed"] == 1
    kept_a = next(r for r in payload["signals"] if r.get("id") == 1)
    assert kept_a["raw_count"] == 2 and kept_a["duplicate_signal_ids"] == [2]
    assert kept_a["category"] == "Weather" and kept_a["capture_matched"] is True
    assert payload["actual_demo_book"]["overall"]["n_recorded_exits"] == 1
    assert payload["actual_demo_book"]["status_counts"]["executed"] == 1
    assert any(r["inclusion_status"] == "UNRESOLVED" for r in payload["signals"])
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    again = roi.build_payload(roi.load_inputs(db, archive, None, capture), fee_mode="none")
    assert again["payload_sha256"] == payload["payload_sha256"]
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before

    md, js, csv_path = root / "out.md", root / "out.json", root / "out.csv"
    roi.write_outputs(payload, md, js, csv_path, generated_at="2026-12-29T00:00:00Z")
    assert roi.verify_outputs(payload, md, js, csv_path) == []
    assert roi.record_history(payload, root / "history.jsonl", "2026-12-29T00:00:00Z") is True
    assert roi.record_history(payload, root / "history.jsonl", "2026-12-29T00:00:01Z") is False
    history_rows = [json.loads(line) for line in (root / "history.jsonl").read_text().splitlines()]
    assert len(history_rows) == 1
    assert history_rows[0]["payload"] == payload

    document = json.loads(js.read_text())
    document["payload"]["baselines"]["ALL_deduped"]["net_usd_1contract_each"] = 999
    js.write_text(json.dumps(document))
    assert roi.verify_outputs(payload, md, js, csv_path)


def test_empty_inputs_render_and_verify(tmp_path: Path) -> None:
    db = tmp_path / "empty.db"
    _make_db(db, [])
    loaded = roi.load_inputs(db, None, None, None)
    payload = roi.build_payload(loaded, fee_mode="none")
    assert payload["baselines"]["ALL_deduped"]["confidence"] == "NO_EVIDENCE"
    assert payload["baselines"]["ALL_deduped"]["n_settled_deduped"] == 0
    md, js, csv_path = tmp_path / "empty.md", tmp_path / "empty.json", tmp_path / "empty.csv"
    roi.write_outputs(payload, md, js, csv_path, generated_at="2026-12-29T00:00:00Z")
    assert "NO_EVIDENCE" in md.read_text()
    assert "fees are disabled by --fee-mode none" in md.read_text()
    assert roi.verify_outputs(payload, md, js, csv_path) == []


def test_non_demo_signal_and_exit_are_excluded(tmp_path: Path) -> None:
    db = tmp_path / "non-demo.db"
    _make_db(db, [_signal(1, "REAL-SOURCE", market_source="kalshi_real", game_source="kalshi_real_event")])
    payload = roi.build_payload(roi.load_inputs(db, None, None, None), fee_mode="none")
    assert payload["signals"][0]["inclusion_status"] == "EXCLUDED_NON_DEMO"
    assert payload["coverage"]["non_demo_excluded"] == 1
    assert payload["coverage"]["demo_signal_rows"] == 0
    assert payload["coverage"]["settled_share_of_demo_raw"] is None
    assert payload["coverage"]["audit_complete"] is True
    book = roi._demo_book([
        {"id": 1, "source": "kalshi_real", "status": "closed", "pnl_usd": 100, "contracts": 1, "price_usd": 0.5},
        {"id": 2, "source": "kalshi_demo", "status": "closed", "pnl_usd": 0.25, "contracts": 1, "price_usd": 0.5},
    ])
    assert book["overall"]["n_recorded_exits"] == 1
    assert book["overall"]["recorded_pnl_usd"] == 0.25
    assert book["status_counts"] == {"closed": 1}


def test_invalid_unresolved_leg_is_audited_not_dropped(tmp_path: Path) -> None:
    db = tmp_path / "invalid.db"
    _make_db(db, [_signal(1, "BAD-PRICE", price_usd=0.0)])
    payload = roi.build_payload(roi.load_inputs(db, None, None, None), fee_mode="none")
    assert payload["coverage"]["excluded_invalid_price_or_side"] == 1
    assert payload["coverage"]["audit_complete"] is True
    assert payload["signals"][0]["inclusion_status"] == "EXCLUDED_INVALID_PRICE_OR_SIDE"


def test_game_source_synthetic_is_excluded_even_with_demo_market(tmp_path: Path) -> None:
    db = tmp_path / "game-source.db"
    _make_db(db, [_signal(1, "REAL-MARKET", market_source="kalshi_demo", game_source="SEED_SYNTHETIC")])
    payload = roi.build_payload(roi.load_inputs(db, None, None, None), fee_mode="none")
    assert payload["coverage"]["synthetic_excluded"] == 1
    assert payload["signals"][0]["inclusion_status"] == "EXCLUDED_SYNTHETIC"


def test_same_game_dependence_diagnostic() -> None:
    rows = [
        {"id": 1, "game_id": "G1", "ticker": "A", "win": True, "net_pc": 0.5},
        {"id": 2, "game_id": "G1", "ticker": "B", "win": False, "net_pc": -0.5},
        {"id": 3, "game_id": "G2", "ticker": "A", "win": False, "net_pc": -0.5},
        {"id": 4, "game_id": "G2", "ticker": "B", "win": True, "net_pc": 0.5},
    ]
    diagnostic = roi.dependence_diagnostics(rows)
    assert diagnostic["multi_leg_games"] == 2
    assert diagnostic["two_leg_games"] == 2
    assert diagnostic["paired_leg_combinations"] == 2
    assert diagnostic["opposite_outcome_pairs"] == 2
    assert diagnostic["opposite_outcome_pair_rate"] == 1.0
    assert diagnostic["canonical_ticker_pair_win_correlation"] == -1.0
    assert roi.dependence_diagnostics([])["canonical_ticker_pair_win_correlation"] is None


def test_tick_fields_ignore_dead_books_and_measure_moves() -> None:
    def tick(ts: float, mid: float | None) -> dict:
        return {"ts": ts, "yes_bid": 0.1 if mid is not None else 0.0,
                "yes_ask": 0.9 if mid is not None else 1.0, "yes_mid": mid, "last_price": mid}
    row = {"ts": 1000}
    fields = roi._tick_fields(row, [tick(900, 0.40), tick(1000, 0.50), tick(1100, None), tick(1200, 0.30)],
                              {"detected_at": "1970-01-01T00:20:00Z"})
    assert fields["large_move_10c_count"] == 1
    assert fields["max_abs_move_10c"] == pytest.approx(0.20)
    assert fields["valid_quote_count"] == 2
    assert fields["holding_hours"] == pytest.approx(200 / 3600, abs=5e-6)


def test_cli_verify_read_only_and_tamper_exit(tmp_path: Path) -> None:
    payload, _loaded, db, archive, capture, root = _payload_fixture(tmp_path)
    md, js, csv_path = root / "cli.md", root / "cli.json", root / "cli.csv"
    args = ["--db", str(db), "--resolutions", str(archive), "--finals", "none",
            "--capture-dir", str(capture), "--fee-mode", "none", "--out-md", str(md),
            "--out-json", str(js), "--out-csv", str(csv_path)]
    assert roi.main(args) == 0
    assert roi.main(args + ["--verify"]) == 0
    js.write_text(js.read_text().replace('"n_settled_deduped": 2', '"n_settled_deduped": 99', 1))
    assert roi.main(args + ["--verify"]) == 1
