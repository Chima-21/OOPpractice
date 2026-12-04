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

    # glc300.mileage = 95000

    okada = Motorcycle(
        regno="APC123GO",
        make="Suzuki",
        model="KIT50",
        year=1985,
        engine=electricEngine,
        is_available=True,
        with_helmet=True,
        mileage=2500,
    )
    # okada.mileage = 50000

    coaster = Truck(
        regno="APC123GO",
        make="Hyuandi",
        model="Marcopolo",
        year=1985,
        engine=dieselEngine,
        is_available=True,
        tonnage=150,
        mileage=280000,
    )

    # coaster.mileage = 680000

    # Customers
    ada = Customer(name="Ada", email="adaowerri@email.com", wallet_balance=100000)

    chima = Customer(name="Chima", email="chima@email.com", wallet_balance=50000)

    # Company
    fleet = [glc300, okada, coaster]
    customers = [ada, chima]

    mycompany = BonnyWheels(fleet=fleet, customers=customers)

    return mycompany, fleet, ada


def test_successful_rent(company_data):
    company, car, customer = company_data
    rec = company.rent_vehicle(veh=car[0], duration=3, customer=customer)

    assert rec.vehicle.is_available is False
    assert customer.wallet_balance == 25000


def test_failed_rent(company_data):
    with pytest.raises(Exception) as exception_info:
        company, car, customer = company_data
        company.rent_vehicle(veh=car[0], duration=3, customer=customer)

        ugo = Customer(name="ugochi", email="ugochi@email.com", wallet_balance=89000)
        company.rent_vehicle(veh=car, duration=3, customer=ugo)
    assert "rented" in str(exception_info.value)


def test_fail_wallet(company_data):
    with pytest.raises(ValueError) as exception_info:
        company, car, customer = company_data
        company.rent_vehicle(veh=car[-1], duration=3, customer=customer)

    assert "Insufficient" in str(exception_info.value)


def test_successful_return(company_data):
    company, car, customer = company_data
    rec = company.rent_vehicle(veh=car[1], duration=3, customer=customer)

    company.return_vehicle(veh=rec.vehicle, trip_dist=240.8)

    assert rec.vehicle.mileage == 2740.8


def test_deposit_success(company_data):
    chima = Customer(name="Chima", email="chima@email.com", wallet_balance=50000)

    chima.deposit(16000)

    assert chima.wallet_balance == 66000


def test_deposit_fail(company_data):
    with pytest.raises(ValueError) as exception_info:
        chima = Customer(name="Chima", email="chima@email.com", wallet_balance=-50000)

        chima.deposit(-16000)

    assert "positive" in str(exception_info.value)


def test_decimal():
    from decimal import Decimal

    num = "2.5"
    assert Decimal(str(num)) == 2.5
