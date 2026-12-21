"""Shared helpers for the HiLow engine tests."""
import random

import pytest

from engine.actions import Bid, Discard, NameTrump, Pass, Play
from engine.cards import Card, Pile
from engine.game import Game
from engine.player import Player
from engine.state import Phase


def make_players():
    return [Player("a", "Ann", 0), Player("b", "Ben", 1),
            Player("c", "Cat", 2), Player("d", "Dan", 3)]


@pytest.fixture
def game():
    """A fresh game with the first hand dealt (dealer is seat 0)."""
    g = Game(make_players(), seed=1)
    g.start_hand()
    return g


def C(card_id: str) -> Card:
    """Shorthand for building cards in tests: C("QH"), C("10S"), C("2C")."""
    ranks = {"J": "Jack", "Q": "Queen", "K": "King", "A": "Ace"}
    suits = {"H": "Hearts", "D": "Diamonds", "C": "Clubs", "S": "Spades"}
    rank, suit = card_id[:-1], card_id[-1]
    return Card(ranks.get(rank, rank), suits[suit])


def setup_play(game, hands, trump="Hearts", bidder=1, bid=2):
    """Skip straight to the playing phase with hands you choose.

    hands: {seat: ["QH", "2C", ...]}
    """
    s = game.state
    for seat, ids in hands.items():
        s.players[seat].hand = Pile(f"hand {seat}", [C(i) for i in ids])
    s.trump = trump
    s.bidder = bidder
    s.high_bid = bid
    s.phase = Phase.PLAYING
    s.turn = bidder


def total_cards(game) -> int:
    """Every card should always be somewhere: 52 in total."""
    s = game.state
    return (sum(len(p.hand) for p in s.players)
            + len(s.deck) + len(s.discards)
            + sum(len(t.winnings) for t in s.teams)
            + len(s.current_trick))


def random_action(game, rng):
    """Pick a random legal move for whoever can act. Returns None if nobody can."""
    for seat in range(4):
        legal = game.legal_actions(seat)
        kind = legal["type"]
        if kind == "bid":
            choices = [None] + legal["amounts"]
            amount = rng.choice(choices)
            return Pass(seat) if amount is None else Bid(seat, amount)
        if kind == "name_trump":
            return NameTrump(seat, rng.choice(legal["suits"]))
        if kind == "discard":
            k = rng.randint(legal["min"], legal["max"])
            return Discard(seat, tuple(rng.sample(legal["cards"], k)))
        if kind == "play":
            return Play(seat, rng.choice(legal["cards"]))
    return None