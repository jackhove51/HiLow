from engine.cards import Pile
from engine.state import Phase

from tests.conftest import C


def score(game, team0, team1, trump="Hearts", bidder=1, bid=2, scores=(0, 0)):
    """Score a hand directly from each team's winnings."""
    s = game.state
    s.trump, s.bidder, s.high_bid = trump, bidder, bid
    s.teams[0].winnings = Pile("w0", [C(i) for i in team0])
    s.teams[1].winnings = Pile("w1", [C(i) for i in team1])
    s.teams[0].score, s.teams[1].score = scores
    game._score_hand()
    return s.hand_result


def test_high_low_jack_game_all_awarded(game):
    result = score(game, team0=["AH", "2H"], team1=["JH", "10C", "10D"])
    assert result["awards"] == {"high": 0, "low": 0, "jack": 1, "game": 1}
    assert result["points"] == [2, 2]


def test_low_falls_back_to_lowest_trump_played(game):
    result = score(game, team0=["3H"], team1=["KH"])
    assert result["awards"]["low"] == 0
    assert result["awards"]["high"] == 1


def test_single_trump_is_both_high_and_low(game):
    result = score(game, team0=["7H"], team1=["10C"])
    assert result["awards"]["high"] == result["awards"]["low"] == 0


def test_no_jack_point_if_jack_not_played(game):
    result = score(game, team0=["AH"], team1=["2H"])
    assert "jack" not in result["awards"]


def test_game_point_tie_goes_to_bidder(game):
    result = score(game, team0=["KC"], team1=["KD"], bidder=1)
    assert result["game_totals"] == [3, 3]
    assert result["awards"]["game"] == 1


def test_made_bid_adds_points(game):
    score(game, team0=["2C"], team1=["AH", "2H", "10C"], bidder=1, bid=3)
    assert [t.score for t in game.state.teams] == [0, 3]


def test_missed_bid_loses_the_bid_and_others_still_score(game):
    result = score(game, team0=["AH", "10C"], team1=["2H"], bidder=1, bid=3)
    assert not result["made_bid"]
    assert [t.score for t in game.state.teams] == [2, -3]


def test_bidder_wins_on_reaching_21(game):
    score(game, team0=[], team1=["AH", "2H"], bidder=1, bid=2, scores=(0, 19))
    assert game.state.phase == Phase.GAME_OVER
    assert game.state.winner == 1


def test_non_bidder_cannot_win_on_someone_elses_bid(game):
    score(game, team0=["AH", "2H", "10C"], team1=[], bidder=1, bid=2, scores=(20, 0))
    assert game.state.teams[0].score == 23
    assert game.state.phase == Phase.HAND_OVER
    assert game.state.winner is None