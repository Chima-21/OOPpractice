from src.practicepkg import Car, Truck, Motorcycle, Engine, Customer, BonnyWheels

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

fleet = [glc300, okada, coaster]
customers = [ada]

mycompany = BonnyWheels(fleet=fleet, customers=customers)

for veh in mycompany.fleet:
    print(f"{veh.model} 3-day cost {veh.calc_rental_cost(3)}")

# print(mycompany.list_available_vehicles())
