"""Pygame display: draws the board, pawns, walls and wall counts (Section 13).

Dimensions:
- 9x9 board with cells and grooves between cells for walls.
- Side/top/bottom panel for wall counts, status, and instructions.
"""

import pygame
from config import BOARD_SIZE
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_P1_WON,
    STATUS_P2_WON,
    STATUS_DRAW,
)
from game.player import PLAYER_1, PLAYER_2
from game.move import PawnMove, WallMove, H, V

# Layout geometry
CELL_SIZE = 54
WALL_THICKNESS = 10
BOARD_MARGIN_X = 50
BOARD_MARGIN_Y = 100
BOARD_PIXEL_SIZE = BOARD_SIZE * CELL_SIZE + (BOARD_SIZE - 1) * WALL_THICKNESS

SCREEN_WIDTH = BOARD_PIXEL_SIZE + 2 * BOARD_MARGIN_X
SCREEN_HEIGHT = BOARD_PIXEL_SIZE + BOARD_MARGIN_Y + 120

# Color palette
COLOR_BG = (35, 39, 42)
COLOR_PANEL = (44, 47, 51)
COLOR_GRID_BG = (54, 57, 63)
COLOR_CELL = (114, 137, 218)
COLOR_CELL_HOVER = (140, 160, 235)
COLOR_MOVE_HILIGHT = (67, 181, 129)

COLOR_P1 = (250, 166, 26)     # Amber / Gold for P1
COLOR_P2 = (240, 71, 71)      # Coral / Red for P2

COLOR_WALL = (153, 170, 181)
COLOR_WALL_P1 = (250, 166, 26)
COLOR_WALL_P2 = (240, 71, 71)
COLOR_PREVIEW_VALID = (67, 181, 129, 180)    # Translucent green
COLOR_PREVIEW_INVALID = (240, 71, 71, 180)  # Translucent red

COLOR_TEXT = (255, 255, 255)
COLOR_TEXT_MUTED = (185, 187, 190)


def get_cell_rect(row: int, col: int) -> pygame.Rect:
    """Return the pixel Rect of board cell (row, col)."""
    x = BOARD_MARGIN_X + col * (CELL_SIZE + WALL_THICKNESS)
    y = BOARD_MARGIN_Y + row * (CELL_SIZE + WALL_THICKNESS)
    return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)


def get_wall_rect(row: int, col: int, orientation: str) -> pygame.Rect:
    """Return pixel Rect for a 2-cell wall anchored at intersection (row, col).

    row, col in 0..7.
    """
    if orientation == H:
        x = BOARD_MARGIN_X + col * (CELL_SIZE + WALL_THICKNESS)
        y = BOARD_MARGIN_Y + (row + 1) * CELL_SIZE + row * WALL_THICKNESS
        w = 2 * CELL_SIZE + WALL_THICKNESS
        h = WALL_THICKNESS
    else:  # V
        x = BOARD_MARGIN_X + (col + 1) * CELL_SIZE + col * WALL_THICKNESS
        y = BOARD_MARGIN_Y + row * (CELL_SIZE + WALL_THICKNESS)
        w = WALL_THICKNESS
        h = 2 * CELL_SIZE + WALL_THICKNESS
    return pygame.Rect(x, y, w, h)


