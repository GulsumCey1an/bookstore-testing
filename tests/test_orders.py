"""Inventory and order lifecycle tests, derived from the brief, section 4.

I1 conditions for a valid order     I2 exactly the available stock allowed
I3 invalid order changes nothing    I4 effects of a successful order
L1 only PLACED can ship or cancel   L2 shipping keeps stock
L3 cancelling restores stock once   L4 invalid transition changes nothing
L5 unknown order ID raises KeyError
"""
from copy import deepcopy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """A fresh shop for every test, so that tests cannot affect each other."""
    return Bookstore({"A": 5, "B": 3, "EMPTY": 0})


def snapshot(shop):
    return deepcopy((shop.stock, shop.orders))


# --- I1, I2, I4: valid orders -------------------------------------------------
@pytest.mark.parametrize("quantity, remaining", [(1, 4), (4, 1), (5, 0)])
def test_valid_quantity_is_accepted(shop, quantity, remaining):
    shop.place("O1", "A", quantity, 1000)
    assert shop.stock == {"A": remaining, "B": 3, "EMPTY": 0}
    assert shop.orders["O1"]["status"] == "PLACED"


def test_smallest_valid_unit_price(shop):
    assert shop.place("O1", "A", 1, 1) == 1001


def test_order_details_are_stored(shop):
    # subtotal 4,000; coupon 5% = 200; express 1,500
    total = shop.place("O1", "A", 2, 2000, coupon=True, express=True)
    assert total == 5300
    assert shop.orders == {
        "O1": {"sku": "A", "quantity": 2, "total": 5300, "status": "PLACED"}
    }


def test_premium_flag_reaches_pricing(shop):
    # subtotal 4,000; premium 10% = 400; premium shipping 500
    assert shop.place("O1", "A", 2, 2000, premium=True) == 4100


def test_flags_are_off_by_default(shop):
    # Added after mutation round 1: mutant M28 (coupon=True default) survived.
    # subtotal 4,000; no discount; standard shipping 1,000
    assert shop.place("O1", "A", 2, 2000) == 5000


def test_two_orders_are_independent(shop):
    shop.place("O1", "A", 2, 1000)
    shop.place("O2", "B", 1, 1000)
    shop.cancel("O1")
    assert shop.stock == {"A": 5, "B": 2, "EMPTY": 0}
    assert shop.orders["O2"]["status"] == "PLACED"


# --- I1, I3: invalid orders ---------------------------------------------------
@pytest.mark.parametrize("sku, quantity, unit_price", [
    pytest.param("UNKNOWN", 1, 1000, id="unknown-sku"),
    pytest.param("A", 0, 1000, id="quantity-zero"),
    pytest.param("A", -1, 1000, id="quantity-negative"),
    pytest.param("A", 1, 0, id="price-zero"),
    pytest.param("A", 1, -1, id="price-negative"),
    pytest.param("A", 6, 1000, id="one-more-than-stock"),
    pytest.param("EMPTY", 1, 1000, id="no-stock"),
])
def test_invalid_order_changes_nothing(shop, sku, quantity, unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", sku, quantity, unit_price)
    assert snapshot(shop) == before


def test_duplicate_order_id_changes_nothing(shop):
    shop.place("O1", "A", 1, 1000)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "B", 1, 2000)
    assert snapshot(shop) == before


# --- L1-L4: state transitions (T1-T6) ------------------------------------------
def test_ship_placed_order(shop):  # T1
    shop.place("O1", "A", 2, 1000)
    shop.ship("O1")
    assert shop.orders["O1"]["status"] == "SHIPPED"
    assert shop.stock["A"] == 3


def test_cancel_placed_order_restores_stock(shop):  # T2
    shop.place("O1", "A", 2, 1000)
    shop.cancel("O1")
    assert shop.orders["O1"]["status"] == "CANCELLED"
    assert shop.stock["A"] == 5


@pytest.mark.parametrize("first, second", [
    pytest.param("ship", "ship", id="T3-ship-shipped"),
    pytest.param("ship", "cancel", id="T4-cancel-shipped"),
    pytest.param("cancel", "ship", id="T5-ship-cancelled"),
    pytest.param("cancel", "cancel", id="T6-cancel-cancelled"),
])
def test_terminal_states_reject_transitions(shop, first, second):
    shop.place("O1", "A", 2, 1000)
    getattr(shop, first)("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)("O1")
    assert snapshot(shop) == before


# --- L5: unknown orders (T7, T8) ------------------------------------------------
@pytest.mark.parametrize("action", ["ship", "cancel"])
def test_unknown_order_raises_key_error(shop, action):
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, action)("NOPE")
    assert snapshot(shop) == before
