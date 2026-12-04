from pydantic import BaseModel, Field, EmailStr
from typing import Annotated, NamedTuple, Literal
from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal
from collections.abc import Iterable
from datetime import date


class Engine(BaseModel):
    fuel: Literal["petrol", "diesel", "electric"]
    hp: Decimal


class Vehicle(BaseModel, ABC):
    regno: str
    make: str
    model: str
    year: Annotated[int, Field(ge=1970, le=date.today().year)]
    mileage: Annotated[Decimal, Field(ge=0)]
    engine: Engine
    is_available: bool = True

    @abstractmethod
    def calc_rental_cost(self, duration: int):
        "calculate rental cost given the duration in days"

    def add_trip_distance(self, distance: Decimal):
        self.mileage += distance

    def availability(self):
        "evaluate availabilty"
        self.is_available = not self.is_available

    def __str__(self):
        return f" {type(self).__name__} {self.make.title()} {self.model.upper()} with {self.engine.hp} {self.engine.fuel} engine Mileage={self.mileage:.2f} km"


class Car(Vehicle):
    def calc_rental_cost(self, duration: int):
        return car_rent(duration)


class Motorcycle(Vehicle):
    with_helmet: bool = False

    def calc_rental_cost(self, duration: int):
        return motorcycle_rent(self, duration=duration)


class Truck(Vehicle):
    tonnage: Decimal

    def calc_rental_cost(self, duration: int):
        return truck_rent(self, duration)


def car_rent(
    duration: int,
    cost_per_day=25000,
) -> int | Decimal:
    "₦25,000 per day."

    return cost_per_day * duration


def motorcycle_rent(
    veh: Motorcycle,
    duration: int,
    cost_per_day=8000,
    helmet_cost=2000,
) -> int | Decimal:
    "₦8,000 per day, plus a ₦2,000 flat fee if a helmet is included."
    if isinstance(veh, Motorcycle) and isinstance(duration, int):
        if veh.with_helmet:
            return helmet_cost + (cost_per_day * duration)
        return cost_per_day * duration


def truck_rent(
    veh: Truck, duration: int, cost_per_day=60000, tonnage_cost_per_day=5000
) -> int | Decimal:
    "₦60,000 per day, plus ₦5,000 per tonne of capacity per day."
    if isinstance(veh, Truck) and isinstance(duration, int):
        return (cost_per_day * duration) + (
            tonnage_cost_per_day * duration * veh.tonnage
        )


class Customer(BaseModel):
    name: str
    email: EmailStr
    wallet_balance: Decimal

    def pay(self, amt):
        "make payment"

    def deposit(self, amt):
        "fund wallet"


class RentalRecord(NamedTuple):
    customer: Customer
    vehicle: Vehicle
    duration: int
    cost: Decimal
    # eventdate: lambda: date.today()


class BonnyWheels(BaseModel):
    fleet: list[Vehicle] | None
    customers: list[Customer] | None

    def add_vehicle(self, veh: Vehicle):
        "add vehicle to the fleet"
        if isinstance(veh, Vehicle):
            self.fleet.append(veh)

    def list_available_vehicles(self) -> list:
        avail_veh = [veh for veh in self.fleet if veh.is_available]
        return avail_veh

    def rent_vehicle(self, veh: Vehicle, duration: int, customer: Customer):
        """"""
        if veh in self.list_available_vehicles():
            veh.availability()
            transaction = RentalRecord(
                customer, veh, duration, veh.calc_rental_cost(duration)
            )
            print(f"{customer.name} rented the {veh.model} for {duration} duration")
            return transaction
        raise Exception("Car already rented")

    def return_vehicle(self, veh: Vehicle):
        if not veh.is_available:
            veh.availability()