class BoardRenderer:
    def __init__(self, surface: pygame.Surface):
        self.surface = surface
        self.font_title = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_body = pygame.font.SysFont("Arial", 16)
        self.font_small = pygame.font.SysFont("Arial", 13)

    def draw(
        self,
        state: GameState,
        legal_pawns: list[PawnMove],
        hover_wall: WallMove | None,
        is_wall_valid: bool,
        status_message: str = "",
    ):
        """Draw complete frame: background, info header, board, walls, pawns, highlights."""
        self.surface.fill(COLOR_BG)

        # Header panel
        self._draw_header(state)

        # Board background
        board_rect = pygame.Rect(
            BOARD_MARGIN_X - 6,
            BOARD_MARGIN_Y - 6,
            BOARD_PIXEL_SIZE + 12,
            BOARD_PIXEL_SIZE + 12,
        )
        pygame.draw.rect(self.surface, COLOR_GRID_BG, board_rect, border_radius=6)

        # Cells & legal move highlights
        legal_set = {(m.row, m.col) for m in legal_pawns}
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                rect = get_cell_rect(r, c)
                if (r, c) in legal_set:
                    pygame.draw.rect(self.surface, COLOR_MOVE_HILIGHT, rect, border_radius=4)
                    # Inner circle indicator
                    pygame.draw.circle(self.surface, (255, 255, 255), rect.center, 5)
                else:
                    pygame.draw.rect(self.surface, COLOR_CELL, rect, border_radius=4)

        # Placed walls
        for w in state.walls:
            w_rect = get_wall_rect(w.row, w.col, w.orientation)
            pygame.draw.rect(self.surface, COLOR_WALL, w_rect, border_radius=2)

        # Hover wall preview
        if hover_wall is not None and state.game_status == STATUS_ONGOING:
            preview_rect = get_wall_rect(
                hover_wall.row, hover_wall.col, hover_wall.orientation
            )
            preview_surf = pygame.Surface((preview_rect.w, preview_rect.h), pygame.SRCALPHA)
            color = COLOR_PREVIEW_VALID if is_wall_valid else COLOR_PREVIEW_INVALID
            preview_surf.fill(color)
            self.surface.blit(preview_surf, (preview_rect.x, preview_rect.y))

        # Pawns
        self._draw_pawn(state.p1_position, COLOR_P1, "1")
        self._draw_pawn(state.p2_position, COLOR_P2, "2")

        # Footer status bar
        self._draw_footer(state, status_message)

    def _draw_pawn(self, pos: tuple[int, int], color: tuple[int, int, int], label: str):
        rect = get_cell_rect(pos[0], pos[1])
        center = rect.center
        radius = CELL_SIZE // 2 - 6
        pygame.draw.circle(self.surface, (20, 20, 20), center, radius + 2)
        pygame.draw.circle(self.surface, color, center, radius)

        txt = self.font_body.render(label, True, (0, 0, 0))
        txt_rect = txt.get_rect(center=center)
        self.surface.blit(txt, txt_rect)

    def _draw_header(self, state: GameState):
        # Title
        title_txt = self.font_title.render("QuoriGen AI — Quoridor", True, COLOR_TEXT)
        self.surface.blit(title_txt, (BOARD_MARGIN_X, 18))

        # Player stats
        p1_color = COLOR_P1 if state.current_player == PLAYER_1 else COLOR_TEXT_MUTED
        p2_color = COLOR_P2 if state.current_player == PLAYER_2 else COLOR_TEXT_MUTED

        p1_turn_ind = " (Thinking...)" if state.current_player == PLAYER_1 and state.game_status == STATUS_ONGOING else ""
        p2_turn_ind = " (Thinking...)" if state.current_player == PLAYER_2 and state.game_status == STATUS_ONGOING else ""

        p1_info = self.font_body.render(
            f"Player 1 [Bottom]: {state.p1_walls_left} walls left{p1_turn_ind}",
            True,
            p1_color,
        )
        p2_info = self.font_body.render(
            f"Player 2 [Top]: {state.p2_walls_left} walls left{p2_turn_ind}",
            True,
            p2_color,
        )

        self.surface.blit(p1_info, (BOARD_MARGIN_X, 50))
        self.surface.blit(p2_info, (BOARD_MARGIN_X + 280, 50))

        # Turn count
        ply_txt = self.font_small.render(f"Ply: {state.ply_count}/200", True, COLOR_TEXT_MUTED)
        self.surface.blit(ply_txt, (SCREEN_WIDTH - BOARD_MARGIN_X - 80, 24))

    def _draw_footer(self, state: GameState, status_message: str):
        y = BOARD_MARGIN_Y + BOARD_PIXEL_SIZE + 16

        # Controls info
        info_str = "Controls: Click green cell to move | Hover groove + Left-Click to place wall | Press 'R' / Right-Click to rotate wall | 'ESC' for Menu"
        info_txt = self.font_small.render(info_str, True, COLOR_TEXT_MUTED)
        self.surface.blit(info_txt, (BOARD_MARGIN_X, y))

        # Status or feedback message
        if status_message:
            msg_color = (240, 71, 71) if "block" in status_message.lower() or "illegal" in status_message.lower() else COLOR_TEXT
            msg_txt = self.font_body.render(status_message, True, msg_color)
            self.surface.blit(msg_txt, (BOARD_MARGIN_X, y + 26))

        # Game Over Overlay
        if state.is_terminal():
            self._draw_game_over(state)

    def _draw_game_over(self, state: GameState):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.surface.blit(overlay, (0, 0))

        if state.game_status == STATUS_P1_WON:
            msg = "Game Over — Player 1 Wins!"
            col = COLOR_P1
        elif state.game_status == STATUS_P2_WON:
            msg = "Game Over — Player 2 Wins!"
            col = COLOR_P2
        else:
            msg = f"Game Over — Draw ({state.end_reason})!"
            col = (255, 255, 255)

        txt_surf = self.font_title.render(msg, True, col)
        txt_rect = txt_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
        self.surface.blit(txt_surf, txt_rect)

        sub = self.font_body.render(
            f"Finished in {state.ply_count} plies. Press 'SPACE' to Play Again or 'ESC' for Menu.",
            True,
            (255, 255, 255),
        )
        sub_rect = sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
        self.surface.blit(sub, sub_rect)
