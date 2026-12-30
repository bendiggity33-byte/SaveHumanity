"""Regression tests: live-tracker TRACKED_TICKERS handling and null-pnl crash."""
import pytest

from savehumanity import analysis
from savehumanity.tracked_tickers import TrackedTickersError, main, parse_tracked_tickers


@pytest.mark.parametrize("raw", [None, "", "   ", "\n\t", ",,  ,"])
def test_empty_or_missing_tickers_yield_no_tickers(raw):
    assert parse_tracked_tickers(raw) == []


def test_valid_tickers_are_normalised_and_deduplicated():
    assert parse_tracked_tickers("kxnba-a  KXNBA-A, KXNFL-B\nKXNFL-B") == ["KXNBA-A", "KXNFL-B"]


@pytest.mark.parametrize("bad", ["KX;rm", "$(whoami)", "A", "KX NBA\"x", "a'b", "x" * 200])
def test_malformed_tokens_are_rejected(bad):
    with pytest.raises(TrackedTickersError):
        parse_tracked_tickers(bad)


def test_too_many_tickers_rejected():
    raw = " ".join(f"KXT-{i:04d}" for i in range(51))
    with pytest.raises(TrackedTickersError):
        parse_tracked_tickers(raw)


def test_cli_empty_env_writes_zero_count(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACKED_TICKERS_RAW", "")
    out = tmp_path / "gh_out"
    assert main(["--github-output", str(out)]) == 0
    assert out.read_text() == "count=0\ntickers=\n"


def test_cli_invalid_env_fails_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACKED_TICKERS_RAW", "$(curl evil)")
    out = tmp_path / "gh_out"
    assert main(["--github-output", str(out)]) == 2
    assert not out.exists() or out.read_text() == ""


def test_summarise_survives_null_pnl_records():
    """A record with pnl=None (or absent) must not crash aggregation."""
    records = [
        {"strategy_id": "S1", "decision": "TRADE", "pnl": None, "ev_per_contract": 0.02},
        {"strategy_id": "S1", "decision": "TRADE", "ev_per_contract": 0.01},
        {"strategy_id": "S2", "decision": "TRADE", "pnl": {"settled": True, "pnl_dollars": 1.0,
                                                          "roi": 0.5}, "contracts": 2,
                                                   "price_dollars": 0.5, "ev_per_contract": 0.0},
    ]
    result = analysis.analyse_trades(records)
    assert result["total_evaluations"] == 3
