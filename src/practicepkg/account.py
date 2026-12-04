from dataclasses import dataclass

# from collections.abc import Callable
from pydantic import BaseModel, Field
from typing import Literal, Optional, Callable, Annotated

# @dataclass
# class Account:
#     name: str
#     balance: float

#     def withdraw(self, amt: int | float):
#         if isinstance(amt, float | int):
#             bal = self.balance - amt
#             if bal < 0:
#                 raise ValueError("Insufficient funds")
#             else:
#                 self.balance = bal

#     def deposit(self, amt: float | int):
#         if isinstance(amt, float | int):
#             self.balance += amt
#             return self.balance

#     def __str__(self):
#         return f"Customer {self.name.title()} balance is {self.balance:,.2f}"


# @dataclass
class Account(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=100)]
    balance: Annotated[float | int, Field(ge=0)]
    action: Optional[Callable[["Account", int], None]] = None

    def transact(self, amt):
        self.action(self, amt)

    def __str__(self):
        return f"Customer {self.name.title()} balance is {self.balance:,.2f}"


def withdraw(account: Account, amt: float | int):
    if all([isinstance(account, Account), amt > 0]):
        bal = account.balance - amt
        if bal < 0:
            raise ValueError("Insufficient funds")
        else:
            account.balance = bal
    else:
        raise ValueError("Incorrect Input")


def deposit(account: Account, amt: float | int):
    if all([isinstance(account, Account), amt > 0]):
        account.balance += amt
    else:
        raise ValueError("Incorrect Input")
