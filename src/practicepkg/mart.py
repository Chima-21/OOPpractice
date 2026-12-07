from practicepkg.fleet import NegativeValueError, InsufficientFundsError, Customer
from pydantic import BaseModel, Field, PrivateAttr
from typing import Annotated, NamedTuple, Literal
from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal
from collections.abc import Callable

# from datetime import date

# Customer


class QuantityError(Exception):
    def __init__(self, message: int) -> None:
        super().__init__(message)
        self.message = message


class ExpiredError(Exception):
    def __init__(self, message: int) -> None:
        super().__init__(message)
        self.message = message


class Product(BaseModel, ABC):
    __product_id: str
    name: str
    _price: Decimal = PrivateAttr(default=0)

    # set price @ product initialization
    def __init__(self, price: Decimal, **data):
        if price <= 0 and not isinstance(price, Decimal):
            raise NegativeValueError(name="Price", value=price)
        super().__init__(**data)
        self._price = Decimal(str(price))

    @property
    def price(self) -> Decimal:
        return self._price

    @abstractmethod
    def cost_shipping(self):
        "cost of shipping the product"


class PhysicalProduct(Product):
    _stock: int = PrivateAttr(default=0)
    weight: Annotated[Decimal, Field(Decimal, gt=0)]
    shipping_cost_per_kg: Annotated[Decimal, Field(Decimal, gt=0)]

    # set stock @ product initialization
    def __init__(self, stock: int, **data):
        if stock < 0:
            raise NegativeValueError(name="Quantity", value=stock)
        super().__init__(**data)
        self._stock = stock

    @property
    def stock(self) -> int:
        return self._stock

    def restock(self, qty: int) -> None:
        if qty <= 0 and not isinstance(qty, int):
            raise QuantityError(f"Quantity must be at least 1 ({qty})")
        self._stock += qty

    def reserve(self, qty: int) -> None:
        if qty <= 0 and not isinstance(qty, int):
            raise QuantityError(f"Quantity must be at least 1 ({qty})")
        if (self._stock - qty) < 0:
            raise QuantityError("Insufficient stock")
        self._stock -= qty

    def cost_shipping(self, qty: int) -> Decimal:
        if qty <= 0 and not isinstance(qty, int):
            raise QuantityError(f"Quantity must be at least 1 ({qty})")
        return Decimal(str(self.weight)) * Decimal(str(self.shipping_cost_per_kg)) * qty


class DigitalProduct(Product):
    def cost_shipping(self, qty: int = 0) -> Decimal:
        return 0


class PerishableProduct(PhysicalProduct):
    expiry_date: date
    cold_fee: Decimal = 1000

    def cost_shipping(self, qty: int) -> Decimal:
        if self.expiry_date < date.today():
            raise ExpiredError(f"Product {self.name} has expired")
        ship_cost = super().cost_shipping(qty)
        return ship_cost + Decimal(str(self.cold_fee))


class CartItem(NamedTuple):
    product: Product
    quantity: int


class Cart(BaseModel):
    items: list[CartItem]
    promotion: Callable[[Product], Decimal] | None = None

    def items_cost(self) -> Decimal:
        cost = sum(
            [lineitem.product.price * lineitem.quantity for lineitem in self.items]
        )
        return cost

    def shipping_cost(self) -> Decimal:
        cost = sum(
            [
                lineitem.product.cost_shipping(lineitem.quantity)
                for lineitem in self.items
            ]
        )
        return cost

    def calc_discount(self) -> Decimal:
        if self.promotion is None:
            return 0
        return self.promotion(self)

    def total_cost(self) -> Decimal:
        return self.shipping_cost() + self.items_cost() - self.calc_discount()


def promo_percent(cart: Cart) -> Decimal:
    "PercentageDiscount: for example 10% off the subtotal."
    if not isinstance(cart, Cart):
        raise TypeError("Incorrect input MUST be a Cart")
    return Decimal('0.1') * cart.items_cost()


def promo_fixed(cart: Cart) -> Decimal:
    "FixedDiscount: ₦2,000 off, but only when the subtotal is at least ₦10,000."
    if not isinstance(cart, Cart):
        raise TypeError("Incorrect input MUST be a Cart")
    if cart.items_cost() < 10000:
        return Decimal('0')
    return Decimal('2000')


class Order(BaseModel):
    cart: Cart
    _status: Literal["pending", "paid", "shipped", "delivered"]

    def update_status(): ...
