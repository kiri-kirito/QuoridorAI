"""Quoridor rules: pawn moves, jumps, wall legality.

Sections 3.3 and 3.4 of PLAN.md define the wall and jump rules.
"""

from typing import TYPE_CHECKING
from config import BOARD_SIZE, WALLS_PER_PLAYER
from game.board import is_valid_position, wall_edges, has_wall_between
from game.move import PawnMove, WallMove, H, V
from game.player import PLAYER_1, PLAYER_2, goal_row

if TYPE_CHECKING:
    from game.state import GameState


def get_legal_pawn_moves(state: "GameState") -> list[PawnMove]:
    """Return all legal pawn moves (including jumps) for state.current_player."""
    mover = state.current_player
    p_curr = state.p1_position if mover == PLAYER_1 else state.p2_position
    p_opp = state.p2_position if mover == PLAYER_1 else state.p1_position
    blocked = state.blocked_edges

    legal_moves: list[PawnMove] = []
    # Up, Down, Left, Right
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for dr, dc in directions:
        adj = (p_curr[0] + dr, p_curr[1] + dc)
        if not is_valid_position(adj[0], adj[1]):
            continue
        if has_wall_between(blocked, p_curr, adj):
            continue

        if adj != p_opp:
            # Free cell, normal move
            legal_moves.append(PawnMove(adj[0], adj[1]))
        else:
            # Opponent is adjacent! Check straight jump
            straight = (p_opp[0] + dr, p_opp[1] + dc)
            can_straight_jump = (
                is_valid_position(straight[0], straight[1])
                and not has_wall_between(blocked, p_opp, straight)
            )

            if can_straight_jump:
                legal_moves.append(PawnMove(straight[0], straight[1]))
            else:
                # Straight jump blocked by wall or board edge -> Diagonal jumps
                if dr != 0:  # Moving vertically, perpendicular is horizontal
                    perp_dirs = [(0, -1), (0, 1)]
                else:  # Moving horizontally, perpendicular is vertical
                    perp_dirs = [(-1, 0), (1, 0)]

                for pdr, pdc in perp_dirs:
                    diag = (p_opp[0] + pdr, p_opp[1] + pdc)
                    if not is_valid_position(diag[0], diag[1]):
                        continue
                    if has_wall_between(blocked, p_opp, diag):
                        continue
                    legal_moves.append(PawnMove(diag[0], diag[1]))

    return legal_moves


def is_wall_placement_valid_syntax_and_overlap(
    state: "GameState", wall: WallMove
) -> bool:
    """Check bounds, walls left, overlap and crossing without reachability check."""
    walls_left = state.p1_walls_left if state.current_player == PLAYER_1 else state.p2_walls_left
    if walls_left <= 0:
        return False

    r, c, o = wall.row, wall.col, wall.orientation
    if not (0 <= r <= BOARD_SIZE - 2 and 0 <= c <= BOARD_SIZE - 2):
        return False
    if o not in (H, V):
        return False

    # Check exact overlap
    if wall in state.walls:
        return False

    # Check crossing (same anchor, different orientation)
    other_o = V if o == H else H
    if WallMove(r, c, other_o) in state.walls:
        return False

    # Check shared half-wall segment overlap with same orientation
    if o == H:
        if WallMove(r, c - 1, H) in state.walls or WallMove(r, c + 1, H) in state.walls:
            return False
    elif o == V:
        if WallMove(r - 1, c, V) in state.walls or WallMove(r + 1, c, V) in state.walls:
            return False

    return True


def is_legal_wall_move(state: "GameState", wall: WallMove) -> bool:
    """Full wall legality check (delegates to optimized BFS validator)."""
    from algorithms.bfs import is_wall_legal_fast
    return is_wall_legal_fast(state, wall)
