import json
import os

from sh_14e309be import reportgen as rg
from sh_14e309be import uids


def test_report_contains_all_sections():
    text = rg.build_report()
    for header in ("# Verified Arena", "## 1. Verification coverage",
                   "## 2. Arena table (NBA)", "## 3. Arena table (NFL)",
                   "## 4. Renames", "## 5. Delta",
                   "## 6. ESPN endpoint registry", "## 7. Sources",
                   "## 8. Flagged for review"):
        assert header in text, header
    assert "Mortgage Matchup Center" in text
    assert "Reliant Stadium" in text
    assert "Highmark Stadium" in text
    assert text.count("wrong venue") + text.count("WRONG VENUE") >= 2


def test_report_row_counts_match_tables():
    from sh_14e309be import arena_table
    text = rg.build_report()
    nba_abbrs = {r[1] for r in arena_table.ROWS if r[0] == "NBA"}
    nfl_abbrs = {r[1] for r in arena_table.ROWS if r[0] == "NFL"}
    nba_rows = nfl_rows = 0
    in_nba_table = in_nfl_table = False
    for line in text.splitlines():
        if line.startswith("## 2."):
            in_nba_table, in_nfl_table = True, False
        elif line.startswith("## 3."):
            in_nba_table, in_nfl_table = False, True
        elif line.startswith("## "):
            in_nba_table = in_nfl_table = False
        elif line.startswith("| ") and " | " in line and "---" not in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 7 and cells[0] in nba_abbrs and in_nba_table:
                nba_rows += 1
            elif len(cells) >= 7 and cells[0] in nfl_abbrs and in_nfl_table:
                nfl_rows += 1
    assert nba_rows == 30
    assert nfl_rows == 32


def test_export_writes_hashed_artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(rg, "REPORTS_DIR", str(tmp_path))
    csv_p, json_p, reg_p = rg.export_data()
    for p in (csv_p, json_p, reg_p):
        assert os.path.exists(p)
        assert uids.is_hashed_name(os.path.basename(p))
    with open(json_p, encoding="utf-8") as fh:
        data = json.load(fh)
    assert len(data["rows"]) == 62
    with open(reg_p, encoding="utf-8") as fh:
        reg = json.load(fh)
    assert reg["summary"]["total"] >= 15
    # Clean up so the committed artifacts come from a real run, not tests.
    for p in (csv_p, json_p, reg_p):
        os.remove(p)


def test_write_report_hashed_name(tmp_path, monkeypatch):
    monkeypatch.setattr(rg, "REPORTS_DIR", str(tmp_path))
    path = rg.write_report()
    assert uids.is_hashed_name(os.path.basename(path))
    os.remove(path)
