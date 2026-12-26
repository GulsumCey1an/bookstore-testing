"""Order-dependent on purpose: both tests use the same Bookstore object."""
from bookstore.orders import Bookstore

SHOP = Bookstore({"A": 5})


def test_new_shop_has_full_stock():
    assert SHOP.stock["A"] == 5


def test_order_reduces_stock():
    SHOP.place("O1", "A", 2, 1000)
    assert SHOP.stock["A"] == 3
