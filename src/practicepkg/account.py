from dataclasses import dataclass

# from collections.abc import Callable
from pydantic import BaseModel, Field
from typing import Literal, Optional, Callable, Annotated
from decimal import Decimal

class NGN:
    def __init__(self, value:int):
        self.value=value

    @classmethod
    def from_kobo(cls, value: int):
        if not isinstance(value, int) or value < 0:
            raise TypeError('Value must be a positive integer')
        return cls(value=value)
    
    @classmethod
    def from_naira(cls, value: int | float):
        if not isinstance(value, int|float) or value < 0:
            raise TypeError('Value must be a positive number')
        return cls(value=Decimal(str(value))*100)

    def __add__(self, other):
        if not isinstance(other, NGN):
            raise NotImplementedError('must be a NGN object')
        return NGN(self.value + other.value)
    
    def __sub__(self, other):
        if not isinstance(other, NGN):
            raise NotImplementedError('must be a NGN object')
        
        if self.value - other.value < 0:
            raise NotImplementedError('cannot have in negative currency')
        
        return NGN(self.value - other.value)
    
    
    def __str__(self):
        return f"₦{self.value//100}.{self.value%100:.0f}"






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
