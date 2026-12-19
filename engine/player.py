from engine.cards import Pile

class Player:
    def __init__(self, id: str, name: str, seat: int, hand: Pile | None = None):
        if not 0 <= seat <= 3:
            raise ValueError(f"Seat must be between 0 and 3, got {seat}")
        self.id = id
        self.name = name
        self.seat = seat
        self.hand = Pile(f"{name}'s Hand") if hand is None else hand
        
    @property
    def team_index(self) -> int:
        return self.seat % 2
    
    @property
    def next_seat(self) -> int:
        return (self.seat + 1) % 4
    
    
class Team:
    def __init__(self, players: list[Player], winnings: Pile | None = None, score: int = 0):
        if len(players) != 2:
            raise ValueError(f"A team must have exactly 2 players, got {len(players)}")
        if players[0].team_index != players[1].team_index:
            raise ValueError(f"{players[0].name} and {players[1].name} aren't partners")
        self.players = list(players)
        self.winnings = Pile(f"{self.players[0].name} and {self.players[1].name}'s Winnings") if winnings is None else winnings
        self.score = score
        
    @property
    def team_index(self) -> int:
        return self.players[0].team_index
    
    def reset_for_hand(self):
        self.winnings.clear()