"""ASCII board printer: show pawns, walls and counts in the terminal (Section 20.6)."""

from config import BOARD_SIZE
from game.state import GameState
from game.move import H, V


def render_board(state: GameState) -> str:
    """Render the 9x9 board with pawns and walls into a readable ASCII string."""
    lines = []
    lines.append(f"Turn: Player {state.current_player} | Status: {state.game_status} | Ply: {state.ply_count}")
    lines.append(f"P1 (1): {state.p1_position} [Walls left: {state.p1_walls_left}] (Goal: Row 0)")
    lines.append(f"P2 (2): {state.p2_position} [Walls left: {state.p2_walls_left}] (Goal: Row 8)")
    lines.append("   " + " ".join(f" {c} " for c in range(BOARD_SIZE)))

    # Collect walls for easy lookup
    h_walls = {(w.row, w.col) for w in state.walls if w.orientation == H}
    v_walls = {(w.row, w.col) for w in state.walls if w.orientation == V}

    for r in range(BOARD_SIZE):
        # Row with cells
        row_str = f" {r} "
        for c in range(BOARD_SIZE):
            if state.p1_position == (r, c):
                cell_char = " 1 "
            elif state.p2_position == (r, c):
                cell_char = " 2 "
            else:
                cell_char = " . "
            row_str += cell_char

            # Vertical wall between (r, c) and (r, c+1)
            if c < BOARD_SIZE - 1:
                # Wall anchor could be at (r, c) or (r-1, c)
                if (r, c) in v_walls or (r - 1, c) in v_walls:
                    row_str += "|"
                else:
                    row_str += " "
        lines.append(row_str)

        # Horizontal wall line between row r and r+1
        if r < BOARD_SIZE - 1:
            h_line = "   "
            for c in range(BOARD_SIZE):
                # Wall anchor could be at (r, c) or (r, c-1)
                if (r, c) in h_walls or (r, c - 1) in h_walls:
                    h_line += "---"
                else:
                    h_line += "   "
                if c < BOARD_SIZE - 1:
                    h_line += "+"
            lines.append(h_line)

    return "\n".join(lines)


def print_board(state: GameState) -> None:
    """Print the ASCII board to stdout."""
    print(render_board(state))
