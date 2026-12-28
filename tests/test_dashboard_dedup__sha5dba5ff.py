"""Regression test for issue #188: dashboard headline table deduplicates simulations by game_id."""
from __future__ import annotations

import json
from pathlib import Path

from savehumanity.config import Config
from savehumanity.dashboard import generate_dashboard
from savehumanity.db import connect


def test_headline_table_deduplicates_simulations_by_game_id(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    cfg = Config()
    # Insert 2 rounds of the same 2 games (simulating repeated pipeline runs).
    for round_idx, disagreement in enumerate([0.05, 0.12]):
        for gid in ["SEED-NBA-20261226-AUR-EMP", "SEED-NFL-20261227-MTN-SUM"]:
            conn.execute(
                "INSERT INTO simulations "
                "(game_id, ts, estimator_a_home_win, estimator_b_home_win, disagreement, "
                " blended_home_win, market_home_win, final_home_win) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (gid, 1700000000 + round_idx, 0.55, 0.55 + disagreement, disagreement, 0.58, 0.56, 0.57),
            )
    conn.commit()

    out_dir = tmp_path / "docs"
    generate_dashboard(conn, cfg, out_dir)

    index_html = (out_dir / "index.html").read_text(encoding="utf-8")
    assert index_html.count("SEED-NBA-20261226-AUR-EMP") == 1
    assert index_html.count("SEED-NFL-20261227-MTN-SUM") == 1
    # Latest round's disagreement (0.12) must be kept, not the stale 0.05 row.
    assert "0.12" in index_html
    assert "0.05" not in index_html

    data = json.loads((out_dir / "dashboard_data.json").read_text(encoding="utf-8"))
    gids = [s["game_id"] for s in data["latest_sims"]]
    assert len(gids) == 2
    assert len(set(gids)) == 2
    assert all(s["disagreement"] == 0.12 for s in data["latest_sims"])
