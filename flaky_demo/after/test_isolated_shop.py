"""Repaired: a fixture gives every test its own Bookstore object."""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({"A": 5})


def test_new_shop_has_full_stock(shop):
    assert shop.stock["A"] == 5


def test_order_reduces_stock(shop):
    shop.place("O1", "A", 2, 1000)
    assert shop.stock["A"] == 3
