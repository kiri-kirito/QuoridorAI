"""Random AI baseline agent (Section 7.1).

Rules from Section 7.1:
- With probability 0.5, move the pawn to a random legal pawn move.
- Otherwise place a random legal wall (if none or no walls left, move the pawn).
- Uses seeded random.Random instance for all choices.
"""

from typing import Union
from random import Random
from agents.base_agent import Agent
from game.state import GameState
from game.player import PLAYER_1
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move


class RandomAgent(Agent):
    def __init__(self, name: str = "Random", rng: Random | None = None):
        super().__init__(name, rng)

    def choose_move(self, state: GameState) -> Union[PawnMove, WallMove]:
        legal_pawns = get_legal_pawn_moves(state)
        # Deterministic sorting to prevent any arbitrary order issues
        legal_pawns.sort(key=lambda m: (m.row, m.col))

        walls_left = (
            state.p1_walls_left
            if state.current_player == PLAYER_1
            else state.p2_walls_left
        )

        # Decide whether to attempt a wall placement (prob = 0.5)
        try_wall = (walls_left > 0) and (self.rng.random() >= 0.5)

        if try_wall:
            # Collect legal walls
            # Random shuffle of all 128 anchor/orientation combos using agent's seeded rng
            all_possible_walls = [
                WallMove(r, c, o)
                for r in range(8)
                for c in range(8)
                for o in (H, V)
            ]
            self.rng.shuffle(all_possible_walls)

            for wall in all_possible_walls:
                if is_legal_wall_move(state, wall):
                    return wall

        # Otherwise (or if no legal wall could be placed), pick random legal pawn move
        if legal_pawns:
            return self.rng.choice(legal_pawns)

        raise RuntimeError("No legal moves available for RandomAgent!")
