"""Game engine: turns, win/draw detection, turn cap, repetition, move history.

Sections 3.5 and 3.6 of PLAN.md define the turn cap (200 plies)
and the threefold repetition draw rule.
"""

from typing import Union
from collections import defaultdict
from config import REPETITION_LIMIT
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_DRAW,
    STATUS_P1_WON,
    STATUS_P2_WON,
)
from game.move import PawnMove, WallMove
from game.rules import get_legal_pawn_moves, is_legal_wall_move


class GameEngine:
    """Manages game progression, history, threefold repetition, and move execution."""

    def __init__(self, state: GameState | None = None):
        self.state: GameState = state if state is not None else GameState()
        self.move_history: list[Union[PawnMove, WallMove]] = []
        # Repetition tracking: maps state_key -> count
        # Resets whenever a wall is placed (Section 3.6)
        self.state_history_counts: dict[tuple, int] = defaultdict(int)
        self.state_history_counts[self.state.state_key()] = 1

    def make_move(self, move: Union[PawnMove, WallMove]) -> bool:
        """Execute a move on the engine if it is legal and game is ongoing."""
        if self.state.is_terminal():
            return False

        if isinstance(move, PawnMove):
            legal_pawns = get_legal_pawn_moves(self.state)
            if move not in legal_pawns:
                return False
        elif isinstance(move, WallMove):
            if not is_legal_wall_move(self.state, move):
                return False
        else:
            return False

        # Apply move
        is_wall = isinstance(move, WallMove)
        self.state.apply(move)
        self.move_history.append(move)

        if is_wall:
            # Walls are permanent; reset repetition counter
            self.state_history_counts.clear()

        # Check threefold repetition
        if self.state.game_status == STATUS_ONGOING:
            key = self.state.state_key()
            self.state_history_counts[key] += 1
            if self.state_history_counts[key] >= REPETITION_LIMIT:
                self.state.game_status = STATUS_DRAW
                self.state.end_reason = "repetition"

        return True
