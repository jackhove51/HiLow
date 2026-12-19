class GameError(Exception):
    """Base class for game-related errors."""
    pass

class NotEnoughCards(GameError):
    """Raised when there are not enough cards to perform an action."""
    pass

class CardNotFound(GameError):
    """Raised when a specific card is not found in a pile."""
    pass

class NotYourTurn(GameError):
    """Raised when a player attempts to play out of turn."""
    pass

class IllegalMove(GameError):
    """Raised when a player attempts to break the game's rules."""
    pass

class InvalidAction(GameError):
    """Raised when a player attempts a malformed or unrecognized action."""
    pass