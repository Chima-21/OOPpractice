from src.practicepkg import (
    PhysicalProduct,
    DigitalProduct,
    PerishableProduct,
    Cart,
    ExpiredError,
    QuantityError,
    promo_percent,
    promo_fixed,
    CartItem,
    NegativeValueError,
)
import pytest
from datetime import date
from decimal import Decimal


@pytest.fixture
def product_data():
    playstation = PhysicalProduct(
        name="ps6", weight=10, shipping_cost_per_kg=50, price=750000, stock=240
    )
    banana = PerishableProduct(
        name="bananas",
        weight=1.5,
        shipping_cost_per_kg=15.3,
        price=3500,
        stock=23,
        expiry_date=date(2027, 10, 5),
    )
    eafc28 = DigitalProduct(name="fc28", price=110000)

    return playstation, banana, eafc28


def test_stock(product_data):
    ps, fruit, _ = product_data
    assert ps.stock == 240
    assert fruit.stock == 23


def test_stock_fail():
    with pytest.raises(NegativeValueError) as exception_info:
        PhysicalProduct(
            name="ps6", weight=10, shipping_cost_per_kg=50, price=-750000, stock=63
        )

    assert "positive" in str(exception_info.value)


def test_shipping_cost(product_data):
    ps, fruit, videogame = product_data
    assert ps.cost_shipping(5) == Decimal(str('2500'))
    assert fruit.cost_shipping(10) == Decimal(str(f'{(15.3 * 1.5 * 10) + 1000}'))
    assert videogame.cost_shipping() == Decimal(str('0'))


def test_expiry():
    mango = PerishableProduct(
        name="mango",
        weight=1.5,
        shipping_cost_per_kg=15.3,
        price=3500,
        stock=23,
        expiry_date=date(2025, 10, 5),
    )
    with pytest.raises(ExpiredError) as exception_info:
        mango.cost_shipping(15)

    assert "expired" in str(exception_info.value)


def test_reserve(product_data):
    _, fruit, _ = product_data
    with pytest.raises(QuantityError) as exception_info:
        fruit.reserve(77)

    assert "Insufficient stock" in str(exception_info.value)


def test_cart_total_cost(product_data):
    ps, fruit, videogame = product_data
    items = [
        CartItem(ps, 10),
        CartItem(fruit, 50),
        CartItem(videogame, 30),
    ]

    cart = Cart(items=items, promotion=promo_percent)

    assert cart.total_cost() == Decimal(str(9884647.5))
