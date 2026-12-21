import random

import pytest

from engine.cards import Card, Deck, Pile
from engine.errors import CardNotFound, NotEnoughCards


def test_deck_has_52_unique_cards():
    deck = Deck()
    assert len(deck) == 52
    assert len(set(deck)) == 52


def test_cards_compare_by_value():
    assert Card("Queen", "Hearts") == Card("Queen", "Hearts")
    assert len({Card("Queen", "Hearts"), Card("Queen", "Hearts")}) == 1


def test_card_ids_are_short_and_unique():
    assert Card("Queen", "Hearts").id == "QH"
    assert Card("10", "Clubs").id == "10C"
    assert len({c.id for c in Deck()}) == 52


def test_draw_takes_from_the_top():
    pile = Pile("p", [Card("2", "Hearts"), Card("3", "Hearts"), Card("4", "Hearts")])
    assert pile.draw(2) == [Card("4", "Hearts"), Card("3", "Hearts")]
    assert len(pile) == 1


def test_drawing_too_many_raises_and_changes_nothing():
    pile = Pile("p", [Card("2", "Hearts")])
    with pytest.raises(NotEnoughCards):
        pile.draw(2)
    assert len(pile) == 1


def test_peek_is_top_first_and_does_not_remove():
    pile = Pile("p", [Card("2", "Hearts"), Card("3", "Hearts")])
    assert pile.peek(2) == [Card("3", "Hearts"), Card("2", "Hearts")]
    assert pile.peek(0) == []
    assert len(pile) == 2


def test_remove_missing_card_raises():
    with pytest.raises(CardNotFound):
        Pile("p").remove(Card("2", "Hearts"))


def test_clear_returns_the_cards():
    pile = Pile("p", [Card("2", "Hearts")])
    assert pile.clear() == [Card("2", "Hearts")]
    assert len(pile) == 0


def test_same_seed_same_shuffle():
    a, b = Deck(), Deck()
    a.shuffle(random.Random(42))
    b.shuffle(random.Random(42))
    assert a.cards == b.cards