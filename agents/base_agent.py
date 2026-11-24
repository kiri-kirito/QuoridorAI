"""Base Agent interface for QuoriGen AI."""

from abc import ABC, abstractmethod
from typing import Union
from random import Random
from game.state import GameState
from game.move import PawnMove, WallMove


class Agent(ABC):
    """Abstract base class for all Quoridor agents."""

    def __init__(self, name: str, rng: Random | None = None):
        self.name: str = name
        self.rng: Random = rng if rng is not None else Random(366)

    @abstractmethod
    def choose_move(self, state: GameState) -> Union[PawnMove, WallMove]:
        """Select and return a legal move for the current player in state."""
        pass
