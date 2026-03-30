from dataclasses import dataclass, field
from typing import List
from pathlib import Path


# Defines the core data structure of the application


@dataclass(frozen=True)
class Account:
    id: str
    name: str
    type: str  # "actif", "passif", "revenu", "depense", "capitaux propres"


@dataclass(frozen=True)
class Posting:
    id: str
    date: str
    account_name: str
    montant: str


@dataclass
class Transaction:
    id: str
    postings: list[Posting] = field(default_factory=list)


"""
frozen=True: Object becomes immutable (preventing the reassigning of all the attributes of 
the class instances, lower memory)
"""

# class Transaction:
#     def __init__(self, postings: list[Posting]):
#         self.txn = postings

