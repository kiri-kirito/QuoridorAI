"""Complete and candidate move generators with move ordering (Section 6.2).

Two separate generators:
1. generate_all_legal_moves(state) -> complete reference set.
2. generate_candidate_moves(state, k) -> strategically selected subset with total ordering.
"""

from typing import Union
from config import K_CANDIDATE_WALLS
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2, goal_row, opponent
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from algorithms.bfs import bfs_shortest_distance, bfs_shortest_path
from agents.bfs_agent import get_candidate_wall_pool


def generate_all_legal_moves(state: GameState) -> list[Union[PawnMove, WallMove]]:
    """Complete move generator: all legal pawn moves + all legal wall placements.

    Used as the reference generator for tests and benchmark positions.
    """
    legal_moves: list[Union[PawnMove, WallMove]] = []

    # 1. Pawn moves (sorted deterministically)
    pawns = get_legal_pawn_moves(state)
    pawns.sort(key=lambda m: (m.row, m.col))
    legal_moves.extend(pawns)

    # 2. Wall moves if player has walls
    walls_left = (
        state.p1_walls_left if state.current_player == PLAYER_1 else state.p2_walls_left
    )
    if walls_left > 0:
        for r in range(8):
            for c in range(8):
                for o in (H, V):
                    w = WallMove(r, c, o)
                    if is_legal_wall_move(state, w):
                        legal_moves.append(w)

    return legal_moves


def generate_candidate_moves(
    state: GameState, k: int = K_CANDIDATE_WALLS
) -> list[Union[PawnMove, WallMove]]:
    """Candidate move generator as specified in Section 6.2 of PLAN.md:

    1. Pawn moves: all legal pawn moves including jumps (always included).
    2. Reference path: opponent's BFS shortest path (fixed neighbor order).
    3. Wall pool: legal walls blocking opponent's path + walls touching cells around either pawn.
    4. Scoring and cap: score each wall by (D_opp_after - D_opp) - (D_AI_after - D_AI).
       Keep at most K walls (default K = 16). Walls with negative score are dropped
       unless fewer than 4 walls remain.
    5. Total order for ties: score (descending), orientation (H before V), row, col.
       No set/dict dependence.
    6. If agent has no walls left, returns pawn moves only.
    """
    current_p = state.current_player
    opp_p = opponent(current_p)

    ai_pos = state.p1_position if current_p == PLAYER_1 else state.p2_position
    opp_pos = state.p2_position if current_p == PLAYER_1 else state.p1_position

    ai_goal = goal_row(current_p)
    opp_goal = goal_row(opp_p)

    # 1. Pawn moves (always included, ordered by proximity to goal)
    legal_pawns = get_legal_pawn_moves(state)

    def pawn_order_key(pm: PawnMove) -> tuple[int, int, int]:
        # Sort by distance to goal (smaller is better), then row, then col
        dist = abs(pm.row - ai_goal)
        return (dist, pm.row, pm.col)

    legal_pawns.sort(key=pawn_order_key)

    walls_left = (
        state.p1_walls_left if current_p == PLAYER_1 else state.p2_walls_left
    )
    if walls_left <= 0:
        return list(legal_pawns)

    # 2. Reference path
    opp_path = bfs_shortest_path(opp_pos, opp_goal, state.blocked_edges)

    # 3. Wall pool
    raw_pool = get_candidate_wall_pool(state, opp_path)

    d_ai_before = bfs_shortest_distance(ai_pos, ai_goal, state.blocked_edges)
    d_opp_before = bfs_shortest_distance(opp_pos, opp_goal, state.blocked_edges)

    scored_walls: list[tuple[float, WallMove]] = []

    for wall in raw_pool:
        if not is_legal_wall_move(state, wall):
            continue

        state.apply(wall)
        d_ai_after = bfs_shortest_distance(ai_pos, ai_goal, state.blocked_edges)
        d_opp_after = bfs_shortest_distance(opp_pos, opp_goal, state.blocked_edges)
        state.undo(wall)

        gain = (d_opp_after - d_opp_before) - (d_ai_after - d_ai_before)
        scored_walls.append((gain, wall))

    # Total tie-break sort: score (high to low), orientation (H before V: H=0, V=1), row, col
    def wall_sort_key(item: tuple[float, WallMove]):
        score, w = item
        o_val = 0 if w.orientation == H else 1
        return (-score, o_val, w.row, w.col)

    scored_walls.sort(key=wall_sort_key)

    # Filter negative scores unless fewer than 4 walls remain
    non_negative = [item for item in scored_walls if item[0] >= 0]
    if len(non_negative) >= 4:
        selected_walls = non_negative[:k]
    else:
        selected_walls = scored_walls[:k]

    candidate_walls = [w for _, w in selected_walls]

    # Combined candidate list: pawn moves first, then candidate walls
    combined: list[Union[PawnMove, WallMove]] = []
    combined.extend(legal_pawns)
    combined.extend(candidate_walls)
    return combined
