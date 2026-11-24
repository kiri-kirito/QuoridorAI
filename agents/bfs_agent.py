"""AI 1: BFS-based strategy agent (Section 7.2).

Specification from Section 7.2 of PLAN.md:
1. Compute D_AI and D_opp with BFS.
2. If walls remain and D_opp < D_AI (the opponent is strictly closer):
   - Among legal candidate walls, pick the one maximizing:
       gain = (D_opp_after - D_opp) - (D_AI_after - D_AI)
   - Only place it if that gain is at least 1. Break ties randomly (seeded).
3. Otherwise move one step along the shortest path (random seeded tie-break among equal paths).
"""

from typing import Union
from random import Random
from agents.base_agent import Agent
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2, goal_row, opponent
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from algorithms.bfs import bfs_shortest_distance, bfs_shortest_path


def get_candidate_wall_pool(state: GameState, opp_path: list[tuple[int, int]] | None) -> list[WallMove]:
    """Candidate walls as specified in Section 6.2 & 7.2:

    Walls blocking a step of opponent's shortest path, plus walls touching
    the cells around either pawn.
    """
    candidates: set[WallMove] = set()

    # 1. Walls around opponent's shortest path
    if opp_path and len(opp_path) >= 2:
        for i in range(len(opp_path) - 1):
            r1, c1 = opp_path[i]
            r2, c2 = opp_path[i + 1]
            # If step is vertical between (r, c) and (r+1, c): blocked by H walls at (min(r), c) and (min(r), c-1)
            if r1 != r2:
                r_top = min(r1, r2)
                for dc in (0, -1):
                    c = c1 + dc
                    if 0 <= r_top <= 7 and 0 <= c <= 7:
                        candidates.add(WallMove(r_top, c, H))
            # If step is horizontal between (r, c) and (r, c+1): blocked by V walls at (r, min(c)) and (r-1, min(c))
            elif c1 != c2:
                c_left = min(c1, c2)
                for dr in (0, -1):
                    r = r1 + dr
                    if 0 <= r <= 7 and 0 <= c_left <= 7:
                        candidates.add(WallMove(r, c_left, V))

    # 2. Walls touching the four cells around either pawn
    for pr, pc in (state.p1_position, state.p2_position):
        for dr in range(-2, 2):
            for dc in range(-2, 2):
                r = pr + dr
                c = pc + dc
                if 0 <= r <= 7 and 0 <= c <= 7:
                    candidates.add(WallMove(r, c, H))
                    candidates.add(WallMove(r, c, V))

    # Sort deterministically (orientation H before V, row, col)
    return sorted(candidates, key=lambda w: (w.orientation, w.row, w.col))


class BFSAgent(Agent):
    def __init__(self, name: str = "AI1_BFS", rng: Random | None = None):
        super().__init__(name, rng)

    def choose_move(self, state: GameState) -> Union[PawnMove, WallMove]:
        ai_player = state.current_player
        opp_player = opponent(ai_player)

        ai_pos = state.p1_position if ai_player == PLAYER_1 else state.p2_position
        opp_pos = state.p2_position if ai_player == PLAYER_1 else state.p1_position

        ai_goal = goal_row(ai_player)
        opp_goal = goal_row(opp_player)

        # 1. Compute D_AI and D_opp with BFS
        d_ai = bfs_shortest_distance(ai_pos, ai_goal, state.blocked_edges)
        d_opp = bfs_shortest_distance(opp_pos, opp_goal, state.blocked_edges)

        walls_left = (
            state.p1_walls_left if ai_player == PLAYER_1 else state.p2_walls_left
        )

        # 2. If walls remain and D_opp < D_AI:
        if walls_left > 0 and d_opp < d_ai:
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

            # Only place wall if gain is at least 1
            if best_gain >= 1 and best_walls:
                # Break ties randomly (seeded)
                return self.rng.choice(best_walls)

        # 3. Otherwise move one step along the shortest path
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
            # Random seeded tie-break among equal paths
            candidate_pawn_moves.sort(key=lambda m: (m.row, m.col))
            return self.rng.choice(candidate_pawn_moves)

        # Fallback to any legal pawn move
        return self.rng.choice(legal_pawns)
