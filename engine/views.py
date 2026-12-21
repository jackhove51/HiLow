"""Turns the game state into what one player is allowed to see, as plain JSON-ready dicts."""
from engine.cards import SUITS, Card
from engine.game import RANK_VALUE, Game


def card_to_dict(card: Card) -> dict:
    return {"id": card.id, "rank": card.rank, "suit": card.suit, "name": str(card)}


def _sorted_cards(cards) -> list[dict]:
    """Group by suit, low to high, so hands look tidy on screen."""
    ordered = sorted(cards, key=lambda c: (SUITS.index(c.suit), RANK_VALUE[c.rank]))
    return [card_to_dict(c) for c in ordered]


def _trick_to_list(trick) -> list[dict]:
    return [{"seat": seat, "card": card_to_dict(card)} for seat, card in trick]


def _bid_status(game: Game, seat: int):
    """None = hasn't bid yet, "pass" = passed, a number = their bid."""
    bids = game.state.bids
    if seat not in bids:
        return None
    return "pass" if bids[seat] is None else bids[seat]


def _legal_to_dict(legal: dict) -> dict:
    out = dict(legal)
    if "cards" in out:
        out["cards"] = _sorted_cards(out["cards"])
    return out


def view_for(game: Game, seat: int) -> dict:
    s = game.state
    me = s.players[seat]
    last = s.last_trick

    return {
        "you": {
            "seat": seat,
            "name": me.name,
            "team": me.team_index,
            "hand": _sorted_cards(me.hand),
        },
        "players": [
            {
                "seat": p.seat,
                "name": p.name,
                "team": p.team_index,
                "card_count": len(p.hand),   # count only, never the cards
                "bid": _bid_status(game, p.seat),
                "discarded": p.seat in s.discarded,
            }
            for p in s.players
        ],
        "teams": [
            {
                "names": [p.name for p in t.players],
                "score": t.score,
                "tricks_won": len(t.winnings) // 4,
            }
            for t in s.teams
        ],
        "phase": s.phase.value,
        "hand_number": s.hand_number,
        "dealer": s.dealer,
        "turn": s.turn,
        "high_bid": s.high_bid,
        "bidder": s.bidder,
        "trump": s.trump,
        "tricks_played": s.tricks_played,
        "current_trick": _trick_to_list(s.current_trick),
        "last_trick": None if last is None else {
            "winner": last["winner"],
            "cards": _trick_to_list(last["cards"]),
        },
        "deck_count": len(s.deck) if s.deck else 0,
        "hand_result": s.hand_result,
        "winner": s.winner,
        "legal": _legal_to_dict(game.legal_actions(seat)),
    }
    
if __name__ == "__main__":
    import json
    from engine.player import Player
    game = Game([Player("a", "Ann", 0), Player("b", "Ben", 1),
                 Player("c", "Cat", 2), Player("d", "Dan", 3)], seed=1)
    game.start_hand()
    print(json.dumps(view_for(game, 1), indent=2))