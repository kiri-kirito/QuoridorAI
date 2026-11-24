"""AI 3: Minimax + Alpha-Beta agent (Section 7.4)."""

from typing import Union
from random import Random
from config import DEFAULT_DEPTH, DEFAULT_WEIGHTS
from agents.base_agent import Agent
from game.state import GameState
from game.move import PawnMove, WallMove
from algorithms.search import choose_move_iterative_deepening, SearchStats


class AlphaBetaAgent(Agent):
    def __init__(
        self,
        name: str = "AI3_AlphaBeta",
        depth: int = DEFAULT_DEPTH,
        weights: list[float] | tuple[float, ...] = DEFAULT_WEIGHTS,
        time_limit: float | None = None,
        rng: Random | None = None,
    ):
        super().__init__(name, rng)
        self.depth = depth
        self.weights = weights
        self.time_limit = time_limit
        self.last_stats: SearchStats | None = None

    def choose_move(self, state: GameState) -> Union[PawnMove, WallMove]:
        move, stats = choose_move_iterative_deepening(
            state=state,
            root_agent=state.current_player,
            use_alpha_beta=True,
            max_depth=self.depth,
            time_limit=self.time_limit,
            rng=self.rng,
            weights=self.weights,
        )
        self.last_stats = stats
        return move
