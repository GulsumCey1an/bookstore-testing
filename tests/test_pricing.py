"""Pricing tests. Expected values come from the project brief, section 4.

Requirement IDs (see docs/test_design.md):
P1 negative subtotal rejected, zero valid   P2 premium discount
P3 coupon discount                          P4 discounts do not stack
P5 free shipping threshold                  P6 shipping fees below threshold
P7 total = subtotal - discount + shipping   P8 discount rounded down
P9 shipping depends on the original subtotal
"""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# --- P1: negative subtotals -------------------------------------------------
@pytest.mark.parametrize("subtotal", [-5000, -1])
@pytest.mark.parametrize("call", [
    lambda s: discount_rate(s, False, False),
    lambda s: shipping_fee(s, False, False),
    lambda s: order_total(s, False, False, False),
], ids=["discount_rate", "shipping_fee", "order_total"])
def test_negative_subtotal_is_rejected(call, subtotal):
    with pytest.raises(ValueError):
        call(subtotal)


def test_zero_subtotal_is_valid():
    assert discount_rate(0, False, False) == 0
    assert shipping_fee(0, False, False) == 1000
    assert order_total(0, False, False, False) == 1000


# --- P2, P3, P4: complete discount decision table (rules D1-D8) --------------
@pytest.mark.parametrize("subtotal, premium, coupon, expected", [
    pytest.param(12000, True, True, 15, id="D1"),
    pytest.param(12000, True, False, 15, id="D2"),
    pytest.param(12000, False, True, 5, id="D3"),
    pytest.param(12000, False, False, 0, id="D4"),
    pytest.param(5000, True, True, 10, id="D5"),
    pytest.param(5000, True, False, 10, id="D6"),
    pytest.param(5000, False, True, 5, id="D7"),
    pytest.param(5000, False, False, 0, id="D8"),
])
def test_discount_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


@pytest.mark.parametrize("subtotal, expected", [
    (0, 10), (1, 10), (9999, 10), (10000, 15), (10001, 15),
])
def test_premium_discount_boundary(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


# --- P5, P6: complete shipping decision table (rules S1-S8) ------------------
@pytest.mark.parametrize("subtotal, premium, express, expected", [
    pytest.param(20000, True, True, 0, id="S1"),
    pytest.param(20000, True, False, 0, id="S2"),
    pytest.param(20000, False, True, 0, id="S3"),
    pytest.param(20000, False, False, 0, id="S4"),
    pytest.param(5000, True, True, 500, id="S5"),
    pytest.param(5000, True, False, 500, id="S6"),
    pytest.param(5000, False, True, 1500, id="S7"),
    pytest.param(5000, False, False, 1000, id="S8"),
])
def test_shipping_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


@pytest.mark.parametrize("subtotal, expected", [
    (0, 1000), (1, 1000), (14999, 1000), (15000, 0), (15001, 0),
])
def test_free_shipping_boundary(subtotal, expected):
    assert shipping_fee(subtotal, False, False) == expected


# --- P7, P8, P9: order total -------------------------------------------------
@pytest.mark.parametrize("subtotal, premium, coupon, express, expected", [
    pytest.param(5000, False, False, False, 6000, id="no-discount"),
    pytest.param(5000, False, True, True, 6250, id="coupon-express"),
    pytest.param(5000, True, True, False, 5000, id="premium-no-stacking"),
    pytest.param(12000, True, False, False, 10700, id="premium-high-rate"),
    pytest.param(20000, False, True, False, 19000, id="coupon-free-shipping"),
])
def test_order_total(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected


@pytest.mark.parametrize("subtotal, premium, coupon, expected", [
    # 5% of 19 = 0.95 -> 0;  5% of 20 = 1;  10% of 999 = 99.9 -> 99
    (19, False, True, 1019),
    (20, False, True, 1019),
    (999, True, False, 1400),
])
def test_discount_amount_is_rounded_down(subtotal, premium, coupon, expected):
    assert order_total(subtotal, premium, coupon, False) == expected


def test_shipping_uses_subtotal_before_discount():
    # 15,000 - 15% = 12,750, which is below the threshold, but shipping is free.
    assert order_total(15000, True, False, False) == 12750
