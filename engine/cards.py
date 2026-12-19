from __future__ import annotations

from dataclasses import dataclass
import random

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "Jack", "Queen", "King", "Ace"]
SUITS = ["Hearts", "Diamonds", "Clubs", "Spades"]


@dataclass(frozen=True)
class Card:
    rank: str
    suit: str

    @property
    def id(self) -> str:
        return f"{self.rank.upper()}{self.suit[0].upper()}"
        
    def __str__(self):
        return f"{self.rank} of {self.suit}"


class Pile:
    def __init__(self, name: str, cards: list[Card] | None = None):
        self.name = name
        self.cards = list(cards) if cards is not None else []
        
    def add(self, card: Card):
        self.cards.append(card)        
        
    def remove(self, card: Card):
        self.cards.remove(card)
        
    def draw(self, num: int = 1) -> list[Card]:
        if num < 0:
            raise ValueError(f"Can't draw a negative number of cards: {num}")
        if num > len(self.cards):
            raise ValueError(f"Can't draw {num} cards from '{self.name}': only {len(self.cards)} left")
        return [self.cards.pop() for _ in range(num)]

    def peek(self, num: int = 1) -> list[Card]:
        if num <= 0:
            return []
        return self.cards[::-1][:num]
    
    def shuffle(self, rng: random.Random):
        rng.shuffle(self.cards)
        
    def clear(self) -> list[Card]:
        copy = self.cards[:]
        self.cards.clear()
        return copy
    
    def __len__(self):
        return len(self.cards)
    
    def __contains__(self, card: Card):
        return card in self.cards
    
    def __iter__(self):
        return iter(self.cards)


class Deck(Pile):
    def __init__(self, ranks: list[str] = RANKS, suits: list[str] = SUITS, name: str = "Deck"):
        cards = [Card(rank, suit) for suit in suits for rank in ranks]
        super().__init__(name, cards)

if __name__ == "__main__":
    deck = Deck()
    print(len(deck))                    # 52
    deck.shuffle(random.Random(42))
    print([str(c) for c in deck.draw(3)], len(deck))   # 3 cards, 49