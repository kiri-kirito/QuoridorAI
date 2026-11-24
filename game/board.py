"""9x9 Quoridor board representation.

Cells are (row, col) with row 0 at the top, col 0 at the left.
Provides coordinate helpers and wall-edge calculations.
"""

from config import BOARD_SIZE

# Fixed neighbor order: up, down, left, right (Section 6.2 determinism)
DIRECTIONS: list[tuple[int, int]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def is_valid_position(row: int, col: int) -> bool:
    """Check if (row, col) is on the board."""
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def has_wall_between(
    blocked_edges: set[tuple[tuple[int, int], tuple[int, int]]],
    pos1: tuple[int, int],
    pos2: tuple[int, int],
) -> bool:
    """Check if a wall directly blocks movement between adjacent cells pos1 and pos2."""
    edge = (pos1, pos2) if pos1 < pos2 else (pos2, pos1)
    return edge in blocked_edges


def wall_edges(
    row: int, col: int, orientation: str
) -> tuple[tuple[tuple[int, int], tuple[int, int]], ...]:
    """Return the two edges blocked by a wall at (row, col, orientation).

    Each edge is ((r1, c1), (r2, c2)) in canonical order (smaller first).
    H wall at (r, c) blocks (r,c)<->(r+1,c) and (r,c+1)<->(r+1,c+1).
    V wall at (r, c) blocks (r,c)<->(r,c+1) and (r+1,c)<->(r+1,c+1).
    """
    if orientation == 'H':
        return (
            ((row, col), (row + 1, col)),
            ((row, col + 1), (row + 1, col + 1)),
        )
    else:  # 'V'
        return (
            ((row, col), (row, col + 1)),
            ((row + 1, col), (row + 1, col + 1)),
        )
