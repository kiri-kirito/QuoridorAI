"""Held-out opponent variants (Section 7.7 of PLAN.md).

1. HO-1 (AI 1 Aggressive): As AI 1 (Section 7.2) but without the condition
   D_opp < D_AI: places the best available wall whenever the gain is >= 1
   and walls remain.
2. HO-2 (AI 3 Path-Only): AI 3 with fixed hand-set weights [1.0, 1.0, 0.0, 0.0],
   so it ignores wall counts.
"""

from random import Random
from typing import Union
from agents.bfs_agent import BFSAgent, get_candidate_wall_pool
from agents.alphabeta_agent import AlphaBetaAgent
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2, goal_row, opponent
from game.move import PawnMove, WallMove
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from algorithms.bfs import bfs_shortest_distance, bfs_shortest_path


class AI1Aggressive(BFSAgent):
    """HO-1: Places the best wall whenever gain >= 1, regardless of D_opp < D_AI."""

    def __init__(self, name: str = "HO1_Aggressive", rng: Random | None = None):
        super().__init__(name, rng)

    def choose_move(self, state: GameState) -> Union[PawnMove, WallMove]:
        ai_player = state.current_player
        opp_player = opponent(ai_player)

        ai_pos = state.p1_position if ai_player == PLAYER_1 else state.p2_position
        opp_pos = state.p2_position if ai_player == PLAYER_1 else state.p1_position

        ai_goal = goal_row(ai_player)
        opp_goal = goal_row(opp_player)

        d_ai = bfs_shortest_distance(ai_pos, ai_goal, state.blocked_edges)
        d_opp = bfs_shortest_distance(opp_pos, opp_goal, state.blocked_edges)

        walls_left = (
            state.p1_walls_left if ai_player == PLAYER_1 else state.p2_walls_left
        )

        # Places best available wall whenever gain >= 1 and walls remain
        if walls_left > 0:
            opp_path = bfs_shortest_path(opp_pos, opp_goal, state.blocked_edges)
            wall_pool = get_candidate_wall_pool(state, opp_path)

            best_gain = -999
            best_walls: list[WallMove] = []

            for wall in wall_pool:
                if not is_legal_wall_move(state, wall):
                    continue

                state.apply(wall)
                d_ai_after = bfs_shortest_distance(ai_pos, ai_goal, state.blocked_edges)
                d_opp_after = bfs_shortest_distance(opp_pos, opp_goal, state.blocked_edges)
                state.undo(wall)

                gain = (d_opp_after - d_opp) - (d_ai_after - d_ai)
                if gain > best_gain:
                    best_gain = gain
                    best_walls = [wall]
                elif gain == best_gain:
                    best_walls.append(wall)

            if best_gain >= 1 and best_walls:
                return self.rng.choice(best_walls)

        # Otherwise follow shortest path
        legal_pawns = get_legal_pawn_moves(state)
        best_pawn_dist = 999
        candidate_pawn_moves: list[PawnMove] = []

        for pm in legal_pawns:
            state.apply(pm)
            dist_after = bfs_shortest_distance(
                (pm.row, pm.col), ai_goal, state.blocked_edges
            )
            state.undo(pm)

            if dist_after < best_pawn_dist:
                best_pawn_dist = dist_after
                candidate_pawn_moves = [pm]
            elif dist_after == best_pawn_dist:
                candidate_pawn_moves.append(pm)

        if candidate_pawn_moves:
            candidate_pawn_moves.sort(key=lambda m: (m.row, m.col))
            return self.rng.choice(candidate_pawn_moves)

        return self.rng.choice(legal_pawns)


class AI3PathOnly(AlphaBetaAgent):
    """HO-2: AI 3 with fixed hand-set weights [1.0, 1.0, 0.0, 0.0] (ignores walls)."""

    def __init__(
        self,
        name: str = "HO2_PathOnly",
        depth: int = 2,
        time_limit: float | None = None,
        rng: Random | None = None,
    ):
        super().__init__(
            name=name,
            depth=depth,
            weights=[1.0, 1.0, 0.0, 0.0],
            time_limit=time_limit,
            rng=rng,
        )
