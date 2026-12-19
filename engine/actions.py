from dataclasses import dataclass

from engine.cards import Card

@dataclass(frozen=True)
class Action:
    seat: int

@dataclass(frozen=True)
class Bid(Action):
    amount: int

@dataclass(frozen=True)
class Pass(Action):
    pass

@dataclass(frozen=True)
class NameTrump(Action):
    suit: str

@dataclass(frozen=True)
class Discard(Action):
    cards: tuple[Card, ...]

@dataclass(frozen=True)
class Play(Action):
    card: Card