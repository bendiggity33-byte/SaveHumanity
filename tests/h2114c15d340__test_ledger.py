"""Tests for the tamper-evident ledger."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hf6e67a8939c__ledger import (
    append_record,
    fingerprints,
    load_ledger,
    publish_pick_hash,
    settle_record,
    verify_chain,
)


def test_chain_grows_and_verifies(tmp_path):
    p = tmp_path / "ledger.json"
    append_record(p, {"type": "trade", "game_id": "G1", "fingerprint": "abc"})
    append_record(p, {"type": "trade", "game_id": "G2", "fingerprint": "def"})
    v = verify_chain(p)
    assert v["ok"] is True
    assert v["checked"] == 2
    assert len(load_ledger(p)) == 2


def test_tampering_is_detected(tmp_path):
    p = tmp_path / "ledger.json"
    append_record(p, {"type": "trade", "game_id": "G1", "market_price": 0.5})
    raw = p.read_text().replace('"market_price":0.5', '"market_price":0.9')
    p.write_text(raw)
    v = verify_chain(p)
    assert v["ok"] is False
    assert v["broken_at"] == 0


def test_pick_hash_published_before_tip(tmp_path):
    p = tmp_path / "ledger.json"
    rec = publish_pick_hash(p, {"game_id": "G1", "side": "yes"})
    assert rec["published_before_tip"] is True
    assert len(rec["hash"]) == 64


def test_settlement_keeps_visible_stamp(tmp_path):
    p = tmp_path / "ledger.json"
    pick = publish_pick_hash(p, {"game_id": "G1"})
    s = settle_record(p, pick["hash"], outcome="yes", official_source="official_scoreboard",
                      final_score="112-104", pnl_usd=12.5)
    assert s["pick_hash"] == pick["hash"]
    assert "official_scoreboard" in s["settlement_stamp"]
    assert verify_chain(p)["ok"] is True


def test_fingerprints_collected_for_duplicate_prevention(tmp_path):
    p = tmp_path / "ledger.json"
    append_record(p, {"type": "trade", "fingerprint": "aaa"})
    append_record(p, {"type": "trade", "fingerprint": "bbb"})
    assert fingerprints(p) == {"aaa", "bbb"}
