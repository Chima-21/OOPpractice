from practicepkg.fleet import NegativeValueError, InsufficientFundsError, Customer
from pydantic import BaseModel, Field, EmailStr, PrivateAttr
from typing import Annotated, NamedTuple, Literal
from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal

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
            raise QuantityError("Price must be positive")
        super().__init__(**data)
        self._price = price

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
        if stock < 0 and not isinstance(stock, int):
            raise QuantityError("Quantity must be positive")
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
        return self.weight * self.shipping_cost_per_kg * qty


class DigitalProduct(Product):
    def cost_shipping(self) -> Decimal:
        return 0


class PerishableProduct(PhysicalProduct):
    expiry_date: date
    cold_fee: Decimal = 1000

    def cost_shipping(self, qty: int) -> Decimal:
        if self.expiry_date < date.today():
            raise ExpiredError(f"Product {self.name} has expired")
        ship_cost = super().cost_shipping(qty)
        return ship_cost + self.cold_fee


class CartItem(NamedTuple):
    product: Product
    quantity: int
