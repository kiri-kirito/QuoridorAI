"""GameState: positions, walls, wall counts, current player, status, ply count.

See Section 10.1 of PLAN.md for the full field list and hashing rules.
Apply/undo must restore every search-relevant field.
"""

from typing import Union
from config import WALLS_PER_PLAYER, MAX_PLIES
from game.board import wall_edges
from game.move import PawnMove, WallMove
from game.player import (
    PLAYER_1,
    PLAYER_2,
    P1_START,
    P2_START,
    P1_GOAL_ROW,
    P2_GOAL_ROW,
    opponent,
)

# Game status
STATUS_ONGOING: str = "ongoing"
STATUS_P1_WON: str = "p1_won"
STATUS_P2_WON: str = "p2_won"
STATUS_DRAW: str = "draw"

# Undo record
class UndoRecord:
    __slots__ = (
        "move",
        "prev_p1_pos",
        "prev_p2_pos",
        "prev_p1_walls",
        "prev_p2_walls",
        "prev_player",
        "prev_status",
        "prev_ply_count",
        "prev_end_reason",
    )

    def __init__(
        self,
        move: Union[PawnMove, WallMove],
        prev_p1_pos: tuple[int, int],
        prev_p2_pos: tuple[int, int],
        prev_p1_walls: int,
        prev_p2_walls: int,
        prev_player: int,
        prev_status: str,
        prev_ply_count: int,
        prev_end_reason: Union[str, None],
    ):
        self.move = move
        self.prev_p1_pos = prev_p1_pos
        self.prev_p2_pos = prev_p2_pos
        self.prev_p1_walls = prev_p1_walls
        self.prev_p2_walls = prev_p2_walls
        self.prev_player = prev_player
        self.prev_status = prev_status
        self.prev_ply_count = prev_ply_count
        self.prev_end_reason = prev_end_reason


class GameState:
    """Explicit GameState as required by Section 10.1 of PLAN.md."""

    def __init__(
        self,
        p1_position: tuple[int, int] = P1_START,
        p2_position: tuple[int, int] = P2_START,
        walls: set[WallMove] | None = None,
        p1_walls_left: int = WALLS_PER_PLAYER,
        p2_walls_left: int = WALLS_PER_PLAYER,
        current_player: int = PLAYER_1,
        game_status: str = STATUS_ONGOING,
        ply_count: int = 0,
        end_reason: str | None = None,
    ):
        self.p1_position: tuple[int, int] = p1_position
        self.p2_position: tuple[int, int] = p2_position
        self.walls: set[WallMove] = set(walls) if walls else set()
        self.p1_walls_left: int = p1_walls_left
        self.p2_walls_left: int = p2_walls_left
        self.current_player: int = current_player
        self.game_status: str = game_status
        self.ply_count: int = ply_count
        self.end_reason: str | None = end_reason

        # Precomputed blocked edges for fast lookup
        self.blocked_edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
        for w in self.walls:
            for edge in wall_edges(w.row, w.col, w.orientation):
                self.blocked_edges.add(edge)

        self._undo_stack: list[UndoRecord] = []

    def is_terminal(self) -> bool:
        """Return True if game has finished."""
        return self.game_status != STATUS_ONGOING

    def state_key(self) -> tuple:
        """State key for repetition checks and hashing (Section 3.6, 10.1).

        Includes both positions, sorted wall set, both wall counts,
        and current_player. (ply_count is excluded so repetitions can match across plies).
        """
        sorted_walls = tuple(sorted(self.walls, key=lambda w: (w.row, w.col, w.orientation)))
        return (
            self.p1_position,
            self.p2_position,
            sorted_walls,
            self.p1_walls_left,
            self.p2_walls_left,
            self.current_player,
            self.game_status,
        )

    def __hash__(self) -> int:
        return hash(self.state_key())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameState):
            return False
        return self.state_key() == other.state_key()

    def clone(self) -> "GameState":
        """Return a deep copy of the game state."""
        cloned = GameState(
            p1_position=self.p1_position,
            p2_position=self.p2_position,
            walls=set(self.walls),
            p1_walls_left=self.p1_walls_left,
            p2_walls_left=self.p2_walls_left,
            current_player=self.current_player,
            game_status=self.game_status,
            ply_count=self.ply_count,
            end_reason=self.end_reason,
        )
        return cloned

    def apply(self, move: Union[PawnMove, WallMove]) -> None:
        """Apply a pawn move or wall placement, updating state and pushing undo info."""
        record = UndoRecord(
            move=move,
            prev_p1_pos=self.p1_position,
            prev_p2_pos=self.p2_position,
            prev_p1_walls=self.p1_walls_left,
            prev_p2_walls=self.p2_walls_left,
            prev_player=self.current_player,
            prev_status=self.game_status,
            prev_ply_count=self.ply_count,
            prev_end_reason=self.end_reason,
        )
        self._undo_stack.append(record)

        if isinstance(move, PawnMove):
            if self.current_player == PLAYER_1:
                self.p1_position = (move.row, move.col)
                if move.row == P1_GOAL_ROW:
                    self.game_status = STATUS_P1_WON
                    self.end_reason = "goal"
            else:
                self.p2_position = (move.row, move.col)
                if move.row == P2_GOAL_ROW:
                    self.game_status = STATUS_P2_WON
                    self.end_reason = "goal"
        elif isinstance(move, WallMove):
            self.walls.add(move)
            for edge in wall_edges(move.row, move.col, move.orientation):
                self.blocked_edges.add(edge)

            if self.current_player == PLAYER_1:
                self.p1_walls_left -= 1
            else:
                self.p2_walls_left -= 1

        self.ply_count += 1
        if self.game_status == STATUS_ONGOING and self.ply_count >= MAX_PLIES:
            self.game_status = STATUS_DRAW
            self.end_reason = "turn_cap"

        self.current_player = opponent(self.current_player)

    def undo(self, move: Union[PawnMove, WallMove] | None = None) -> None:
        """Undo the last applied move, restoring all search-relevant fields."""
        if not self._undo_stack:
            raise IndexError("Cannot undo from empty stack")

        record = self._undo_stack.pop()
        if move is not None and record.move != move:
            raise ValueError(f"Undo move mismatch: expected {move}, got {record.move}")

        if isinstance(record.move, WallMove):
            self.walls.remove(record.move)
            for edge in wall_edges(record.move.row, record.move.col, record.move.orientation):
                self.blocked_edges.remove(edge)

        self.p1_position = record.prev_p1_pos
        self.p2_position = record.prev_p2_pos
        self.p1_walls_left = record.prev_p1_walls
        self.p2_walls_left = record.prev_p2_walls
        self.current_player = record.prev_player
        self.game_status = record.prev_status
        self.ply_count = record.prev_ply_count
        self.end_reason = record.prev_end_reason
