"""Offline tests for the primary-source Kalshi fee schedule (sh22b68fa5).

Anchors are the printed "General Trading Fees Table" in
https://kalshi.com/docs/kalshi-fee-schedule.pdf (effective 2026-07-07),
fee column for 100 contracts. The PDF prints whole cents, so the module's
centicent result is compared after the same whole-cent round-up.
"""
from decimal import Decimal

import pytest

from savehumanity.kalshi_fees__sh22b68fa5 import (
    CENTICENT,
    ceil_to_cent,
    fill_fee_usd,
    maker_fee_usd,
    net_binary_pnl,
    taker_fee_usd,
)

# (price of 1 contract, fee for 100 contracts as printed in the PDF)
PDF_TABLE_100 = [
    ("0.05", "0.34"), ("0.10", "0.63"), ("0.15", "0.90"), ("0.20", "1.12"),
    ("0.25", "1.32"), ("0.30", "1.47"), ("0.35", "1.60"), ("0.40", "1.68"),
    ("0.45", "1.74"), ("0.50", "1.75"), ("0.55", "1.74"), ("0.60", "1.68"),
    ("0.65", "1.60"), ("0.70", "1.47"), ("0.75", "1.32"), ("0.80", "1.12"),
    ("0.85", "0.90"), ("0.90", "0.63"), ("0.95", "0.34"), ("0.99", "0.07"),
]


@pytest.mark.parametrize("price,printed", PDF_TABLE_100)
def test_matches_printed_table_for_100_contracts(price, printed):
    fee = taker_fee_usd(price, 100)
    assert ceil_to_cent(fee) == Decimal(printed)


def test_single_contract_rows_match_printed_table():
    # PDF: 1 contract at $0.50 pays $0.02; at $0.99 pays $0.01; at $0.01 pays $0.01.
    assert ceil_to_cent(taker_fee_usd("0.50", 1)) == Decimal("0.02")
    assert ceil_to_cent(taker_fee_usd("0.99", 1)) == Decimal("0.01")
    assert ceil_to_cent(taker_fee_usd("0.01", 1)) == Decimal("0.01")


def test_centicent_round_up_example():
    # 7 contracts at 33c: raw 0.108339 -> round up to the centicent -> 0.1084
    assert taker_fee_usd("0.33", 7) == Decimal("0.1084")


def test_exact_50c_hundred_contracts_is_1_75():
    assert taker_fee_usd("0.50", 100) == Decimal("1.7500")


def test_fee_is_symmetric_around_fifty_cents():
    for p in ("0.05", "0.13", "0.27", "0.41"):
        q = str(Decimal("1") - Decimal(p))
        assert taker_fee_usd(p, 250) == taker_fee_usd(q, 250)


def test_round_up_never_below_raw_and_within_one_centicent():
    for cents in range(1, 100):
        p = Decimal(cents) / Decimal(100)
        for c in (1, 3, 17, 125, 500):
            raw = Decimal("0.07") * c * p * (1 - p)
            fee = taker_fee_usd(p, c)
            assert fee >= raw
            assert fee - raw < CENTICENT
            assert fee == fee.quantize(CENTICENT)


def test_maker_is_quarter_of_taker_before_rounding_when_multiplier_one():
    # 100 contracts at 50c: taker 1.75, maker 0.4375 (no rounding needed)
    assert taker_fee_usd("0.50", 100, 1) == Decimal("1.7500")
    assert maker_fee_usd("0.50", 100, 1) == Decimal("0.4375")


def test_maker_default_multiplier_is_zero_and_taker_default_is_one():
    assert maker_fee_usd("0.50", 100) == Decimal("0.0000")
    assert taker_fee_usd("0.50", 100) == Decimal("1.7500")
    assert fill_fee_usd("0.50", 100, maker=True) == Decimal("0.0000")
    assert fill_fee_usd("0.50", 100, maker=False) == Decimal("1.7500")


def test_zero_multiplier_taker_is_free():
    assert taker_fee_usd("0.50", 100, 0) == Decimal("0.0000")


@pytest.mark.parametrize("price", [0, 1, "1.0", "-0.1", "1.5"])
def test_rejects_prices_outside_open_unit_interval(price):
    with pytest.raises(ValueError):
        taker_fee_usd(price, 10)


@pytest.mark.parametrize("contracts", [0, -1])
def test_rejects_non_positive_contracts(contracts):
    with pytest.raises(ValueError):
        taker_fee_usd("0.5", contracts)


def test_float_inputs_do_not_leak_binary_noise():
    # 0.1 as a float is 0.1000000000000000055...; Decimal(str()) must hide it.
    assert taker_fee_usd(0.1, 10) == taker_fee_usd("0.1", 10)


def test_cross_check_against_real_settled_ledger_row():
    # data/LEDGER.jsonl PICK_SETTLED (pick 5cdcea2f...): 17 contracts at 0.58,
    # outcome YES, recorded pnl_dollars 6.8501 with fees_estimate 0.2899.
    res = net_binary_pnl(entry_price="0.58", contracts=17, won=True)
    assert res["fees_usd"] == Decimal("0.2899")
    assert res["net_pnl_usd"] == Decimal("6.8501")
    assert res["gross_pnl_usd"] == Decimal("7.1400")


def test_loss_to_settlement_has_no_settlement_fee():
    res = net_binary_pnl(entry_price="0.25", contracts=10, won=False)
    assert res["gross_pnl_usd"] == Decimal("-2.5000")
    # only the entry fill is charged: 0.07*10*0.25*0.75 = 0.13125 -> 0.1313
    assert res["fees_usd"] == Decimal("0.1313")
    assert res["net_pnl_usd"] == Decimal("-2.6313")


def test_exit_before_settlement_charges_two_fills():
    res = net_binary_pnl(entry_price="0.02", contracts=125, won=False,
                         exit_price="0.01")
    assert res["gross_pnl_usd"] == Decimal("-1.2500")
    assert res["fees_usd"] > Decimal("0")
    assert res["net_pnl_usd"] < res["gross_pnl_usd"]


def test_fee_drag_is_largest_share_of_stake_at_penny_prices():
    cheap = net_binary_pnl(entry_price="0.02", contracts=125, won=False)
    mid = net_binary_pnl(entry_price="0.50", contracts=5, won=False)
    drag_cheap = -(cheap["roi_net"] - cheap["roi_gross"])
    drag_mid = -(mid["roi_net"] - mid["roi_gross"])
    assert drag_cheap > drag_mid
