"""Player and pawn information.

Player 1 starts at (8, 4), goal row 0.
Player 2 starts at (0, 4), goal row 8.
Player 1 moves first (Section 3.1).
"""

PLAYER_1: int = 1
PLAYER_2: int = 2

P1_START: tuple[int, int] = (8, 4)
P2_START: tuple[int, int] = (0, 4)

P1_GOAL_ROW: int = 0
P2_GOAL_ROW: int = 8


def opponent(player: int) -> int:
    """Return the other player."""
    return PLAYER_2 if player == PLAYER_1 else PLAYER_1


def start_position(player: int) -> tuple[int, int]:
    """Return the starting position for a player."""
    return P1_START if player == PLAYER_1 else P2_START


def goal_row(player: int) -> int:
    """Return the goal row for a player."""
    return P1_GOAL_ROW if player == PLAYER_1 else P2_GOAL_ROW
