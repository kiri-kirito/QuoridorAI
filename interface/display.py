"""Pygame display: renders the QuoridorAI board, pawns, walls, and royal-futuristic HUD.

Follows the luxury royal chess + futuristic aesthetic:
- Deep navy/black background with subtle lighting and vignette.
- Ornate golden borders, glassmorphism panels, and jewel accents.
- 3D beveled metallic-slate board tiles with drop shadows and grooves.
- 3D golden/wooden placed walls and luminous valid/invalid placement previews.
- Dynamic naming: "Player 2" (Red pawn #2) in PvP mode, "AI" (Blue pawn #AI) in PvAI mode.
- Dedicated left Controls panel matching reference image icons and layout.
- Right Royal Crest emblem panel with live turn status.
"""

import math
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

# ── Window & Board Geometry ──────────────────────────────────────────
SCREEN_WIDTH = 1040
SCREEN_HEIGHT = 700

CELL_SIZE = 52
WALL_THICKNESS = 10
BOARD_SIZE = 9
BOARD_PIXEL_SIZE = BOARD_SIZE * CELL_SIZE + (BOARD_SIZE - 1) * WALL_THICKNESS  # 548 px

BOARD_MARGIN_X = 246
BOARD_MARGIN_Y = 88

# ── Royal & Futuristic Color Palette ─────────────────────────────────
COLOR_BG_DARK = (8, 12, 22)
COLOR_BG_MID = (14, 20, 36)
COLOR_BG_LIGHT = (20, 30, 52)

COLOR_GLASS_PANEL = (15, 22, 38, 220)
COLOR_GLASS_PANEL_SOLID = (15, 22, 38)
COLOR_GOLD_PRIMARY = (246, 195, 67)
COLOR_GOLD_LIGHT = (255, 225, 130)
COLOR_GOLD_DARK = (180, 135, 35)
COLOR_GOLD_TRIM = (140, 105, 30)
COLOR_GOLD_FRAME = (195, 150, 50)

COLOR_CYAN_BLUE = (43, 142, 255)
COLOR_CYAN_LIGHT = (110, 190, 255)
COLOR_CYAN_DARK = (15, 60, 130)

COLOR_RED_P2 = (235, 65, 65)
COLOR_RED_P2_LIGHT = (255, 120, 120)
COLOR_RED_P2_DARK = (140, 25, 25)

COLOR_TILE_TOP = (46, 62, 95)
COLOR_TILE_BOT = (24, 33, 52)
COLOR_TILE_BORDER = (75, 100, 150)
COLOR_TILE_SHADOW = (10, 14, 24)
COLOR_GROOVE = (8, 11, 18)

COLOR_MOVE_GREEN_TOP = (45, 200, 105)
COLOR_MOVE_GREEN_BOT = (20, 140, 68)
COLOR_MOVE_GREEN_BORDER = (120, 240, 160)
COLOR_MOVE_GLOW = (45, 200, 105, 120)

COLOR_WALL_GOLD_TOP = (245, 190, 65)
COLOR_WALL_GOLD_BOT = (170, 115, 25)
COLOR_WALL_GOLD_BORDER = (255, 220, 120)
COLOR_WALL_SHADOW = (12, 8, 3)

COLOR_PREVIEW_VALID = (246, 195, 67, 185)
COLOR_PREVIEW_INVALID = (240, 60, 60, 175)

COLOR_TEXT_WHITE = (245, 248, 255)
COLOR_TEXT_GOLD = (246, 195, 67)
COLOR_TEXT_CYAN = (110, 190, 255)
COLOR_TEXT_MUTED = (145, 160, 185)


# ── Geometry Helpers (imported by controls.py) ─────────────────────────
def get_cell_rect(row: int, col: int) -> pygame.Rect:
    """Return the pixel Rect of board cell (row, col)."""
    x = BOARD_MARGIN_X + col * (CELL_SIZE + WALL_THICKNESS)
    y = BOARD_MARGIN_Y + row * (CELL_SIZE + WALL_THICKNESS)
    return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)


def get_wall_rect(row: int, col: int, orientation: str) -> pygame.Rect:
    """Return pixel Rect for a 2-cell wall anchored at intersection (row, col)."""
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


