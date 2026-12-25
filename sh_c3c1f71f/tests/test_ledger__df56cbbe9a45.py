import json

from sh_c3c1f71f.ledger import Ledger, settlement_stamp


def _pick(ticker="KXTEST-1", close_s=9999999999):
    return {"ticker": ticker, "side": "yes", "price_c": 40,
            "reasoning": "test pick", "gate_results": [{"gate": "x", "passed": True}],
            "p_power": 0.6, "p_market_anchored": 0.55,
            "sizing": {"units": 1, "contracts": 25}, "market_close_s": close_s,
            "pnl_c": None}


def test_chain_verify_ok(tmp_path):
    led = Ledger(ledger_dir=str(tmp_path))
    p = led.seal_pick(_pick())
    led.settle("KXTEST-1", "yes", "unit-test", realized_pnl_c=1500)
    v = led.verify_chain()
    assert v["chain_ok"] and v["tamper_free"] and v["records"] == 2


def test_tamper_detected(tmp_path):
    led = Ledger(ledger_dir=str(tmp_path))
    led.seal_pick(_pick())
    # tamper: rewrite the payload in place
    with open(led.path) as f:
        lines = f.read().splitlines()
    rec = json.loads(lines[0])
    rec["payload"]["price_c"] = 10
    lines[0] = json.dumps(rec, sort_keys=True)
    with open(led.path, "w") as f:
        f.write("\n".join(lines) + "\n")
    v = led.verify_chain()
    assert not v["chain_ok"] and v["breaks"]


def test_sealed_before_close_violation(tmp_path):
    led = Ledger(ledger_dir=str(tmp_path))
    # market closed long ago -> sealing now violates pre-tip rule
    led.seal_pick(_pick(close_s=1000))
    v = led.verify_chain()
    assert not v["tamper_free"] and v["sealed_before_close_violations"]


def test_settlement_stamp_visible(tmp_path):
    led = Ledger(ledger_dir=str(tmp_path))
    led.seal_pick(_pick())
    stamp = settlement_stamp(led.verify_chain())
    assert stamp.startswith("SETTLEMENT STAMP: ledger verified tamper-free")


def test_preregistration_freeze_and_tamper(tmp_path, monkeypatch):
    from sh_c3c1f71f import strategy as strategy_mod
    import os
    monkeypatch.setattr(strategy_mod, "PREREG_DIR",
                        os.path.join(str(tmp_path), "prereg"))
    s = {"id": "TEST-S1", "name": "t", "event_type": "generic",
         "signal": "sig", "entry_thresholds": {"a": 1},
         "exit_rules": "hold", "universe": "u",
         "settlement_rule": "official result", "sizing": "1u"}
    r1 = strategy_mod.freeze_preregistration(s)
    assert r1["ok"] and not r1["already_frozen"]
    r2 = strategy_mod.freeze_preregistration(s)
    assert r2["ok"] and r2["already_frozen"]
    s2 = dict(s)
    s2["signal"] = "changed signal"
    r3 = strategy_mod.freeze_preregistration(s2)
    assert not r3["ok"] and r3.get("tamper")
    assert strategy_mod.verify_preregistrations()["ok"] == 1
