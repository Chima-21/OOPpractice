from src.practicepkg import Car, Truck, Motorcycle, Engine, Customer, BonnyWheels
import pytest


@pytest.fixture()
def company_data():
    petrolEngine = Engine(fuel="petrol", hp=540)
    dieselEngine = Engine(fuel="diesel", hp=689)
    electricEngine = Engine(fuel="electric", hp=250)

    glc300 = Car(
        regno="ABC123TYU",
        make="Mercedes",
        model="GLC300",
        year=2020,
        mileage=95000,
        engine=petrolEngine,
        is_available=True,
    )

    okada = Motorcycle(
        regno="APC123GO",
        make="Suzuki",
        model="KIT50",
        year=1985,
        mileage=50000,
        engine=electricEngine,
        is_available=True,
        with_helmet=True,
    )

    coaster = Truck(
        regno="APC123GO",
        make="Hyuandi",
        model="Marcopolo",
        year=1985,
        mileage=680000,
        engine=dieselEngine,
        is_available=True,
        tonnage=150,
    )

    ada = Customer(name="Ada", email="adaowerri@email.com", wallet_balance=100000)
    chima = Customer(name="Chima", email="chima@email.com", wallet_balance=50000)

    fleet = [glc300, okada, coaster]
    customers = [ada, chima]

    mycompany = BonnyWheels(fleet=fleet, customers=customers)

    return mycompany, glc300, ada


def test_rent(company_data):
    with pytest.raises(Exception) as exception_info:
        company, car, customer = company_data
        rec = company.rent_vehicle(veh=car, duration=3, customer=customer)

        ugo = Customer(name="ugochi", email="ugochi@email.com", wallet_balance=89000)
        rec2 = company.rent_vehicle(veh=car, duration=3, customer=ugo)
    assert "rentd" in str(exception_info.value)
