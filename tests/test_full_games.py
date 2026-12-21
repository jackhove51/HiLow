"""Play many hands with random legal moves and check nothing ever breaks."""
import json
import random

import pytest

from engine.game import Game
from engine.state import Phase
from engine.views import view_for

from tests.conftest import make_players, random_action, total_cards

HANDS_PER_GAME = 30


def play_one_hand(game, rng):
    """Play random legal moves until the hand is scored, checking as we go."""
    s = game.state
    while s.phase not in (Phase.HAND_OVER, Phase.GAME_OVER):
        game.apply(random_action(game, rng))
        assert total_cards(game) == 52                 # no card lost or duplicated
        if s.phase == Phase.PLAYING:
            sizes = [len(p.hand) for p in s.players]
            assert max(sizes) - min(sizes) <= 1        # hands shrink together


@pytest.mark.parametrize("seed", range(20))
def test_random_hands_stay_consistent(seed):
    rng = random.Random(seed)
    game = Game(make_players(), seed=seed)
    s = game.state

    for _ in range(HANDS_PER_GAME):
        game.start_hand()
        before = [t.score for t in s.teams]
        play_one_hand(game, rng)

        # All 24 played cards ended up in someone's winnings
        assert sum(len(t.winnings) for t in s.teams) == 24
        assert s.tricks_played == 6

        # Score changes match the hand result exactly
        r = s.hand_result
        for i, team in enumerate(s.teams):
            if i == r["bid_team"] and not r["made_bid"]:
                expected = before[i] - r["bid"]
            else:
                expected = before[i] + r["points"][i]
            assert team.score == expected

        if s.phase == Phase.GAME_OVER:
            assert s.teams[s.winner].score >= 21
            assert s.winner == r["bid_team"] and r["made_bid"]
            break


def test_dealer_rotates_each_hand():
    rng = random.Random(0)
    game = Game(make_players(), seed=0)
    dealers = []
    for _ in range(5):
        game.start_hand()
        dealers.append(game.state.dealer)
        play_one_hand(game, rng)
    assert dealers == [0, 1, 2, 3, 0]


def test_views_hide_other_hands_and_are_json_ready():
    game = Game(make_players(), seed=3)
    game.start_hand()
    for seat in range(4):
        text = json.dumps(view_for(game, seat))       # must serialize cleanly
        others = {c.id for p in game.state.players if p.seat != seat for c in p.hand}
        leaked = [cid for cid in others if f'"{cid}"' in text]
        assert leaked == []