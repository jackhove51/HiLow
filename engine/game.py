from engine.actions import Action, Bid, Pass, NameTrump, Discard, Play
from engine.cards import RANKS, SUITS, Card, Pile, Deck
from engine.errors import IllegalMove, InvalidAction, NotYourTurn
from engine.player import Player
from engine.state import Phase, GameState

RANK_VALUE = {rank: i for i, rank in enumerate(RANKS)}
GAME_POINTS = {"10": 10, "Ace": 4, "King": 3, "Queen": 2, "Jack": 1}


class Game:
    def __init__(self, players: list[Player], seed: int | None = None):
        self.state = GameState(players, seed)
        
    def start_hand(self, redeal: bool = False):
        if not redeal and self.state.hand_number > 0 and self.state.phase != Phase.HAND_OVER:
            raise IllegalMove("Can't start a new hand until this one is over")
        if not redeal and self.state.hand_number > 0:
            self.state.dealer = (self.state.dealer + 1) % 4
        self.state.deck = Deck()               
        self.state.discards = Pile("Discards")
        self.state.phase = Phase.BIDDING
        self.state.bids.clear()
        self.state.discarded.clear()
        self.state.current_trick.clear()
        for i in range(4):
            self.state.players[i].hand.clear()
        for i in range(2):
            self.state.teams[i].reset_for_hand()
        self.state.deck.shuffle(self.state.rng)
        for _ in range(3):
            for offset in range(1, 5):
                seat = (self.state.dealer + offset) % 4
                for card in self.state.deck.draw(3):
                    self.state.players[seat].hand.add(card)
        self.state.high_bid = None
        self.state.bidder = None
        self.state.trump = None
        self.state.turn = (self.state.dealer + 1) % 4
        if not redeal:
            self.state.hand_number += 1
        self.state.tricks_played = 0
        self.state.hand_result = None
        self.state.last_trick = None
        
    def apply(self, action: Action) -> None:
        """Single entry point: every move goes through here."""
        if self.state.phase == Phase.HAND_OVER:
            raise IllegalMove("The hand is over. Waiting for the next deal")
        if self.state.phase == Phase.GAME_OVER:
            raise IllegalMove("Game is over")
        self.validate(action)
        self.execute(action)
        self.state.log.append(action)
        
    def validate(self, action: Action) -> None:
        if self.state.phase != Phase.DISCARDING and action.seat != self.state.turn:
            raise NotYourTurn(f"It's {self.state.current_player.name}'s turn")
        if self.state.phase == Phase.BIDDING:
            self._validate_bidding(action)
        elif self.state.phase == Phase.NAMING_TRUMP:
            self._validate_naming_trump(action)
        elif self.state.phase == Phase.DISCARDING:
            self._validate_discarding(action)
        elif self.state.phase == Phase.PLAYING:
            self._validate_playing(action)
        else:
            raise IllegalMove(f"{self.state.phase.value} isn't implemented yet")
    
    def execute(self, action: Action) -> None:
        if self.state.phase == Phase.BIDDING:
            self._execute_bidding(action)
        elif self.state.phase == Phase.NAMING_TRUMP:
            self._execute_naming_trump(action)
        elif self.state.phase == Phase.DISCARDING:
            self._execute_discarding(action)
        elif self.state.phase == Phase.PLAYING:
            self._execute_playing(action)
            
    def legal_actions(self, seat: int) -> dict:
        """What this player can do right now, for the client to show."""
        s = self.state

        if s.phase == Phase.BIDDING and seat == s.turn:
            if s.high_bid is None:
                lowest = 2
            elif seat == s.dealer:
                lowest = s.high_bid          # dealer may match
            else:
                lowest = s.high_bid + 1
            return {"type": "bid", "amounts": list(range(lowest, 5)), "can_pass": True}

        if s.phase == Phase.NAMING_TRUMP and seat == s.turn:
            return {"type": "name_trump", "suits": list(SUITS)}

        if s.phase == Phase.DISCARDING and seat not in s.discarded:
            return {"type": "discard", "cards": list(s.players[seat].hand), "min": 3, "max": 7}

        if s.phase == Phase.PLAYING and seat == s.turn:
            return {"type": "play", "cards": self._playable_cards(seat)}

        return {"type": "wait"}

    def _playable_cards(self, seat: int) -> list[Card]:
        hand = list(self.state.players[seat].hand)
        if not self.state.current_trick:
            return hand                                  # leader plays anything
        led = self.state.current_trick[0][1].suit
        following = [c for c in hand if c.suit == led]
        return following or hand                         # must follow if able

    # --- Bidding ---
    
    def _validate_bidding(self, action: Action) -> None:
        if not isinstance(action, (Bid, Pass)):
            raise InvalidAction("During bidding you can only bid or pass")
        if isinstance(action, Bid):
            if not 2 <= action.amount <= 4:
                raise IllegalMove("Bids must be between 2 and 4")
            high = self.state.high_bid
            if high is not None:
                if action.seat == self.state.dealer:
                    if action.amount < high:
                        raise IllegalMove(f"Dealer must bid at least {high}")
                elif action.amount <= high:
                    raise IllegalMove(f"You must bid more than {high}")

    def _execute_bidding(self, action: Action) -> None:
        s = self.state
        if isinstance(action, Bid):
            s.bids[action.seat] = action.amount
            s.high_bid = action.amount
            s.bidder = action.seat
        else:
            s.bids[action.seat] = None

        if action.seat == s.dealer:            # dealer acts last
            if s.bidder is None:
                self.start_hand(redeal=True)   # everyone passed
            else:
                s.phase = Phase.NAMING_TRUMP
                s.turn = s.bidder
        else:
            s.turn = (s.turn + 1) % 4
            
    # --- Naming Trump ---
    
    def _validate_naming_trump(self, action: Action) -> None:
        if not isinstance(action, NameTrump):
            raise InvalidAction("During naming trump you must name a suit")
        if action.suit not in SUITS:
            raise IllegalMove(f"'{action.suit}' isn't a valid suit")
        
    def _execute_naming_trump(self, action: Action) -> None:
        self.state.trump = action.suit
        self.state.phase = Phase.DISCARDING
        self.state.turn = self.state.bidder
        
    # --- Discarding ---

    def _validate_discarding(self, action: Action) -> None:
        s = self.state
        if not isinstance(action, Discard):
            raise InvalidAction("During discarding you can only discard")
        if action.seat in s.discarded:
            raise IllegalMove("You've already discarded")
        if not 3 <= len(action.cards) <= 7:
            raise IllegalMove("You must discard between 3 and 7 cards")
        if len(set(action.cards)) != len(action.cards):
            raise IllegalMove("You listed the same card twice")
        hand = s.players[action.seat].hand
        for card in action.cards:
            if card not in hand:
                raise IllegalMove(f"You don't have {card}")

    def _execute_discarding(self, action: Action) -> None:
        s = self.state
        hand = s.players[action.seat].hand
        for card in action.cards:
            hand.remove(card)
            s.discards.add(card)
        s.discarded.add(action.seat)

        if len(s.discarded) == 4:
            self._refill_hands()
            s.phase = Phase.PLAYING
            s.turn = s.bidder

    def _refill_hands(self) -> None:
        s = self.state
        for offset in range(1, 5):  # left of the dealer, ending with the dealer
            seat = (s.dealer + offset) % 4
            hand = s.players[seat].hand
            for card in s.deck.draw(6 - len(hand)):
                hand.add(card)
                
    # --- Playing ---

    def _validate_playing(self, action: Action) -> None:
        s = self.state
        if not isinstance(action, Play):
            raise InvalidAction("During play you can only play a card")
        hand = s.players[action.seat].hand
        if action.card not in hand:
            raise IllegalMove(f"You don't have {action.card}")
        if action.card not in self._playable_cards(action.seat):
            raise IllegalMove(f"You can't play {action.card} right now")

    def _execute_playing(self, action: Action) -> None:
        s = self.state
        s.players[action.seat].hand.remove(action.card)
        s.current_trick.append((action.seat, action.card))

        if len(s.current_trick) < 4:
            s.turn = (s.turn + 1) % 4
            return

        winner = self._trick_winner()
        winnings = s.team_of(winner).winnings
        for _, card in s.current_trick:
            winnings.add(card)
        s.last_trick = {"cards": list(s.current_trick), "winner": winner}
        s.current_trick.clear()
        s.tricks_played += 1
        s.turn = winner

        if s.tricks_played == 6:
            self._score_hand()

    def _trick_winner(self) -> int:
        trick = self.state.current_trick
        led = trick[0][1].suit
        trump = self.state.trump

        def strength(card):
            if card.suit == trump:
                return (2, RANK_VALUE[card.rank])
            if card.suit == led:
                return (1, RANK_VALUE[card.rank])
            return (0, 0)

        seat, _ = max(trick, key=lambda play: strength(play[1]))
        return seat

    # --- Scoring ---

    def _score_hand(self) -> None:
        s = self.state
        trump = s.trump
        bid_team = s.bidder % 2
        points = [0, 0]
        awards = {}

        # Which team captured each trump card
        trump_owner = {}
        for i, team in enumerate(s.teams):
            for card in team.winnings:
                if card.suit == trump:
                    trump_owner[card] = i

        # High and Low: highest and lowest trump played
        if trump_owner:
            high = max(trump_owner, key=lambda c: RANK_VALUE[c.rank])
            low = min(trump_owner, key=lambda c: RANK_VALUE[c.rank])
            awards["high"] = trump_owner[high]
            awards["low"] = trump_owner[low]

        # Jack: only if the jack of trump was played
        jack = Card("Jack", trump)
        if jack in trump_owner:
            awards["jack"] = trump_owner[jack]

        # Game: higher card-point total, ties go to the bidding team
        totals = [sum(GAME_POINTS.get(c.rank, 0) for c in team.winnings)
                  for team in s.teams]
        if totals[0] == totals[1]:
            awards["game"] = bid_team
        else:
            awards["game"] = 0 if totals[0] > totals[1] else 1

        for team_index in awards.values():
            points[team_index] += 1

        # Apply to scores
        made_bid = points[bid_team] >= s.high_bid
        for i, team in enumerate(s.teams):
            if i == bid_team and not made_bid:
                team.score -= s.high_bid
            else:
                team.score += points[i]

        s.hand_result = {
            "awards": awards,
            "points": points,
            "game_totals": totals,
            "bid_team": bid_team,
            "bid": s.high_bid,
            "made_bid": made_bid,
        }

        # Only the bidding team can win, and only on a made bid
        if made_bid and s.teams[bid_team].score >= 21:
            s.winner = bid_team
            s.phase = Phase.GAME_OVER
        else:
            s.phase = Phase.HAND_OVER
