"""Ledger: pre-registration freeze, hash chain, tamper detection, settlement."""
import json
from pathlib import Path

import pytest

from sh_arena8804f45e.ledger import (Ledger, freeze_preregistration, preregistration_ok,
                                 verify_pick_hash, sha)


def test_preregistration_frozen_and_idempotent(tmp_path):
    p1 = freeze_preregistration("S1", "sig", {"e": 0.04}, ["NBA"], "official final",
                                tmp_path)
    body = p1.read_text()
    p2 = freeze_preregistration("S1", "sig", {"e": 0.04}, ["NBA"], "official final",
                                tmp_path)
    assert p1 == p2 and p2.read_text() == body
    assert preregistration_ok("S1", tmp_path)
    assert not preregistration_ok("NOPE", tmp_path)


def test_frozen_preregistration_is_never_overwritten(tmp_path):
    p1 = freeze_preregistration("S1", "sig", {"e": 0.04}, ["NBA"], "official", tmp_path)
    before = p1.read_text()
    # even a *changed* definition must not overwrite a frozen file
    p2 = freeze_preregistration("S1", "different", {"e": 0.9}, ["NFL"], "other", tmp_path)
    assert p2 == p1 and p2.read_text() == before
    assert len(list(tmp_path.glob("prereg__*.json"))) == 1


def test_preregistration_rejects_incomplete(tmp_path):
    with pytest.raises(ValueError):
        freeze_preregistration("S1", "", {}, [], "", tmp_path)


def test_chain_grows_and_verifies(tmp_path):
    led = Ledger.open(tmp_path / "l.jsonl")
    led.publish_pick({"ticker": "T", "side": "yes", "price": 55})
    led.publish_pick({"ticker": "U", "side": "no", "price": 40})
    v = led.verify()
    assert v["ok"] and v["length"] == 2 and v["head"] != "0" * 64


def test_tamper_detected(tmp_path):
    p = tmp_path / "l.jsonl"
    led = Ledger.open(p)
    led.publish_pick({"ticker": "T", "price": 55})
    led.publish_pick({"ticker": "U", "price": 40})
    lines = p.read_text().splitlines()
    rec = json.loads(lines[0])
    rec["payload"]["price"] = 5           # tamper
    lines[0] = json.dumps(rec)
    p.write_text("\n".join(lines) + "\n")
    assert Ledger.open(p).verify()["ok"] is False


def test_deleted_block_breaks_chain(tmp_path):
    p = tmp_path / "l.jsonl"
    led = Ledger.open(p)
    for i in range(3):
        led.publish_pick({"i": i})
    lines = p.read_text().splitlines()
    p.write_text(lines[0] + "\n" + lines[2] + "\n")
    assert Ledger.open(p).verify()["ok"] is False


def test_pick_hash_matches_published(tmp_path):
    led = Ledger.open(tmp_path / "l.jsonl")
    pick = {"ticker": "T", "side": "yes", "price": 55}
    pub = led.publish_pick(pick)
    assert verify_pick_hash(pick, pub["pick_hash"])
    assert not verify_pick_hash({**pick, "price": 56}, pub["pick_hash"])


def test_settlement_appends_stamp_and_keeps_chain(tmp_path):
    led = Ledger.open(tmp_path / "l.jsonl")
    pick = {"ticker": "T", "side": "yes"}
    pub = led.publish_pick(pick)
    res = led.settle(pub["pick_hash"], "win", {"home": 110, "away": 100,
                                               "verified": True})
    assert res["verified_chain"] and res["settlement_stamp"]
    assert Ledger.open(tmp_path / "l.jsonl").verify()["ok"]


def test_settlement_rejects_invalid_resolution(tmp_path):
    led = Ledger.open(tmp_path / "l.jsonl")
    with pytest.raises(ValueError):
        led.settle("h", "maybe", {})
