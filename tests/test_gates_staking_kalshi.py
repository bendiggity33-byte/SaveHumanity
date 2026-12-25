import base64
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, rsa

from savehumanity.config import Config
from savehumanity.kalshi_client import (KalshiClient, KalshiError,
                                        MockKalshiTransport, load_signer)
from savehumanity.staking import (client_order_id, contracts_for_units,
                                  ev_per_contract, kelly_fraction,
                                  units_for_trade)
from savehumanity.validation import decision_from_gates, evaluate_gates

CFG = Config()


def _gates(**over):
    kw = dict(cfg=CFG, freshness_hours={"schedule": 1, "injuries": 1, "stats": 10, "market": 0.1},
              provenance_ok=True, ev_usd=0.10, disagreement=0.05, luck_z_abs=0.5,
              n_sims=20000, mc_stderr=0.003, injury_swing=0.03,
              relied_player_out_unpriced=False, spread_usd=0.04, open_interest=500,
              exposure_after_fraction=0.05, units_planned=2, units_used_today=2,
              duplicate_open_order=False)
    kw.update(over)
    return evaluate_gates(**kw)


def test_always_ten_gates_and_bet_rule():
    gates = _gates()
    assert len(gates) == 10
    d = decision_from_gates(gates, CFG)
    assert d["decision"] == "BET" and d["n_pass"] == 10


def test_hard_gate_blocks_despite_9_of_10():
    gates = _gates(provenance_ok=False)  # 9/10 but PROVENANCE hard-fails
    d = decision_from_gates(gates, CFG)
    assert d["decision"] == "REJECT" and d["hard_ok"] is False


def test_seed_like_signal_rejected_with_reasons():
    gates = _gates(provenance_ok=False, ev_usd=-0.02, disagreement=0.30)
    d = decision_from_gates(gates, CFG)
    assert d["decision"] == "REJECT"
    assert "PROVENANCE" in d["reason"] and "EDGE_EV" in d["reason"] and "AGREEMENT" in d["reason"]


def test_ev_and_kelly():
    assert ev_per_contract(0.65, 0.50) > 0.12
    assert ev_per_contract(0.45, 0.50) < 0
    assert kelly_fraction(0.65, 0.50) > 0
    assert kelly_fraction(0.40, 0.50) == 0.0


def test_unit_ladder_disagreement_destakes():
    # edge_pct=0.12 -> 1+floor(2.4)=3 units before disagreement penalty (unsaturated)
    strong = units_for_trade(p_final=0.56, price_usd=0.50, disagreement=0.02)
    shaky = units_for_trade(p_final=0.56, price_usd=0.50, disagreement=0.25)
    assert strong["units"] > shaky["units"] >= 0
    assert units_for_trade(p_final=0.45, price_usd=0.50, disagreement=0.0)["units"] == 0
    assert contracts_for_units(2, 10.0, 0.50) == 40
    assert contracts_for_units(0, 10.0, 0.50) == 0


def test_client_order_id_stable():
    assert client_order_id("S", "K|G|yes") == client_order_id("S", "K|G|yes")
    assert client_order_id("S", "K|G|yes") != client_order_id("S", "K2|G|yes")


def _ed_pem():
    k = ed25519.Ed25519PrivateKey.generate()
    return k.public_key(), k.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()).decode()


def test_ed25519_signing_headers():
    pub, pem = _ed_pem()
    client = KalshiClient(key_id="test-key", private_key_pem=pem,
                          transport=MockKalshiTransport())
    client.get_balance()  # exercises signing path via transport capture
    _, _, headers, _ = client.transport.calls[-1]
    assert headers["KALSHI-ACCESS-KEY"] == "test-key"
    sig = base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"])
    # Kalshi signs the full path incl. /trade-api/v2 (docs: API Keys)
    msg = f'{headers["KALSHI-ACCESS-TIMESTAMP"]}GET/trade-api/v2/portfolio/balance'.encode()
    pub.verify(sig, msg)  # raises if signature invalid


def test_rsa_signer_also_supported():
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = k.private_bytes(serialization.Encoding.PEM,
                          serialization.PrivateFormat.PKCS8,
                          serialization.NoEncryption()).decode()
    sign = load_signer(pem)
    assert len(base64.b64decode(sign(b"hello"))) == 256  # 2048-bit RSA signature


def test_non_demo_host_refused():
    with pytest.raises(KalshiError):
        KalshiClient(base_url="https://api.elections.kalshi.com/trade-api/v2",
                     transport=MockKalshiTransport())


def test_mock_order_idempotent_no_duplicates():
    t = MockKalshiTransport()
    c = KalshiClient(transport=t)
    r1 = c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=10,
                       yes_price_cents=50, client_order_id="abc-1")
    r2 = c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=10,
                       yes_price_cents=50, client_order_id="abc-1")
    assert r1["order"]["order_id"] == r2["order"]["order_id"]
    assert len(t.orders) == 1 and r2.get("duplicate_prevented") is True


def test_order_validation():
    c = KalshiClient(transport=MockKalshiTransport())
    with pytest.raises(KalshiError):
        c.place_order(ticker="X", action="buy", side="yes", count=1,
                      yes_price_cents=150, client_order_id="z")
    with pytest.raises(KalshiError):
        c.place_order(ticker="X", action="hold", side="yes", count=1,
                      yes_price_cents=50, client_order_id="z")


def test_auth_check_readonly_via_mock():
    c = KalshiClient(transport=MockKalshiTransport(balance_cents=12345))
    out = c.auth_check()
    assert out["authenticated"] is True
    assert out["balance"]["balance"] == 12345
    assert all(m == "GET" for m, *_ in c.transport.calls)  # never POSTs
