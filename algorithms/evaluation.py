"""Evaluation function for Quoridor positions (Section 5).

Formula (Section 5.1):
    E(s) = w1 * D_opp - w2 * D_AI + w3 * W_AI - w4 * W_opp

- Always evaluated from the ROOT AGENT's perspective (Section 5.2).
- Terminal states (agent perspective):
    - Agent win: +WIN_SCORE + remaining_depth (faster wins preferred).
    - Agent loss: -(WIN_SCORE + remaining_depth) (slower losses preferred).
    - Draw: 0.
- w1 is fixed at 1.0 (Section 5.4).
- Default baseline weights: [1.0, 1.0, 0.3, 0.3] (Section 5.5).
"""

from config import DEFAULT_WEIGHTS, WIN_SCORE
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_P1_WON,
    STATUS_P2_WON,
    STATUS_DRAW,
)
from game.player import PLAYER_1, PLAYER_2, goal_row, opponent
from algorithms.bfs import bfs_shortest_distance


def terminal_score(state: GameState, root_agent: int, remaining_depth: int = 0) -> float:
    """Return terminal utility score from root_agent's perspective."""
    if state.game_status == STATUS_DRAW:
        return 0.0

    winner = PLAYER_1 if state.game_status == STATUS_P1_WON else PLAYER_2
    if winner == root_agent:
        return float(WIN_SCORE + remaining_depth)
    else:
        return float(-(WIN_SCORE + remaining_depth))


def evaluate(
    state: GameState,
    root_agent: int,
    weights: list[float] | tuple[float, ...] = DEFAULT_WEIGHTS,
) -> float:
    """Evaluate non-terminal state from root_agent's perspective."""
    if state.is_terminal():
        return terminal_score(state, root_agent, remaining_depth=0)

    w1, w2, w3, w4 = weights

    opp_player = opponent(root_agent)

    ai_pos = state.p1_position if root_agent == PLAYER_1 else state.p2_position
    opp_pos = state.p2_position if root_agent == PLAYER_1 else state.p1_position

    ai_goal = goal_row(root_agent)
    opp_goal = goal_row(opp_player)

    d_ai = bfs_shortest_distance(ai_pos, ai_goal, state.blocked_edges)
    d_opp = bfs_shortest_distance(opp_pos, opp_goal, state.blocked_edges)

    w_ai = state.p1_walls_left if root_agent == PLAYER_1 else state.p2_walls_left
    w_opp = state.p2_walls_left if root_agent == PLAYER_1 else state.p1_walls_left

    score = (w1 * d_opp) - (w2 * d_ai) + (w3 * w_ai) - (w4 * w_opp)
    return float(score)
