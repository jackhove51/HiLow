import pytest

from engine.actions import Bid, Discard, NameTrump, Pass, Play
from engine.errors import IllegalMove, InvalidAction, NotYourTurn
from engine.state import Phase

from tests.conftest import C, setup_play


@pytest.fixture
def discarding(game):
    """Seat 1 bids 2 and names Hearts; game is now in the discard phase."""
    game.apply(Bid(seat=1, amount=2))
    for seat in (2, 3, 0):
        game.apply(Pass(seat=seat))
    game.apply(NameTrump(seat=1, suit="Hearts"))
    return game


def hand_of(game, seat):
    return list(game.state.players[seat].hand)


# --- Discarding ---

@pytest.mark.parametrize("count", [2, 8])
def test_discard_must_be_3_to_7(discarding, count):
    with pytest.raises(IllegalMove):
        discarding.apply(Discard(seat=2, cards=tuple(hand_of(discarding, 2)[:count])))


def test_cannot_discard_the_same_card_twice(discarding):
    card = hand_of(discarding, 2)[0]
    with pytest.raises(IllegalMove):
        discarding.apply(Discard(seat=2, cards=(card, card, card)))


def test_cannot_discard_cards_you_dont_hold(discarding):
    with pytest.raises(IllegalMove):
        discarding.apply(Discard(seat=2, cards=tuple(hand_of(discarding, 3)[:3])))


def test_discards_happen_in_any_order_but_only_once(discarding):
    discarding.apply(Discard(seat=3, cards=tuple(hand_of(discarding, 3)[:3])))
    with pytest.raises(IllegalMove):
        discarding.apply(Discard(seat=3, cards=tuple(hand_of(discarding, 3)[:3])))


def test_everyone_refilled_to_six_and_bidder_leads(discarding):
    for seat, count in [(0, 3), (2, 7), (3, 5), (1, 4)]:
        discarding.apply(Discard(seat=seat, cards=tuple(hand_of(discarding, seat)[:count])))
    s = discarding.state
    assert [len(p.hand) for p in s.players] == [6, 6, 6, 6]
    assert s.phase == Phase.PLAYING
    assert s.turn == 1


# --- Playing tricks ---

def test_must_follow_suit_when_able(game):
    setup_play(game, {1: ["2C", "5H"], 2: ["9C", "KH"], 3: ["3D"], 0: ["4S"]})
    game.apply(Play(seat=1, card=C("2C")))
    with pytest.raises(IllegalMove):
        game.apply(Play(seat=2, card=C("KH")))    # holds a club, so must play it
    assert game.legal_actions(2)["cards"] == [C("9C")]


def test_can_play_anything_when_void(game):
    setup_play(game, {1: ["2C"], 2: ["KH"], 3: ["3D"], 0: ["4S"]})
    game.apply(Play(seat=1, card=C("2C")))
    game.apply(Play(seat=2, card=C("KH")))        # no clubs, so trump is fine


def test_trump_beats_the_led_suit(game):
    setup_play(game, {1: ["AC", "5D"], 2: ["2H", "6D"], 3: ["KC", "7D"], 0: ["QC", "8D"]})
    for seat, card in [(1, "AC"), (2, "2H"), (3, "KC"), (0, "QC")]:
        game.apply(Play(seat=seat, card=C(card)))
    s = game.state
    assert s.last_trick["winner"] == 2
    assert s.turn == 2                             # winner leads next
    assert len(s.teams[0].winnings) == 4           # seat 2 is on team 0


def test_off_suit_cannot_win(game):
    setup_play(game, {1: ["3C", "5D"], 2: ["AS", "6D"], 3: ["2C", "7D"], 0: ["AD", "8D"]})
    for seat, card in [(1, "3C"), (2, "AS"), (3, "2C"), (0, "AD")]:
        game.apply(Play(seat=seat, card=C(card)))
    assert game.state.last_trick["winner"] == 1    # highest club, the led suit


def test_out_of_turn_play_is_rejected(game):
    setup_play(game, {1: ["3C"], 2: ["AS"], 3: ["2C"], 0: ["AD"]})
    with pytest.raises(NotYourTurn):
        game.apply(Play(seat=2, card=C("AS")))


def test_moves_between_hands_are_rejected(game):
    setup_play(game, {1: ["3C"], 2: ["AS"], 3: ["2C"], 0: ["AD"]})
    game.state.phase = Phase.HAND_OVER
    with pytest.raises(IllegalMove):
        game.apply(Play(seat=1, card=C("3C")))


def test_cannot_start_a_hand_mid_hand(game):
    with pytest.raises(IllegalMove):
        game.start_hand()