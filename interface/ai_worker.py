"""Synchronous AI worker used for the PvAI interface."""

from random import Random

from agents.alphabeta_agent import AlphaBetaAgent
from agents.bfs_agent import BFSAgent
from agents.ga_agent import GAAgent
from agents.random_agent import RandomAgent
from game.state import GameState
from game.move import PawnMove, WallMove


def choose_ai_move(
    state: GameState,
    difficulty: str,
    rng: Random,
) -> PawnMove | WallMove:
    """Choose a move from a stable state snapshot and difficulty setting."""
    snapshot = state.clone()

    if difficulty == "Easy":
        agent = RandomAgent(name="Random", rng=rng)
    elif difficulty == "Medium":
        agent = AlphaBetaAgent(name="AI3", depth=2, time_limit=2.0, rng=rng)
    elif difficulty == "Hard":
        agent = GAAgent(name="AI4", depth=3, time_limit=2.0, rng=rng)
    else:
        agent = BFSAgent(name="AI1", rng=rng)

    return agent.choose_move(snapshot)
