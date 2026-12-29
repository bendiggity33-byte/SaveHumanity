"""Regression tests for the demo-only order boundary (session sh_d83c46fd).

Why these exist. ``KalshiClient.place_order`` carried the project's headline
safety claim — "real-money trading is hard-disabled in code
(``ALLOW_REAL_MONEY = False``)" — but the guard that claimed it was

    if ALLOW_REAL_MONEY and not self.allow_live_trading: raise ...

``ALLOW_REAL_MONEY`` is ``False``, so ``False and ...`` is always ``False``:
the branch was unreachable and no test covered it (``grep`` for the message in
``tests/`` returned nothing). The condition was also inverted relative to its
own message — the only world in which it *could* fire is one where policy says
real money IS allowed, where it would then refuse *demo* orders.

Fixed to fail closed on the caller's live-trading opt-in while policy forbids
real money. These tests pin both halves of the contract, because each half is
broken by a different naive "fix":

  * flip it back and the guard is dead code again (false assurance in README),
  * invert it the other way and every demo order is silently refused,
    breaking the whole pipeline while looking "safer".

The demo host allowlist remains the hard boundary either way; these tests also
re-prove that mutating the client after construction cannot route an order off
demo hosts. Offline only: mock transport, no network, no secrets, no real host.
"""
from __future__ import annotations

import pytest

import savehumanity.config as config
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport

DEMO_URL = "https://demo-api.kalshi.co/trade-api/v2"


def _order_kwargs(**over):
    kw = dict(ticker="KXNBAGAME-26JAN01AAA-BBB", action="buy", side="yes",
              count=5, yes_price_cents=50, client_order_id="safety-1")
    kw.update(over)
    return kw


def test_policy_constant_is_hard_disabled():
    """The documented invariant the whole README depends on."""
    assert config.ALLOW_REAL_MONEY is False


def test_demo_order_still_proceeds_by_default():
    """Demo trading must NOT be blocked by the real-money guard.

    This is the direction a naive fix gets wrong: making the guard refuse
    ``allow_live_trading=False`` (the default) would silently stop every demo
    cycle while appearing to add a safety check.
    """
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport)
    assert client.allow_live_trading is False
    resp = client.place_order(**_order_kwargs())
    assert resp["order"]["status"] == "resting"
    assert [c[0] for c in transport.calls] == ["POST"]


def test_live_trading_opt_in_is_refused_while_policy_forbids_real_money():
    """The guard must actually be live now: opting into live trading while
    ALLOW_REAL_MONEY is False is a hard refusal, sent before any request."""
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport,
                          allow_live_trading=True)
    with pytest.raises(KalshiError) as exc:
        client.place_order(**_order_kwargs(client_order_id="must-not-send"))
    assert "ALLOW_REAL_MONEY=False" in str(exc.value)
    assert "demo-only" in str(exc.value)
    assert not [c for c in transport.calls if c[0] == "POST"], \
        "refusal must happen before any order reaches the transport"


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
        client.place_order(**_order_kwargs(client_order_id="must-not-send-2"))
    assert not [c for c in transport.calls if c[0] == "POST"]


def test_guard_does_not_depend_on_key_material():
    """The refusal is a policy check, not an auth failure: it must fire for a
    client with no credentials at all (and never log key material).
    """
    transport = MockKalshiTransport()
    client = KalshiClient(base_url=DEMO_URL, transport=transport,
                          allow_live_trading=True)
    assert client.key_id is None and client._signer is None
    with pytest.raises(KalshiError):
        client.place_order(**_order_kwargs(client_order_id="anon-no-send"))
    assert not [c for c in transport.calls if c[0] == "POST"]
