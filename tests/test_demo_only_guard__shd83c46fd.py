"""Regression tests for the two-key demo-only order gate (session sh_d83c46fd).

Complements ``tests/test_demo_safety_invariants__sh322a3fd6.py`` (PR #367),
which pins two of the four quadrants of the ``place_order`` gate:

    policy True  + opt-in False -> refused
    policy True  + opt-in True  -> allowed

This file pins the two quadrants that were NOT covered anywhere, plus the
invariants the whole README rests on:

    policy False + opt-in False -> allowed   (the real demo path — must not be
                                              blocked; a naive "fix" gets this
                                              wrong and silently stops every
                                              demo cycle)
    policy False + opt-in True  -> refused   (an opt-in must not outrun a
                                              project policy that forbids real
                                              money; this quadrant was the one
                                              left open before reconciliation)

Review history recorded here so the reasoning is not lost: this session first
read ``if ALLOW_REAL_MONEY and not self.allow_live_trading`` as unreachable dead
code and inverted it. That broke PR #367's test, which shows the original
condition was deliberate — half of a two-key design, simply untested in its
False-flag state. The reconciled gate (``policy != opt-in`` -> refuse) keeps
PR #367's contract exactly and closes the uncovered quadrant.

Offline only: mock transport, no network, no secrets, no real host.
"""
from __future__ import annotations

import pytest

import savehumanity.config as config
import savehumanity.kalshi_client as kc_module
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport

DEMO_URL = "https://demo-api.kalshi.co/trade-api/v2"


def _kw(**over):
    kw = dict(ticker="KXNBAGAME-26JAN01AAA-BBB", action="buy", side="yes",
              count=5, yes_price_cents=50, client_order_id="two-key-1")
    kw.update(over)
    return kw


def test_policy_constant_is_hard_disabled():
    """The documented invariant: the flag is False, not merely unset."""
    assert config.ALLOW_REAL_MONEY is False


def test_quadrant_policy_false_optin_false_proceeds():
    """The normal demo path must NOT be refused.

    Guarding against the naive fix: refusing ``allow_live_trading=False`` would
    look like added safety while silently halting every scheduled demo cycle.
    """
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport)
    assert kc_module.ALLOW_REAL_MONEY is False and client.allow_live_trading is False
    assert client.place_order(**_kw())["order"]["status"] == "resting"
    assert [c[0] for c in transport.calls] == ["POST"]


def test_quadrant_policy_false_optin_true_is_refused(monkeypatch):
    """NEW coverage: a per-client live opt-in cannot outrun project policy.

    This is the quadrant the pre-reconciliation form left open, and the reason
    the gate was reconciled rather than simply reverted.
    """
    monkeypatch.setattr(kc_module, "ALLOW_REAL_MONEY", False)
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport,
                          allow_live_trading=True)
    with pytest.raises(KalshiError) as exc:
        client.place_order(**_kw(client_order_id="must-not-send"))
    assert "BOTH keys" in str(exc.value)
    assert not [c for c in transport.calls if c[0] == "POST"], \
        "refusal must happen before the transport sees an order"


def test_quadrant_policy_true_optin_false_is_refused(monkeypatch):
    """PR #367's 'locked' case, re-pinned here so the contract is documented
    in one place."""
    monkeypatch.setattr(kc_module, "ALLOW_REAL_MONEY", True)
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport)
    with pytest.raises(KalshiError):
        client.place_order(**_kw(client_order_id="gate-must-not-send"))
    assert transport.calls == []


def test_quadrant_policy_true_optin_true_proceeds(monkeypatch):
    """PR #367's 'unlocked' case: proves the refusals above come from the gate
    and not from the mock."""
    monkeypatch.setattr(kc_module, "ALLOW_REAL_MONEY", True)
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport,
                          allow_live_trading=True)
    resp = client.place_order(**_kw(client_order_id="gate-demo-ok"))
    assert resp["order"]["client_order_id"] == "gate-demo-ok"
    assert [c[0] for c in transport.calls] == ["POST"]


def test_gate_reads_the_module_global_so_it_is_monkeypatchable():
    """The gate must resolve ALLOW_REAL_MONEY at call time from the module
    namespace; a captured copy would make it untestable and un-flippable."""
    import inspect
    src = inspect.getsource(KalshiClient.place_order)
    assert "ALLOW_REAL_MONEY" in src
    assert "self.allow_live_trading" in src


@pytest.mark.parametrize("mutated", [
    "https://api.elections.kalshi.com/trade-api/v2",
    "https://external-api.kalshi.com/trade-api/v2",
    "https://demo-api.kalshi.co.evil.invalid/trade-api/v2",
])
def test_mutating_bases_after_construction_still_refuses_the_order(mutated):
    """Defense in depth: the order boundary revalidates both anchors, so a
    client patched after construction can never send to a live/lookalike host.
    """
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport)
    client.trade_base_url = mutated
    client.base_url = mutated
    with pytest.raises(KalshiError):
        client.place_order(**_kw(client_order_id="must-not-send-2"))
    assert not [c for c in transport.calls if c[0] == "POST"]


def test_gate_does_not_depend_on_key_material():
    """The refusal is a policy check, not an auth failure: it must fire for a
    client with no credentials at all."""
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport,
                          allow_live_trading=True)
    assert client.key_id is None and client._signer is None
    with pytest.raises(KalshiError):
        client.place_order(**_kw(client_order_id="anon-no-send"))
    assert not [c for c in transport.calls if c[0] == "POST"]
