import pytest

from engine.actions import Bid, Discard, NameTrump, Pass
from engine.errors import IllegalMove, InvalidAction, NotYourTurn
from engine.state import Phase


def test_deal_gives_nine_each_and_leaves_sixteen(game):
    assert [len(p.hand) for p in game.state.players] == [9, 9, 9, 9]
    assert len(game.state.deck) == 16


def test_bidding_starts_left_of_dealer(game):
    assert game.state.dealer == 0
    assert game.state.turn == 1


def test_out_of_turn_bid_is_rejected(game):
    with pytest.raises(NotYourTurn):
        game.apply(Bid(seat=2, amount=2))


def test_wrong_action_type_is_rejected(game):
    with pytest.raises(InvalidAction):
        game.apply(NameTrump(seat=1, suit="Hearts"))


@pytest.mark.parametrize("amount", [1, 5])
def test_bid_must_be_2_to_4(game, amount):
    with pytest.raises(IllegalMove):
        game.apply(Bid(seat=1, amount=amount))


def test_non_dealer_must_outbid(game):
    game.apply(Bid(seat=1, amount=3))
    with pytest.raises(IllegalMove):
        game.apply(Bid(seat=2, amount=3))


def test_dealer_can_match_and_takes_the_bid(game):
    game.apply(Bid(seat=1, amount=3))
    game.apply(Pass(seat=2))
    game.apply(Pass(seat=3))
    game.apply(Bid(seat=0, amount=3))
    s = game.state
    assert (s.bidder, s.high_bid, s.phase, s.turn) == (0, 3, Phase.NAMING_TRUMP, 0)


def test_after_a_four_others_can_only_pass(game):
    game.apply(Bid(seat=1, amount=4))
    assert game.legal_actions(2)["amounts"] == []
    game.apply(Pass(seat=2))
    game.apply(Pass(seat=3))
    assert game.legal_actions(0)["amounts"] == [4]   # dealer may still match


def test_all_pass_redeals_with_same_dealer(game):
    old_hand = list(game.state.players[1].hand)
    for seat in (1, 2, 3, 0):
        game.apply(Pass(seat=seat))
    s = game.state
    assert s.phase == Phase.BIDDING
    assert s.dealer == 0 and s.hand_number == 1
    assert s.bids == {}
    assert [len(p.hand) for p in s.players] == [9, 9, 9, 9]
    assert list(s.players[1].hand) != old_hand


def test_only_the_bidder_names_trump(game):
    game.apply(Bid(seat=1, amount=2))
    for seat in (2, 3, 0):
        game.apply(Pass(seat=seat))
    with pytest.raises(NotYourTurn):
        game.apply(NameTrump(seat=2, suit="Hearts"))
    with pytest.raises(IllegalMove):
        game.apply(NameTrump(seat=1, suit="Stars"))
    game.apply(NameTrump(seat=1, suit="Spades"))
    assert game.state.trump == "Spades"
    assert game.state.phase == Phase.DISCARDING