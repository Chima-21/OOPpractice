from practicepkg import Account, withdraw, deposit
import sqlite3
from datetime import date


def createitem(Customer: Account) -> None:
    if isinstance(Customer, Account):
        with sqlite3.connect("example.db") as conn:
            cursor = conn.cursor()

            # Create a table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    balance DECIMAL
                )
            """,
            )

            # Insert data (always use '?' placeholders to prevent SQL injection)
            cursor.execute(
                "INSERT INTO customers (name, balance) VALUES (?, ?)",
                (Customer.name.title(), Customer.balance),
            )
        conn.close()


def updateitem(key: int, Customer: Account):
    if isinstance(key, int) and isinstance(Customer, Account):
        with sqlite3.connect("example.db") as conn:
            cursor = conn.cursor()

            # Update data
            cursor.execute(
                """
                UPDATE customers 
                SET 
                    balance = ?, 
                    name = ? 
                WHERE id = ?
                """,
                (Customer.balance, Customer.name.title(), key),
            )

        conn.close()


def deleteitem(key):
    with sqlite3.connect("example.db") as conn:
        cursor = conn.cursor()

        # Delete data
        cursor.execute("DELETE FROM customers WHERE id = ?", (key,))
    conn.close()


def getitem(key, includeKey: bool = False):
    with sqlite3.connect("example.db") as conn:
        cursor = conn.cursor()

        # Read / Query data
        cursor.execute("SELECT id, name, balance FROM customers WHERE id = ?", (key,))
        record = cursor.fetchone()

    conn.close()

    if not includeKey:
        return record[1:]
    return record


# child = Account("Asher", 123000)
# child2 = Account("Amanda", 423000)
# updateitem(1, child)
# createitem(child2)
# print(getitem(2))

# records = [Account(*getitem(x)) for x in range(1, 3, 1)]

# print(records[-1])

cust = Account(name="A", balance=1000000)
cust.action = deposit
cust.transact(amt=50000)


x = date.today()
print(x)
