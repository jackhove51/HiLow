from __future__ import annotations

from enum import Enum
import random

from engine.actions import Action
from engine.cards import Card, Pile, Deck
from engine.player import Player, Team


class Phase(Enum):
    BIDDING = "bidding"
    NAMING_TRUMP = "naming_trump"
    DISCARDING = "discarding"
    PLAYING = "playing"
    HAND_OVER = "hand_over"
    GAME_OVER = "game_over"


class GameState:
    def __init__(self, players: list[Player], seed: int | None = None, winner: int | None = None):
        self.players = sorted(players, key=lambda p: p.seat)
        if [p.seat for p in self.players] != [0, 1, 2, 3]:
            raise ValueError("Need exactly 4 players in seats 0-3")
        self.teams = [Team([self.players[0], self.players[2]]), Team([self.players[1], self.players[3]])]
        self.rng = random.Random(seed)
        self.winner = winner
        self.deck: Deck | None = None
        self.discards: Pile | None = None
        self.phase: Phase = Phase.BIDDING
        self.bids: dict[int, int | None] = {}
        self.discarded: set[int] = set()
        self.current_trick: list[tuple[int, Card]] = []
        self.log: list[Action] = []
        self.high_bid: int | None = None
        self.bidder: int | None = None
        self.trump: str | None = None
        self.dealer: int = 0
        self.turn: int = 0
        self.hand_number: int = 0
        self.tricks_played: int = 0
        self.hand_result: dict | None = None
        self.last_trick: dict | None = None
        
    @property
    def current_player(self) -> Player:
        return self.players[self.turn]
    
    def player_by_id(self, player_id: str) -> Player:
        for player in self.players:
            if player.id == player_id:
                return player
        raise ValueError(f"No player with id '{player_id}'")
    
    def team_of(self, seat: int) -> Team:
        return self.teams[seat % 2]