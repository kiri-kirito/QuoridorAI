"""BFS pathfinding, shortest path length, reachability and wall-blocking validation.

Sections 4, 5.1, and 6.5 of PLAN.md:
- Fixed neighbor order: UP (-1, 0), DOWN (1, 0), LEFT (0, -1), RIGHT (0, 1) for determinism.
- For path length and reachability, BFS ignores the opponent pawn (Section 5.1).
- Precomputed neighbor structures / flat arrays for speed.
"""

from collections import deque
from config import BOARD_SIZE
from game.board import is_valid_position, DIRECTIONS, wall_edges, has_wall_between
from game.player import PLAYER_1, PLAYER_2, goal_row
from game.move import WallMove


# Precompute standard board graph adjacency list (unblocked)
# Cell index = r * BOARD_SIZE + c
def _precompute_grid_adj() -> list[list[tuple[int, int]]]:
    adj = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            neighbors = []
            for dr, dc in DIRECTIONS:
                nr, nc = r + dr, c + dc
                if is_valid_position(nr, nc):
                    neighbors.append((nr, nc))
            adj.append(neighbors)
    return adj


_GRID_ADJ: list[list[tuple[int, int]]] = _precompute_grid_adj()


def get_neighbors(
    pos: tuple[int, int],
    blocked_edges: set[tuple[tuple[int, int], tuple[int, int]]],
) -> list[tuple[int, int]]:
    """Return valid unblocked neighbors for cell pos in fixed order (UP, DOWN, LEFT, RIGHT)."""
    r, c = pos
    flat_idx = r * BOARD_SIZE + c
    potential = _GRID_ADJ[flat_idx]
    legal = []
    for nxt in potential:
        if not has_wall_between(blocked_edges, pos, nxt):
            legal.append(nxt)
    return legal


def bfs_shortest_distance(
    start: tuple[int, int],
    target_row: int,
    blocked_edges: set[tuple[tuple[int, int], tuple[int, int]]],
) -> int:
    """Compute the shortest path distance (number of steps) from start to target_row.

    Ignores opponent pawn as per Section 5.1.
    Returns -1 if target_row is unreachable.
    """
    if start[0] == target_row:
        return 0

    dist = [-1] * (BOARD_SIZE * BOARD_SIZE)
    start_idx = start[0] * BOARD_SIZE + start[1]
    dist[start_idx] = 0

    queue = deque([start])

    while queue:
        curr = queue.popleft()
        curr_idx = curr[0] * BOARD_SIZE + curr[1]
        curr_dist = dist[curr_idx]

        if curr[0] == target_row:
            return curr_dist

        for nxt in get_neighbors(curr, blocked_edges):
            nxt_idx = nxt[0] * BOARD_SIZE + nxt[1]
            if dist[nxt_idx] == -1:
                dist[nxt_idx] = curr_dist + 1
                if nxt[0] == target_row:
                    return curr_dist + 1
                queue.append(nxt)

    return -1


def bfs_shortest_path(
    start: tuple[int, int],
    target_row: int,
    blocked_edges: set[tuple[tuple[int, int], tuple[int, int]]],
) -> list[tuple[int, int]] | None:
    """Compute one deterministic shortest path from start to target_row.

    Returns list of positions [start, ..., (target_row, c)], or None if unreachable.
    Deterministic due to fixed neighbor order.
    """
    if start[0] == target_row:
        return [start]

    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    queue = deque([start])

    target_cell: tuple[int, int] | None = None

    while queue:
        curr = queue.popleft()
        if curr[0] == target_row:
            target_cell = curr
            break

        for nxt in get_neighbors(curr, blocked_edges):
            if nxt not in parent:
                parent[nxt] = curr
                if nxt[0] == target_row:
                    target_cell = nxt
                    queue.clear()
                    break
                queue.append(nxt)

    if target_cell is None:
        return None

    # Reconstruct path
    path = []
    curr = target_cell
    while curr is not None:
        path.append(curr)
        curr = parent[curr]
    path.reverse()
    return path


def bfs_has_path(
    start: tuple[int, int],
    target_row: int,
    blocked_edges: set[tuple[tuple[int, int], tuple[int, int]]],
) -> bool:
    """Return True if start can reach target_row, False otherwise."""
    return bfs_shortest_distance(start, target_row, blocked_edges) != -1


def is_wall_legal_fast(state, wall: WallMove) -> bool:
    """Full wall legality check using optimized BFS."""
    # Local check to avoid circular imports at top level if any
    from game.rules import is_wall_placement_valid_syntax_and_overlap

    if not is_wall_placement_valid_syntax_and_overlap(state, wall):
        return False

    new_edges = wall_edges(wall.row, wall.col, wall.orientation)
    temp_blocked = state.blocked_edges.union(new_edges)

    if not bfs_has_path(state.p1_position, goal_row(PLAYER_1), temp_blocked):
        return False
    return bfs_has_path(state.p2_position, goal_row(PLAYER_2), temp_blocked)
