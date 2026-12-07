from pydantic import BaseModel, Field, EmailStr, PrivateAttr
from typing import Annotated, NamedTuple, Literal
from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal


class Engine(BaseModel):
    fuel: Literal["petrol", "diesel", "electric"]
    hp: Decimal


# Custom Errors
class NegativeValueError(Exception):
    def __init__(self, name: str, value: Decimal) -> None:
        super().__init__(f"{name.title()} must be positive NOT {value}")
        self.message = f"{name.title()} must be positive NOT {value}"


class DurationError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self):
        return self.message


class InsufficientFundsError(Exception):
    def __init__(self, balance: str, amt: Decimal) -> None:
        super().__init__(f"Insufficient balance ({balance}) must be positive NOT {amt}")


class UnavailableError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self):
        return self.message


class Vehicle(BaseModel, ABC):
    regno: str
    make: str
    model: str
    year: Annotated[int, Field(ge=1970, le=date.today().year)]
    _mileage: Decimal = PrivateAttr(default=Decimal(0))
    engine: Engine
    _is_available: bool = PrivateAttr(default=True)

    def __init__(self, mileage=0, is_available=True, **data):
        super().__init__(**data)
        if mileage < 0:
            raise NegativeValueError(name="Mileage", value=mileage)
        if not isinstance(is_available, bool):
            raise TypeError("is_available must be True or False")
        self._mileage = Decimal(str(mileage))
        self._is_available = is_available

    def calc_rental_cost(self, duration: int):
        "calculate rental cost given the duration in days"
        if duration < 1 or not isinstance(duration, int):
            raise DurationError("Duration must be at least 1")
        return self._calculator(duration)

    @abstractmethod
    def _calculator(self, duration):
        "actual clac block"

    def add_trip_distance(self, distance: Decimal):
        if distance < 0:
            raise NegativeValueError(name="Distance", value=distance)
        self._mileage += Decimal(str(distance))

    def availability(self):
        "evaluate availabilty"
        self._is_available = not self._is_available

    @property
    def mileage(self):
        return self._mileage

    @property
    def is_available(self):
        return self._is_available

    def __str__(self):
        return f" {type(self).__name__} {self.make.title()} {self.model.upper()} with {self.engine.hp} {self.engine.fuel} engine Mileage={self.mileage:.2f} km"


class Car(Vehicle):
    seats: int = 4

    def _calculator(self, duration: int = 1):
        return car_rent(duration)


class Motorcycle(Vehicle):
    with_helmet: bool = False

    def _calculator(self, duration: int = 1):
        return motorcycle_rent(self, duration=duration)


class Truck(Vehicle):
    tonnage: Decimal = 0

    def _calculator(self, duration: int = 1):
        return truck_rent(self, duration)


def car_rent(
    duration: int,
    cost_per_day=25000,
) -> int | Decimal:
    "₦25,000 per day."
    if cost_per_day < 0:
        raise NegativeValueError(cost_per_day)
    return Decimal(str(cost_per_day)) * duration


def motorcycle_rent(
    veh: Motorcycle,
    duration: int,
    cost_per_day=8000,
    helmet_cost=2000,
) -> int | Decimal:
    "₦8,000 per day, plus a ₦2,000 flat fee if a helmet is included."
    if cost_per_day < 0 or helmet_cost < 0:
        raise NegativeValueError(name="Cost", value=cost_per_day)
    return (Decimal(str(cost_per_day)) * duration) + (Decimal(str(helmet_cost)) if veh.with_helmet else 0)


def truck_rent(
    veh: Truck, duration: int, cost_per_day=60000, tonnage_cost_per_day=5000
) -> int | Decimal:
    "₦60,000 per day, plus ₦5,000 per tonne of capacity per day."
    if cost_per_day < 0 or tonnage_cost_per_day < 0:
        raise NegativeValueError(name="Cost", value=cost_per_day)
    return (Decimal(str(cost_per_day)) * duration) + (Decimal(str(tonnage_cost_per_day)) * duration * Decimal(str(veh.tonnage)))


class Customer(BaseModel):
    name: str
    email: EmailStr
    _wallet_balance: Decimal = PrivateAttr(default=Decimal(0))

    def __init__(self, wallet_balance=0, **data):
        super().__init__(**data)
        if wallet_balance < 0:
            raise NegativeValueError(name="balance", value=wallet_balance)
        self._wallet_balance = Decimal(str(wallet_balance))

    @property
    def wallet_balance(self):
        return self._wallet_balance

    def pay(self, amt: Decimal):
        "make payment"
        amt = Decimal(str(amt))
        if amt <= 0:
            raise NegativeValueError(name="Amount", value=amt)
        diff = self._wallet_balance - amt
        if diff >= 0:
            self._wallet_balance -= amt
        else:
            raise InsufficientFundsError(balance=self._wallet_balance, amt=amt)

    def deposit(self, amt: Annotated[Decimal, Field(gt=0)]):
        "fund wallet"
        amt = Decimal(str(amt))
        if amt <= 0:
            raise NegativeValueError(name="Amount", value=amt)
        self._wallet_balance += amt


class RentalRecord(NamedTuple):
    customer: Customer
    vehicle: Vehicle
    duration: int
    cost: Decimal
    # eventdate: lambda: date.today()


class BonnyWheels(BaseModel):
    fleet: list[Vehicle] = Field(default_factory=list)
    customers: list[Customer] = Field(default_factory=list)
    records: list[RentalRecord] = Field(default_factory=list)

    def add_vehicle(self, veh: Vehicle) -> None:
        "add vehicle to the fleet"
        if isinstance(veh, Vehicle):
            self.fleet.append(veh)

    def list_available_vehicles(self) -> list:
        avail_veh = [veh for veh in self.fleet if veh.is_available]
        return avail_veh

    def rent_vehicle(
        self, veh: Vehicle, duration: int, customer: Customer
    ) -> RentalRecord:
        """rent a vehicle"""
        if veh not in self.list_available_vehicles():
            raise UnavailableError("Vehicle already rented")

        cost = veh.calc_rental_cost(duration)
        customer.pay(cost)
        transaction = RentalRecord(customer, veh, duration, cost)
        veh.availability()
        self.records.append(transaction)
        print(f"{customer.name} rented the {veh.model} for {duration} days")
        return transaction

    def return_vehicle(self, veh: Vehicle, trip_dist: Decimal) -> None:
        if veh.is_available:
            raise UnavailableError("Vehicle was not out for rent")
        veh.add_trip_distance(trip_dist)
        veh.availability()
