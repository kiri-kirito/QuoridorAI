"""Pygame controls: mouse clicks, wall rotation, move input (Section 13)."""

from typing import Union
import pygame
from config import BOARD_SIZE
from game.state import GameState
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from interface.display import (
    BOARD_MARGIN_X,
    BOARD_MARGIN_Y,
    CELL_SIZE,
    WALL_THICKNESS,
    get_cell_rect,
)


class InputController:
    def __init__(self):
        self.wall_orientation: str = H
        self.status_message: str = ""

    def toggle_orientation(self):
        """Toggle active wall orientation between Horizontal and Vertical."""
        self.wall_orientation = V if self.wall_orientation == H else H

    def get_cell_at_pos(self, mx: int, my: int) -> tuple[int, int] | None:
        """Return (row, col) if mouse is inside cell, otherwise None."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                rect = get_cell_rect(r, c)
                if rect.collidepoint(mx, my):
                    return (r, c)
        return None

    def get_wall_anchor_at_pos(
        self, mx: int, my: int, orientation: str
    ) -> tuple[int, int] | None:
        """Detect if cursor is hovering over a wall placement groove.

        Anchors are 0..7.
        For H wall: groove is between row r and r+1, span across col and col+1.
        For V wall: groove is between col c and c+1, span across row and row+1.
        """
        pitch = CELL_SIZE + WALL_THICKNESS

        if orientation == H:
            # Check horizontal grooves
            for r in range(BOARD_SIZE - 1):
                y_top = BOARD_MARGIN_Y + (r + 1) * CELL_SIZE + r * WALL_THICKNESS - 4
                y_bot = y_top + WALL_THICKNESS + 8
                if y_top <= my <= y_bot:
                    # Determine column anchor
                    for c in range(BOARD_SIZE - 1):
                        x_left = BOARD_MARGIN_X + c * pitch
                        x_right = x_left + 2 * CELL_SIZE + WALL_THICKNESS
                        if x_left <= mx <= x_right:
                            return (r, c)
        else:  # V
            for c in range(BOARD_SIZE - 1):
                x_left = BOARD_MARGIN_X + (c + 1) * CELL_SIZE + c * WALL_THICKNESS - 4
                x_right = x_left + WALL_THICKNESS + 8
                if x_left <= mx <= x_right:
                    for r in range(BOARD_SIZE - 1):
                        y_top = BOARD_MARGIN_Y + r * pitch
                        y_bot = y_top + 2 * CELL_SIZE + WALL_THICKNESS
                        if y_top <= my <= y_bot:
                            return (r, c)

        return None

    def handle_event(
        self, event: pygame.event.Event, state: GameState
    ) -> Union[PawnMove, WallMove, None]:
        """Process Pygame user event and return a Move if triggered."""
        if state.is_terminal():
            return None

        # Toggle wall orientation with 'R' or Right Click
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.toggle_orientation()
            self.status_message = f"Wall orientation: {self.wall_orientation}"
            return None
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:  # Right-click
            self.toggle_orientation()
            self.status_message = f"Wall orientation: {self.wall_orientation}"
            return None

        # Left-click to select move or wall
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # 1. Check legal pawn click
            cell = self.get_cell_at_pos(mx, my)
            if cell is not None:
                pawn_move = PawnMove(cell[0], cell[1])
                legal_pawns = get_legal_pawn_moves(state)
                if pawn_move in legal_pawns:
                    self.status_message = ""
                    return pawn_move

            # 2. Check wall placement click
            anchor = self.get_wall_anchor_at_pos(mx, my, self.wall_orientation)
            if anchor is not None:
                wall = WallMove(anchor[0], anchor[1], self.wall_orientation)
                if is_legal_wall_move(state, wall):
                    self.status_message = ""
                    return wall
                else:
                    self.status_message = "Illegal wall placement (blocks path or overlaps)!"

        return None