# ── Procedural Vector Drawing Helpers ─────────────────────────────────
def draw_gradient_rect(surface: pygame.Surface, rect: pygame.Rect, top_color, bot_color, border_radius: int = 0):
    """Draw a smooth vertical two-color gradient inside rect."""
    target_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for y in range(rect.height):
        ratio = y / max(1, rect.height - 1)
        r = int(top_color[0] * (1 - ratio) + bot_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bot_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bot_color[2] * ratio)
        a = 255 if len(top_color) < 4 else int(top_color[3] * (1 - ratio) + bot_color[3] * ratio)
        pygame.draw.line(target_surf, (r, g, b, a), (0, y), (rect.width, y))

    if border_radius > 0:
        mask_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(mask_surf, (255, 255, 255, 255), (0, 0, rect.width, rect.height), border_radius=border_radius)
        target_surf.blit(mask_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

    surface.blit(target_surf, (rect.x, rect.y))


def draw_crown(surface: pygame.Surface, cx: int, cy: int, width: int, height: int, color=COLOR_GOLD_PRIMARY):
    """Draw an ornate royal crown with 5 peaks and jewel pearls."""
    hw = width // 2
    hh = height // 2
    base_left = (cx - hw + 2, cy + hh)
    base_right = (cx + hw - 2, cy + hh)
    peak_left = (cx - hw, cy - hh + 4)
    dip_left = (cx - hw // 2, cy)
    peak_mid = (cx, cy - hh - 2)
    dip_right = (cx + hw // 2, cy)
    peak_right = (cx + hw, cy - hh + 4)

    crown_poly = [base_left, peak_left, dip_left, peak_mid, dip_right, peak_right, base_right]
    pygame.draw.polygon(surface, color, crown_poly)
    pygame.draw.polygon(surface, COLOR_GOLD_LIGHT, crown_poly, width=1)

    band_rect = pygame.Rect(cx - hw + 2, cy + hh - 4, width - 4, 4)
    pygame.draw.rect(surface, COLOR_GOLD_LIGHT, band_rect, border_radius=1)

    pygame.draw.circle(surface, (255, 255, 255), (peak_left[0], peak_left[1] - 1), 2)
    pygame.draw.circle(surface, (255, 255, 255), (peak_mid[0], peak_mid[1] - 1), 3)
    pygame.draw.circle(surface, (255, 255, 255), (peak_right[0], peak_right[1] - 1), 2)


def draw_diamond(surface: pygame.Surface, cx: int, cy: int, size: int, color=COLOR_GOLD_PRIMARY):
    """Draw a golden diamond accent."""
    pts = [(cx, cy - size), (cx + size, cy), (cx, cy + size), (cx - size, cy)]
    pygame.draw.polygon(surface, color, pts)


def draw_glass_card(surface: pygame.Surface, rect: pygame.Rect, border_color=COLOR_GOLD_FRAME, border_width=1, border_radius=10):
    """Draw a dark luxury glassmorphic card with glowing metallic border."""
    glass = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    glass.fill(COLOR_GLASS_PANEL)
    surface.blit(glass, (rect.x, rect.y))
    pygame.draw.rect(surface, border_color, rect, width=border_width, border_radius=border_radius)
    pygame.draw.line(surface, COLOR_GOLD_LIGHT, (rect.x + 8, rect.y), (rect.x + rect.width - 8, rect.y), width=1)


class BoardRenderer:
    def __init__(self, surface: pygame.Surface):
        self.surface = surface

        # Fonts
        self.font_logo_big = pygame.font.SysFont("Georgia", 24, bold=True)
        self.font_logo_ai = pygame.font.SysFont("Segoe UI", 24, bold=True)
        self.font_heading = pygame.font.SysFont("Segoe UI", 15, bold=True)
        self.font_body = pygame.font.SysFont("Segoe UI", 13)
        self.font_small = pygame.font.SysFont("Segoe UI", 11)
        self.font_pawn = pygame.font.SysFont("Segoe UI", 14, bold=True)
        self.font_vs = pygame.font.SysFont("Georgia", 13, bold=True)
        self.font_modal_title = pygame.font.SysFont("Georgia", 28, bold=True)

        self._tick = 0

    def draw(
        self,
        state: GameState,
        legal_pawns: list[PawnMove],
        hover_wall: WallMove | None,
        is_wall_valid: bool,
        status_message: str = "",
        game_mode: str = "pvp",
    ):
        """Draw complete frame: background, top HUD, left controls, board, right crest."""
        self._tick += 1

        # 1. Atmospheric royal background
        self._draw_background()

        # 2. Top Header Status Bar
        self._draw_header(state, game_mode)

        # 3. Left Controls Panel
        self._draw_left_controls()

        # 4. Center Board & Pedestal Frame
        self._draw_board(state, legal_pawns, hover_wall, is_wall_valid, game_mode)

        # 5. Right Royal Crest Panel
        self._draw_right_panel(state, game_mode, status_message)

        # 6. Game-Over Modal (if terminal)
        if state.is_terminal():
            self._draw_game_over_modal(state, game_mode)

    # ── Background ───────────────────────────────────────────────────
    def _draw_background(self):
        """Draw deep navy royal background with dark radial lighting."""
        self.surface.fill(COLOR_BG_DARK)
        center_y = SCREEN_HEIGHT // 2
        for r in range(4):
            alpha = 15 - r * 3
            band = pygame.Surface((SCREEN_WIDTH, 120 + r * 60), pygame.SRCALPHA)
            band.fill((20, 32, 60, alpha))
            self.surface.blit(band, (0, center_y - (60 + r * 30)))

    # ── Header ───────────────────────────────────────────────────────
    def _draw_header(self, state: GameState, game_mode: str):
        """Top luxury status bar spanning full width."""
        header_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 68)
        draw_gradient_rect(self.surface, header_rect, (14, 20, 36), (8, 12, 22))
        pygame.draw.line(self.surface, COLOR_GOLD_TRIM, (0, 67), (SCREEN_WIDTH, 67), width=1)
        pygame.draw.line(self.surface, COLOR_GOLD_LIGHT, (SCREEN_WIDTH // 4, 67), (3 * SCREEN_WIDTH // 4, 67), width=1)

        # Left: Crown + Logo
        draw_crown(self.surface, 38, 30, 22, 16, COLOR_GOLD_PRIMARY)
        q_txt = self.font_logo_big.render("Quoridor", True, (240, 245, 255))
        ai_txt = self.font_logo_ai.render("AI", True, COLOR_GOLD_PRIMARY)
        self.surface.blit(q_txt, (58, 20))
        self.surface.blit(ai_txt, (58 + q_txt.get_width() + 2, 20))

        # Center: VS Player Cards
        p1_active = (state.current_player == PLAYER_1 and state.game_status == STATUS_ONGOING)
        p2_active = (state.current_player == PLAYER_2 and state.game_status == STATUS_ONGOING)

        # Player 1 Pill (Left)
        p1_pill_rect = pygame.Rect(SCREEN_WIDTH // 2 - 210, 12, 175, 44)
        self._draw_player_header_pill(p1_pill_rect, "Player 1", state.p1_walls_left, color_theme="gold", is_active=p1_active)

        # VS Badge
        vs_cx = SCREEN_WIDTH // 2
        vs_cy = 34
        draw_diamond(self.surface, vs_cx, vs_cy, 18, (20, 28, 48))
        pygame.draw.polygon(self.surface, COLOR_GOLD_FRAME, [
            (vs_cx, vs_cy - 18), (vs_cx + 18, vs_cy), (vs_cx, vs_cy + 18), (vs_cx - 18, vs_cy)
        ], width=1)
        vs_t = self.font_vs.render("VS", True, COLOR_GOLD_LIGHT)
        self.surface.blit(vs_t, vs_t.get_rect(center=(vs_cx, vs_cy)))

        # Player 2 / AI Pill (Right)
        if game_mode == "pvai":
            p2_name = "AI (Top)"
            theme = "cyan"
        else:
            p2_name = "Player 2 (Top)"
            theme = "blue"

        p2_pill_rect = pygame.Rect(SCREEN_WIDTH // 2 + 35, 12, 175, 44)
        self._draw_player_header_pill(p2_pill_rect, p2_name, state.p2_walls_left, color_theme=theme, is_active=p2_active)

        # Right: Ply / Turn counter
        ply_str = f"Ply: {state.ply_count}/200"
        turn_str = f"Turn {state.ply_count // 2 + 1}"
        ply_t = self.font_body.render(ply_str, True, COLOR_TEXT_MUTED)
        turn_t = self.font_small.render(turn_str, True, COLOR_GOLD_LIGHT)
        self.surface.blit(ply_t, ply_t.get_rect(right=SCREEN_WIDTH - 30, top=18))
        self.surface.blit(turn_t, turn_t.get_rect(right=SCREEN_WIDTH - 30, top=36))

    def _draw_player_header_pill(self, rect: pygame.Rect, name: str, walls_left: int, color_theme: str, is_active: bool):
        """Draw player identity pill in header."""
        if color_theme == "gold":
            pawn_col = COLOR_GOLD_PRIMARY
            active_border = COLOR_GOLD_PRIMARY
            active_bg = (40, 32, 15)
            text_sub_col = COLOR_GOLD_LIGHT
        else:
            pawn_col = COLOR_CYAN_BLUE
            active_border = COLOR_CYAN_BLUE
            active_bg = (15, 30, 60)
            text_sub_col = COLOR_CYAN_LIGHT

        border_col = active_border if is_active else (40, 55, 80)
        bg_col = active_bg if is_active else (25, 32, 50)

        pygame.draw.rect(self.surface, bg_col, rect, border_radius=22)
        pygame.draw.rect(self.surface, border_col, rect, width=2 if is_active else 1, border_radius=22)

        if is_active:
            pulse = abs(math.sin(self._tick * 0.08)) * 3
            glow_rect = rect.inflate(pulse * 2, pulse * 2)
            pygame.draw.rect(self.surface, border_col, glow_rect, width=1, border_radius=24)

        icon_cx = rect.x + 22
        icon_cy = rect.centery
        pygame.draw.circle(self.surface, pawn_col, (icon_cx, icon_cy), 11)
        pygame.draw.circle(self.surface, (255, 255, 255), (icon_cx - 3, icon_cy - 3), 4)

        name_t = self.font_heading.render(name, True, COLOR_TEXT_WHITE)
        self.surface.blit(name_t, (rect.x + 40, rect.y + 6))

        walls_t = self.font_small.render(f"{walls_left} walls left", True, text_sub_col)
        self.surface.blit(walls_t, (rect.x + 40, rect.y + 24))

    # ── Left Controls Panel ──────────────────────────────────────────
    def _draw_left_controls(self):
        """Draw the ornate dark-glass Controls panel matching reference image."""
        panel_rect = pygame.Rect(24, BOARD_MARGIN_Y, 198, BOARD_PIXEL_SIZE)
        draw_glass_card(self.surface, panel_rect, border_color=COLOR_GOLD_FRAME, border_radius=12)

        # Corner gold diamond accents
        for cx, cy in [(panel_rect.left + 8, panel_rect.top + 8),
                       (panel_rect.right - 8, panel_rect.top + 8),
                       (panel_rect.left + 8, panel_rect.bottom - 8),
                       (panel_rect.right - 8, panel_rect.bottom - 8)]:
            draw_diamond(self.surface, cx, cy, 3, COLOR_GOLD_LIGHT)

        # Heading: "Controls (i)"
        title_t = self.font_heading.render("Controls", True, COLOR_GOLD_PRIMARY)
        self.surface.blit(title_t, (panel_rect.x + 20, panel_rect.y + 16))
        # Draw vector info badge "(i)"
        info_cx = panel_rect.x + 20 + title_t.get_width() + 14
        info_cy = panel_rect.y + 24
        pygame.draw.circle(self.surface, COLOR_GOLD_LIGHT, (info_cx, info_cy), 7, width=1)
        info_i = self.font_small.render("i", True, COLOR_GOLD_LIGHT)
        self.surface.blit(info_i, info_i.get_rect(center=(info_cx, info_cy)))

        # Decorative gold divider line
        line_y = panel_rect.y + 44
        pygame.draw.line(self.surface, COLOR_GOLD_DARK, (panel_rect.x + 16, line_y), (panel_rect.right - 16, line_y), 1)
        draw_diamond(self.surface, panel_rect.centerx, line_y, 4, COLOR_GOLD_PRIMARY)

        # Row 1: Click green cell to move
        r1_y = panel_rect.y + 65
        pygame.draw.circle(self.surface, COLOR_MOVE_GREEN_TOP, (panel_rect.x + 28, r1_y + 12), 10)
        pygame.draw.circle(self.surface, (255, 255, 255), (panel_rect.x + 28, r1_y + 12), 4)
        t1 = self.font_body.render("Click green", True, COLOR_TEXT_WHITE)
        t2 = self.font_body.render("cell to move", True, COLOR_TEXT_WHITE)
        self.surface.blit(t1, (panel_rect.x + 48, r1_y + 2))
        self.surface.blit(t2, (panel_rect.x + 48, r1_y + 18))

        # Row 2: Hover groove + Left-Click to place wall
        r2_y = panel_rect.y + 130
        self._draw_mini_wall_icon(panel_rect.x + 28, r2_y + 14)
        t3 = self.font_body.render("Hover groove +", True, COLOR_TEXT_WHITE)
        t4 = self.font_body.render("Left-Click to", True, COLOR_TEXT_WHITE)
        t5 = self.font_body.render("place wall", True, COLOR_TEXT_WHITE)
        self.surface.blit(t3, (panel_rect.x + 48, r2_y))
        self.surface.blit(t4, (panel_rect.x + 48, r2_y + 16))
        self.surface.blit(t5, (panel_rect.x + 48, r2_y + 32))

        # Row 3: Press 'R' / Right-Click to rotate wall
        r3_y = panel_rect.y + 208
        self._draw_rotate_icon(panel_rect.x + 28, r3_y + 14)
        t6 = self.font_body.render("Press 'R' /", True, COLOR_TEXT_WHITE)
        t7 = self.font_body.render("Right-Click to", True, COLOR_TEXT_WHITE)
        t8 = self.font_body.render("rotate wall", True, COLOR_TEXT_WHITE)
        self.surface.blit(t6, (panel_rect.x + 48, r3_y))
        self.surface.blit(t7, (panel_rect.x + 48, r3_y + 16))
        self.surface.blit(t8, (panel_rect.x + 48, r3_y + 32))

        # Bottom Tip Box
        tip_rect = pygame.Rect(panel_rect.x + 12, panel_rect.bottom - 110, panel_rect.width - 24, 96)
        pygame.draw.rect(self.surface, (10, 15, 26), tip_rect, border_radius=8)
        pygame.draw.rect(self.surface, COLOR_GOLD_TRIM, tip_rect, width=1, border_radius=8)

        rule_h = self.font_small.render("STRATEGY TIP", True, COLOR_GOLD_LIGHT)
        rule_1 = self.font_small.render("• Never fully block", True, COLOR_TEXT_MUTED)
        rule_2 = self.font_small.render("  opponent's path", True, COLOR_TEXT_MUTED)
        rule_3 = self.font_small.render("• Press ESC for Menu", True, COLOR_GOLD_PRIMARY)
        self.surface.blit(rule_h, (tip_rect.x + 10, tip_rect.y + 8))
        self.surface.blit(rule_1, (tip_rect.x + 10, tip_rect.y + 26))
        self.surface.blit(rule_2, (tip_rect.x + 10, tip_rect.y + 42))
        self.surface.blit(rule_3, (tip_rect.x + 10, tip_rect.y + 64))

    def _draw_mini_wall_icon(self, cx: int, cy: int):
        """Draw small golden/wooden fence icon."""
        w_rect = pygame.Rect(cx - 10, cy - 8, 20, 16)
        pygame.draw.rect(self.surface, COLOR_WALL_GOLD_BOT, w_rect, border_radius=2)
        pygame.draw.rect(self.surface, COLOR_WALL_GOLD_TOP, (cx - 8, cy - 6, 16, 4))
        pygame.draw.rect(self.surface, COLOR_WALL_GOLD_TOP, (cx - 8, cy + 2, 16, 4))
        pygame.draw.rect(self.surface, COLOR_GOLD_LIGHT, w_rect, width=1, border_radius=2)

    def _draw_rotate_icon(self, cx: int, cy: int):
        """Draw rotation crosshair icon."""
        pygame.draw.circle(self.surface, COLOR_GOLD_PRIMARY, (cx, cy), 9, width=1)
        pygame.draw.circle(self.surface, COLOR_GOLD_LIGHT, (cx, cy), 3)
        pygame.draw.line(self.surface, COLOR_GOLD_PRIMARY, (cx - 11, cy), (cx - 5, cy), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_PRIMARY, (cx + 5, cy), (cx + 11, cy), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_PRIMARY, (cx, cy - 11), (cx, cy - 5), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_PRIMARY, (cx, cy + 5), (cx, cy + 11), 1)

    # ── Center Board & Pedestal Frame ────────────────────────────────
    def _draw_board(
        self,
        state: GameState,
        legal_pawns: list[PawnMove],
        hover_wall: WallMove | None,
        is_wall_valid: bool,
        game_mode: str,
    ):
        """Draw 3D tiered golden pedestal frame and 9x9 beveled metallic tiles."""
        # Outer Pedestal (Tier 1)
        tier1 = pygame.Rect(
            BOARD_MARGIN_X - 18,
            BOARD_MARGIN_Y - 18,
            BOARD_PIXEL_SIZE + 36,
            BOARD_PIXEL_SIZE + 36,
        )
        draw_gradient_rect(self.surface, tier1, (45, 32, 12), (18, 14, 8), border_radius=14)
        pygame.draw.rect(self.surface, COLOR_GOLD_TRIM, tier1, width=2, border_radius=14)

        # Tier 2 (Beveled Golden Ridge)
        tier2 = pygame.Rect(
            BOARD_MARGIN_X - 10,
            BOARD_MARGIN_Y - 10,
            BOARD_PIXEL_SIZE + 20,
            BOARD_PIXEL_SIZE + 20,
        )
        draw_gradient_rect(self.surface, tier2, COLOR_GOLD_PRIMARY, (100, 70, 20), border_radius=10)
        pygame.draw.rect(self.surface, COLOR_GOLD_LIGHT, tier2, width=1, border_radius=10)

        # Inner Frame (Dark metallic board bed)
        inner_bed = pygame.Rect(
            BOARD_MARGIN_X - 4,
            BOARD_MARGIN_Y - 4,
            BOARD_PIXEL_SIZE + 8,
            BOARD_PIXEL_SIZE + 8,
        )
        pygame.draw.rect(self.surface, COLOR_GROOVE, inner_bed, border_radius=6)

        # Corner studs
        for cx, cy in [(tier2.left + 6, tier2.top + 6),
                       (tier2.right - 6, tier2.top + 6),
                       (tier2.left + 6, tier2.bottom - 6),
                       (tier2.right - 6, tier2.bottom - 6)]:
            pygame.draw.circle(self.surface, COLOR_GOLD_LIGHT, (cx, cy), 3)

        # Side Wall Racks (Upright 3D blocks on left/right rims)
        self._draw_side_wall_racks(tier1)

        # Draw 9x9 Tiles
        legal_set = {(m.row, m.col) for m in legal_pawns}
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                rect = get_cell_rect(r, c)
                is_legal = (r, c) in legal_set
                self._draw_tile(rect, is_legal)

        # Draw Placed Walls
        for w in state.walls:
            w_rect = get_wall_rect(w.row, w.col, w.orientation)
            self._draw_placed_wall(w_rect, w.orientation)

        # Draw Hover Preview Wall
        if hover_wall is not None and state.game_status == STATUS_ONGOING:
            p_rect = get_wall_rect(hover_wall.row, hover_wall.col, hover_wall.orientation)
            self._draw_wall_preview(p_rect, is_wall_valid)

        # Draw Pawns
        # Player 1 Pawn (Gold disc with bold "1")
        self._draw_pawn_3d(state.p1_position, color_theme="gold", label="1")

        # Player 2 / AI Pawn
        if game_mode == "pvai":
            # AI: Blue disc with bold "AI"
            self._draw_pawn_3d(state.p2_position, color_theme="cyan", label="AI")
        else:
            # PvP: Crimson Red disc with bold "2" (matching reference image board!)
            self._draw_pawn_3d(state.p2_position, color_theme="red", label="2")

    def _draw_side_wall_racks(self, frame_rect: pygame.Rect):
        """Draw decorative 3D wooden/golden wall blocks standing in slots on left/right rims."""
        slot_height = 28
        slot_width = 8
        ys = [frame_rect.centery - 60, frame_rect.centery, frame_rect.centery + 60]

        for y in ys:
            lx = frame_rect.left + 4
            pygame.draw.rect(self.surface, COLOR_WALL_GOLD_BOT, (lx, y - slot_height // 2, slot_width, slot_height), border_radius=2)
            pygame.draw.rect(self.surface, COLOR_WALL_GOLD_TOP, (lx + 1, y - slot_height // 2 + 1, slot_width - 2, slot_height - 2), border_radius=1)

            rx = frame_rect.right - 12
            pygame.draw.rect(self.surface, COLOR_WALL_GOLD_BOT, (rx, y - slot_height // 2, slot_width, slot_height), border_radius=2)
            pygame.draw.rect(self.surface, COLOR_WALL_GOLD_TOP, (rx + 1, y - slot_height // 2 + 1, slot_width - 2, slot_height - 2), border_radius=1)

    def _draw_tile(self, rect: pygame.Rect, is_legal: bool):
        """Draw an individual 3D beveled metallic slate-blue tile or glowing green legal tile."""
        if is_legal:
            glow_surf = pygame.Surface((rect.width + 12, rect.height + 12), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, COLOR_MOVE_GLOW, (0, 0, rect.width + 12, rect.height + 12), border_radius=8)
            self.surface.blit(glow_surf, (rect.x - 6, rect.y - 6))

            draw_gradient_rect(self.surface, rect, COLOR_MOVE_GREEN_TOP, COLOR_MOVE_GREEN_BOT, border_radius=4)
            pygame.draw.rect(self.surface, COLOR_MOVE_GREEN_BORDER, rect, width=1, border_radius=4)

            pulse = abs(math.sin(self._tick * 0.1)) * 2
            pygame.draw.circle(self.surface, (255, 255, 255), rect.center, int(5 + pulse))
            pygame.draw.circle(self.surface, COLOR_MOVE_GREEN_TOP, rect.center, int(3 + pulse))
        else:
            shadow_rect = pygame.Rect(rect.x + 1, rect.y + 2, rect.width, rect.height)
            pygame.draw.rect(self.surface, COLOR_TILE_SHADOW, shadow_rect, border_radius=4)

            draw_gradient_rect(self.surface, rect, COLOR_TILE_TOP, COLOR_TILE_BOT, border_radius=4)

            pygame.draw.line(self.surface, COLOR_TILE_BORDER, (rect.left + 2, rect.top + 1), (rect.right - 2, rect.top + 1), 1)
            pygame.draw.line(self.surface, COLOR_TILE_BORDER, (rect.left + 1, rect.top + 2), (rect.left + 1, rect.bottom - 2), 1)

    def _draw_placed_wall(self, rect: pygame.Rect, orientation: str):
        """Draw rich 3D golden/wood placed wall."""
        shadow_rect = pygame.Rect(rect.x + 2, rect.y + 2, rect.width, rect.height)
        pygame.draw.rect(self.surface, COLOR_WALL_SHADOW, shadow_rect, border_radius=3)

        draw_gradient_rect(self.surface, rect, COLOR_WALL_GOLD_TOP, COLOR_WALL_GOLD_BOT, border_radius=3)
        pygame.draw.rect(self.surface, COLOR_WALL_GOLD_BORDER, rect, width=1, border_radius=3)

        if orientation == H:
            pygame.draw.line(self.surface, (255, 245, 180), (rect.left + 2, rect.top + 1), (rect.right - 2, rect.top + 1), 1)
        else:
            pygame.draw.line(self.surface, (255, 245, 180), (rect.left + 1, rect.top + 2), (rect.left + 1, rect.bottom - 2), 1)

    def _draw_wall_preview(self, rect: pygame.Rect, is_valid: bool):
        """Draw translucent glowing preview of wall hover."""
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        col = COLOR_PREVIEW_VALID if is_valid else COLOR_PREVIEW_INVALID
        surf.fill(col)
        self.surface.blit(surf, (rect.x, rect.y))
        border_col = COLOR_GOLD_LIGHT if is_valid else (255, 120, 120)
        pygame.draw.rect(self.surface, border_col, rect, width=2, border_radius=3)

    def _draw_pawn_3d(self, pos: tuple[int, int], color_theme: str, label: str):
        """Draw 3D metallic pawn dome with polished rim and shine."""
        rect = get_cell_rect(pos[0], pos[1])
        cx, cy = rect.center
        radius = CELL_SIZE // 2 - 6  # 20 px

        if color_theme == "gold":
            c_glow = (255, 215, 80, 100)
            c_rim = COLOR_GOLD_LIGHT
            c_base = COLOR_GOLD_DARK
            c_dome = COLOR_GOLD_PRIMARY
            t_col = (20, 15, 5)
        elif color_theme == "red":
            c_glow = (255, 80, 80, 100)
            c_rim = COLOR_RED_P2_LIGHT
            c_base = COLOR_RED_P2_DARK
            c_dome = COLOR_RED_P2
            t_col = (255, 255, 255)
        else:  # cyan
            c_glow = (60, 160, 255, 110)
            c_rim = COLOR_CYAN_LIGHT
            c_base = COLOR_CYAN_DARK
            c_dome = COLOR_CYAN_BLUE
            t_col = (255, 255, 255)

        # Ambient aura glow
        glow_surf = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, c_glow, (radius * 2, radius * 2), radius + 5)
        self.surface.blit(glow_surf, (cx - radius * 2, cy - radius * 2))

        # Bottom shadow
        pygame.draw.circle(self.surface, (10, 10, 15), (cx + 1, cy + 3), radius)

        # Outer metallic rim
        pygame.draw.circle(self.surface, c_rim, (cx, cy), radius)
        pygame.draw.circle(self.surface, c_base, (cx, cy), radius - 2)

        # Inner glossy dome
        pygame.draw.circle(self.surface, c_dome, (cx, cy), radius - 4)

        # Top shine arc (creates 3D spherical reflection)
        shine_color = (255, 255, 255, 180)
        shine_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(shine_surf, shine_color, (radius - 8, 4, 16, 8))
        self.surface.blit(shine_surf, (cx - radius, cy - radius))

        # Label: "1", "2", or "AI"
        txt = self.font_pawn.render(label, True, t_col)
        t_rect = txt.get_rect(center=(cx, cy + 1))
        self.surface.blit(txt, t_rect)

    # ── Right Royal Crest & Live Status Panel ─────────────────────────
    def _draw_right_panel(self, state: GameState, game_mode: str, status_message: str):
        """Draw the right luxury panel with the royal crown emblem and turn status."""
        panel_rect = pygame.Rect(816, BOARD_MARGIN_Y, 198, BOARD_PIXEL_SIZE)
        draw_glass_card(self.surface, panel_rect, border_color=COLOR_GOLD_FRAME, border_radius=12)

        for cx, cy in [(panel_rect.left + 8, panel_rect.top + 8),
                       (panel_rect.right - 8, panel_rect.top + 8),
                       (panel_rect.left + 8, panel_rect.bottom - 8),
                       (panel_rect.right - 8, panel_rect.bottom - 8)]:
            draw_diamond(self.surface, cx, cy, 3, COLOR_GOLD_LIGHT)

        # Top Crest: Crown + QuoridorAI + Diamond
        crest_cy = panel_rect.y + 70
        draw_crown(self.surface, panel_rect.centerx, crest_cy - 20, 36, 24, COLOR_GOLD_PRIMARY)

        q_t = self.font_heading.render("Quoridor", True, (240, 245, 255))
        ai_t = self.font_heading.render("AI", True, COLOR_GOLD_PRIMARY)
        w_total = q_t.get_width() + ai_t.get_width() + 2
        start_x = panel_rect.centerx - w_total // 2
        self.surface.blit(q_t, (start_x, crest_cy + 10))
        self.surface.blit(ai_t, (start_x + q_t.get_width() + 2, crest_cy + 10))

        div_y = crest_cy + 42
        pygame.draw.line(self.surface, COLOR_GOLD_DARK, (panel_rect.x + 30, div_y), (panel_rect.right - 30, div_y), 1)
        draw_diamond(self.surface, panel_rect.centerx, div_y, 4, COLOR_GOLD_PRIMARY)

        # Live Turn Status Card
        card_y = panel_rect.y + 160
        status_card = pygame.Rect(panel_rect.x + 14, card_y, panel_rect.width - 28, 140)
        pygame.draw.rect(self.surface, (12, 18, 32), status_card, border_radius=8)
        pygame.draw.rect(self.surface, COLOR_GOLD_TRIM, status_card, width=1, border_radius=8)

        card_title = self.font_small.render("MATCH STATUS", True, COLOR_GOLD_LIGHT)
        self.surface.blit(card_title, (status_card.x + 12, status_card.y + 12))

        # Who is to move?
        if state.is_terminal():
            turn_label = "Game Over"
            turn_color = COLOR_GOLD_PRIMARY
        elif state.current_player == PLAYER_1:
            turn_label = "Player 1's Turn"
            turn_color = COLOR_GOLD_PRIMARY
        else:
            turn_label = "AI's Turn" if game_mode == "pvai" else "Player 2's Turn"
            turn_color = COLOR_CYAN_LIGHT

        turn_t = self.font_heading.render(turn_label, True, turn_color)
        self.surface.blit(turn_t, (status_card.x + 12, status_card.y + 36))

        if status_message:
            is_err = "block" in status_message.lower() or "illegal" in status_message.lower() or "invalid" in status_message.lower()
            msg_col = (255, 110, 110) if is_err else COLOR_GOLD_LIGHT
            words = status_message.split()
            wrapped_lines = []
            curr_str = ""
            for w in words:
                cand = f"{curr_str} {w}".strip()
                if len(cand) <= 22:
                    curr_str = cand
                else:
                    if curr_str:
                        wrapped_lines.append(curr_str)
                    curr_str = w
            if curr_str:
                wrapped_lines.append(curr_str)

            for idx, line_text in enumerate(wrapped_lines[:3]):
                msg_surf = self.font_small.render(line_text, True, msg_col)
                self.surface.blit(msg_surf, (status_card.x + 12, status_card.y + 68 + idx * 16))
        else:
            hint_txt = "P1: Goal top row"
            hint_t = self.font_small.render(hint_txt, True, COLOR_TEXT_MUTED)
            self.surface.blit(hint_t, (status_card.x + 12, status_card.y + 74))

        self._draw_castle_mini_art(panel_rect.centerx, panel_rect.bottom - 40)

    def _draw_castle_mini_art(self, cx: int, cy: int):
        """Draw subtle castle tower silhouettes at bottom of right panel."""
        col = (25, 36, 60)
        pygame.draw.rect(self.surface, col, (cx - 30, cy - 20, 16, 30))
        pygame.draw.polygon(self.surface, col, [(cx - 32, cy - 20), (cx - 22, cy - 30), (cx - 12, cy - 20)])

        pygame.draw.rect(self.surface, (30, 44, 72), (cx - 10, cy - 30, 20, 40))
        pygame.draw.polygon(self.surface, (30, 44, 72), [(cx - 12, cy - 30), (cx, cy - 42), (cx + 12, cy - 30)])

        pygame.draw.rect(self.surface, col, (cx + 14, cy - 20, 16, 30))
        pygame.draw.polygon(self.surface, col, [(cx + 12, cy - 20), (cx + 22, cy - 30), (cx + 32, cy - 20)])

    # ── Game Over Modal ───────────────────────────────────────────────
    def _draw_game_over_modal(self, state: GameState, game_mode: str):
        """Draw luxury victory popup announcement with dynamic naming."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 16, 200))
        self.surface.blit(overlay, (0, 0))

        modal_w = 480
        modal_h = 240
        modal_rect = pygame.Rect((SCREEN_WIDTH - modal_w) // 2, (SCREEN_HEIGHT - modal_h) // 2, modal_w, modal_h)

        draw_gradient_rect(self.surface, modal_rect, (24, 34, 56), (12, 16, 28), border_radius=16)
        pygame.draw.rect(self.surface, COLOR_GOLD_PRIMARY, modal_rect, width=2, border_radius=16)

        draw_crown(self.surface, modal_rect.centerx, modal_rect.top + 32, 42, 28, COLOR_GOLD_PRIMARY)

        if state.game_status == STATUS_P1_WON:
            winner_str = "Player 1 Wins!"
            winner_color = COLOR_GOLD_PRIMARY
        elif state.game_status == STATUS_P2_WON:
            winner_str = "AI Wins!" if game_mode == "pvai" else "Player 2 Wins!"
            winner_color = COLOR_CYAN_LIGHT
        else:
            winner_str = f"Game Draw ({state.end_reason})"
            winner_color = COLOR_TEXT_WHITE

        win_t = self.font_modal_title.render(winner_str, True, winner_color)
        self.surface.blit(win_t, win_t.get_rect(center=(modal_rect.centerx, modal_rect.top + 95)))

        plies_str = f"Victorious in {state.ply_count} plies  ({state.ply_count // 2} rounds)"
        plies_t = self.font_body.render(plies_str, True, COLOR_TEXT_MUTED)
        self.surface.blit(plies_t, plies_t.get_rect(center=(modal_rect.centerx, modal_rect.top + 135)))

        hint_t1 = self.font_heading.render("Press SPACE to Play Again", True, COLOR_GOLD_LIGHT)
        hint_t2 = self.font_small.render("Press ESC for Main Menu", True, COLOR_TEXT_MUTED)
        self.surface.blit(hint_t1, hint_t1.get_rect(center=(modal_rect.centerx, modal_rect.top + 175)))
        self.surface.blit(hint_t2, hint_t2.get_rect(center=(modal_rect.centerx, modal_rect.top + 202)))
