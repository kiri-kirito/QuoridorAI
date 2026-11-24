"""Pygame menu: luxury royal-futuristic home screen matching the visual reference.

Features:
- Dark navy fantasy environment with castle archways, royal banners, and crown crests.
- Large 3D Gold Chess Pawn on left wooden pedestal and Deep Blue/Black Pawn on right.
- QuoridorAI logo with metallic chrome silver "Quoridor" and gold "AI" under an ornate crown.
- Side-by-side mode cards with two-player avatar icon (PvP) and robot avatar icon (PvAI).
- First player selection pills: [▶ Player 1] and [Player 2].
- AI difficulty pills: [Easy], [Medium], [Hard].
- Large glowing golden [▶ Start Game] button flanked by ornamental diamond lines.
- Top-right Settings gear icon and Exit 'X' icon buttons.
- Full mouse click handling and keyboard shortcuts (1, 2, 3, 4, 5, F, ENTER, ESC).
"""

import math
import pygame
from interface.display import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    COLOR_BG_DARK,
    COLOR_BG_MID,
    COLOR_GLASS_PANEL,
    COLOR_GOLD_PRIMARY,
    COLOR_GOLD_LIGHT,
    COLOR_GOLD_DARK,
    COLOR_GOLD_FRAME,
    COLOR_GOLD_TRIM,
    COLOR_CYAN_BLUE,
    COLOR_CYAN_LIGHT,
    COLOR_CYAN_DARK,
    COLOR_TEXT_WHITE,
    COLOR_TEXT_GOLD,
    COLOR_TEXT_MUTED,
    draw_gradient_rect,
    draw_crown,
    draw_diamond,
    draw_glass_card,
)

# Mode constants
MODE_PVP = "pvp"
MODE_PVAI = "pvai"

# Difficulty constants
DIFF_EASY = "Easy (Random/AI 1)"
DIFF_MEDIUM = "Medium (AI 3 - Depth 2)"
DIFF_HARD = "Hard (AI 4 - Depth 3)"


class GameMenu:
    def __init__(self, surface: pygame.Surface):
        self.surface = surface

        # Fonts
        self.font_logo_big = pygame.font.SysFont("Georgia", 46, bold=True)
        self.font_logo_ai = pygame.font.SysFont("Segoe UI", 46, bold=True)
        self.font_section = pygame.font.SysFont("Segoe UI", 13, bold=True)
        self.font_card_title = pygame.font.SysFont("Segoe UI", 16, bold=True)
        self.font_card_sub = pygame.font.SysFont("Segoe UI", 12)
        self.font_pill = pygame.font.SysFont("Segoe UI", 12, bold=True)
        self.font_start = pygame.font.SysFont("Segoe UI", 20, bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI", 11)

        # Selections
        self.selected_mode: str = MODE_PVAI
        self.selected_diff: str = DIFF_MEDIUM
        self.first_player: int = 1  # 1 or 2

        self._tick = 0

        # Clickable Rects (computed during draw)
        self.rect_btn_pvp = pygame.Rect(0, 0, 0, 0)
        self.rect_btn_pvai = pygame.Rect(0, 0, 0, 0)
        self.rect_pill_p1 = pygame.Rect(0, 0, 0, 0)
        self.rect_pill_p2 = pygame.Rect(0, 0, 0, 0)
        self.rect_diff_easy = pygame.Rect(0, 0, 0, 0)
        self.rect_diff_med = pygame.Rect(0, 0, 0, 0)
        self.rect_diff_hard = pygame.Rect(0, 0, 0, 0)
        self.rect_start_btn = pygame.Rect(0, 0, 0, 0)
        self.rect_btn_exit = pygame.Rect(0, 0, 0, 0)
        self.rect_btn_settings = pygame.Rect(0, 0, 0, 0)

    def draw(self):
        """Draw complete luxury home menu frame."""
        self._tick += 1

        # 1. Background Atmosphere (Archways, pillars, royal blue banners, starry lights)
        self._draw_background_environment()

        # 2. Large 3D Decorative Chess Pawns (Left: Gold, Right: Metallic Blue/Dark)
        self._draw_decorative_pawns()

        # 3. Top Center Royal Logo with Crown
        self._draw_logo_and_crown()

        # 4. Top-right Settings & Exit buttons
        self._draw_top_right_buttons()

        # 5. Center Floating Glass Card (Mode selection, First player, Difficulty)
        self._draw_central_card()

        # 6. Large Beveled Golden [▶ Start Game] Button
        self._draw_start_button()

    # ── 1. Background Environment ────────────────────────────────────
    def _draw_background_environment(self):
        self.surface.fill(COLOR_BG_DARK)

        # Deep royal navy gradient
        vignette_rect = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        draw_gradient_rect(self.surface, vignette_rect, (10, 16, 32), (4, 7, 14))

        # Fantasy archway pillars on sides
        pillar_col = (16, 24, 42)
        pygame.draw.rect(self.surface, pillar_col, (0, 0, 60, SCREEN_HEIGHT))
        pygame.draw.rect(self.surface, pillar_col, (SCREEN_WIDTH - 60, 0, 60, SCREEN_HEIGHT))
        pygame.draw.line(self.surface, (28, 40, 68), (60, 0), (60, SCREEN_HEIGHT), 1)
        pygame.draw.line(self.surface, (28, 40, 68), (SCREEN_WIDTH - 60, 0), (SCREEN_WIDTH - 60, SCREEN_HEIGHT), 1)

        # Royal Banners hanging from top with golden crowns
        self._draw_royal_banner(100, -20, 65, 230)
        self._draw_royal_banner(SCREEN_WIDTH - 165, -20, 65, 230)

        # Floating subtle golden dust particles (animated)
        for i in range(12):
            seed = (i * 97) % 1000
            px = int((seed * 11 + self._tick * 0.4) % SCREEN_WIDTH)
            py = int((seed * 17 + math.sin(self._tick * 0.02 + i) * 30) % SCREEN_HEIGHT)
            alpha = int(40 + math.sin(self._tick * 0.05 + i) * 30)
            p_surf = pygame.Surface((4, 4), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (246, 195, 67, alpha), (2, 2), 2)
            self.surface.blit(p_surf, (px, py))

    def _draw_royal_banner(self, x: int, y: int, w: int, h: int):
        """Draw a royal navy-blue hanging banner with golden border and crown crest."""
        banner_rect = pygame.Rect(x, y, w, h - 25)
        draw_gradient_rect(self.surface, banner_rect, (20, 32, 65), (10, 18, 38))
        # Pointed bottom
        triangle_pts = [(x, y + h - 25), (x + w // 2, y + h), (x + w, y + h - 25)]
        pygame.draw.polygon(self.surface, (10, 18, 38), triangle_pts)

        # Gold trim
        pygame.draw.line(self.surface, COLOR_GOLD_TRIM, (x, y), (x, y + h - 25), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_TRIM, (x + w, y), (x + w, y + h - 25), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_TRIM, (x, y + h - 25), (x + w // 2, y + h), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_TRIM, (x + w // 2, y + h), (x + w, y + h - 25), 1)

        # Crown on banner
        draw_crown(self.surface, x + w // 2, y + 80, 24, 16, (180, 140, 45))

    # ── 2. Large 3D Decorative Chess Pawns ────────────────────────────
    def _draw_decorative_pawns(self):
        """Draw the large 3D Golden Pawn on the left and Deep Blue Pawn on the right."""
        # Left Wooden Pedestal & Gold Pawn
        p1_cx = 120
        p_base_y = 350
        self._draw_pedestal_block(p1_cx, p_base_y, 90, 45, is_gold=True)
        self._draw_3d_chess_pawn(p1_cx, p_base_y - 12, height=140, is_gold=True)

        # Right Wooden Pedestal & Blue Pawn
        p2_cx = SCREEN_WIDTH - 120
        self._draw_pedestal_block(p2_cx, p_base_y, 90, 45, is_gold=False)
        self._draw_3d_chess_pawn(p2_cx, p_base_y - 12, height=140, is_gold=False)

    def _draw_pedestal_block(self, cx: int, top_y: int, width: int, height: int, is_gold: bool):
        """Draw beveled tiered wooden/gold block supporting the pawn."""
        # Base tier
        base_rect = pygame.Rect(cx - width // 2 - 8, top_y + 12, width + 16, height - 12)
        draw_gradient_rect(self.surface, base_rect, (35, 25, 12), (18, 12, 6), border_radius=4)
        pygame.draw.rect(self.surface, COLOR_GOLD_TRIM, base_rect, width=1, border_radius=4)

        # Top tier
        top_rect = pygame.Rect(cx - width // 2, top_y, width, 24)
        top_col = (75, 52, 22) if is_gold else (25, 38, 62)
        bot_col = (45, 30, 12) if is_gold else (15, 22, 38)
        draw_gradient_rect(self.surface, top_rect, top_col, bot_col, border_radius=3)
        pygame.draw.rect(self.surface, COLOR_GOLD_FRAME if is_gold else COLOR_CYAN_DARK, top_rect, width=1, border_radius=3)

    def _draw_3d_chess_pawn(self, cx: int, base_y: int, height: int, is_gold: bool):
        """Render a shaded 3D chess pawn with head sphere, collar, neck, and flared base."""
        # Colors
        c_glow = (255, 215, 80, 80) if is_gold else (50, 150, 255, 70)
        c_light = COLOR_GOLD_LIGHT if is_gold else COLOR_CYAN_LIGHT
        c_mid = COLOR_GOLD_PRIMARY if is_gold else COLOR_CYAN_BLUE
        c_dark = COLOR_GOLD_DARK if is_gold else (12, 40, 90)

        # Ambient aura behind pawn
        glow_surf = pygame.Surface((180, 220), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, c_glow, (90, 110), 65)
        self.surface.blit(glow_surf, (cx - 90, base_y - height + 20))

        # 1. Base foot (flared disc)
        foot_rect = pygame.Rect(cx - 32, base_y - 14, 64, 20)
        draw_gradient_rect(self.surface, foot_rect, c_mid, c_dark, border_radius=8)
        pygame.draw.rect(self.surface, c_light, foot_rect, width=1, border_radius=8)

        # 2. Lower base ring
        ring_rect = pygame.Rect(cx - 24, base_y - 28, 48, 16)
        draw_gradient_rect(self.surface, ring_rect, c_light, c_mid, border_radius=6)

        # 3. Slender Curved Body (Trapezoid from base to collar)
        body_poly = [
            (cx - 20, base_y - 28),
            (cx - 10, base_y - 75),
            (cx + 10, base_y - 75),
            (cx + 20, base_y - 28),
        ]
        pygame.draw.polygon(self.surface, c_mid, body_poly)
        pygame.draw.polygon(self.surface, c_light, body_poly, width=1)
        # Highlight on left side of body
        pygame.draw.line(self.surface, c_light, (cx - 16, base_y - 28), (cx - 8, base_y - 75), 2)

        # 4. Collar ring
        collar_rect = pygame.Rect(cx - 16, base_y - 82, 32, 10)
        draw_gradient_rect(self.surface, collar_rect, c_light, c_mid, border_radius=4)

        # 5. Head Sphere (Pawn top ball)
        head_cy = base_y - 102
        head_radius = 22
        # Drop shadow
        pygame.draw.circle(self.surface, (5, 8, 15), (cx + 2, head_cy + 3), head_radius)
        # Outer sphere
        pygame.draw.circle(self.surface, c_dark, (cx, head_cy), head_radius)
        pygame.draw.circle(self.surface, c_mid, (cx, head_cy), head_radius - 2)
        # Highlight sphere offset top-left for 3D gloss
        pygame.draw.circle(self.surface, c_light, (cx - 6, head_cy - 6), head_radius - 8)
        pygame.draw.circle(self.surface, (255, 255, 255), (cx - 8, head_cy - 8), 5)

    # ── 3. Top Center Logo & Crown ────────────────────────────────────
    def _draw_logo_and_crown(self):
        cx = SCREEN_WIDTH // 2
        top_y = 28

        # Ornate Golden Crown
        crown_w = 54
        crown_h = 32
        draw_crown(self.surface, cx, top_y + 16, crown_w, crown_h, COLOR_GOLD_PRIMARY)

        # Crown ambient light glow
        crown_glow = pygame.Surface((120, 80), pygame.SRCALPHA)
        pygame.draw.circle(crown_glow, (255, 215, 80, 60), (60, 40), 45)
        self.surface.blit(crown_glow, (cx - 60, top_y - 15))

        # "Quoridor" (silver chrome) + "AI" (gold)
        logo_y = top_y + 44
        q_surf = self.font_logo_big.render("Quoridor", True, (245, 248, 255))
        ai_surf = self.font_logo_ai.render("AI", True, COLOR_GOLD_PRIMARY)

        total_w = q_surf.get_width() + ai_surf.get_width() + 4
        start_x = cx - total_w // 2

        # Silver chrome shadow + main
        q_shadow = self.font_logo_big.render("Quoridor", True, (15, 20, 35))
        ai_shadow = self.font_logo_ai.render("AI", True, (40, 25, 5))
        self.surface.blit(q_shadow, (start_x + 2, logo_y + 3))
        self.surface.blit(ai_shadow, (start_x + q_surf.get_width() + 6, logo_y + 3))

        self.surface.blit(q_surf, (start_x, logo_y))
        self.surface.blit(ai_surf, (start_x + q_surf.get_width() + 4, logo_y))

    # ── 4. Top-Right Buttons ──────────────────────────────────────────
    def _draw_top_right_buttons(self):
        """Settings gear icon and Exit 'X' icon buttons."""
        mx, my = pygame.mouse.get_pos()

        # Settings Button
        self.rect_btn_settings = pygame.Rect(SCREEN_WIDTH - 96, 20, 32, 32)
        is_h_set = self.rect_btn_settings.collidepoint(mx, my)
        bg_set = (30, 42, 65) if is_h_set else (18, 25, 42)
        pygame.draw.circle(self.surface, bg_set, self.rect_btn_settings.center, 16)
        pygame.draw.circle(self.surface, COLOR_GOLD_FRAME, self.rect_btn_settings.center, 16, width=1)
        self._draw_mini_gear(self.rect_btn_settings.centerx, self.rect_btn_settings.centery)

        # Exit 'X' Button
        self.rect_btn_exit = pygame.Rect(SCREEN_WIDTH - 52, 20, 32, 32)
        is_h_exit = self.rect_btn_exit.collidepoint(mx, my)
        bg_exit = (60, 25, 25) if is_h_exit else (18, 25, 42)
        border_exit = (240, 80, 80) if is_h_exit else COLOR_GOLD_FRAME
        pygame.draw.circle(self.surface, bg_exit, self.rect_btn_exit.center, 16)
        pygame.draw.circle(self.surface, border_exit, self.rect_btn_exit.center, 16, width=1)

        # Draw 'X'
        ecx, ecy = self.rect_btn_exit.center
        x_col = (255, 120, 120) if is_h_exit else COLOR_TEXT_MUTED
        pygame.draw.line(self.surface, x_col, (ecx - 5, ecy - 5), (ecx + 5, ecy + 5), 2)
        pygame.draw.line(self.surface, x_col, (ecx - 5, ecy + 5), (ecx + 5, ecy - 5), 2)

    def _draw_mini_gear(self, cx: int, cy: int):
        """Draw small golden gear icon."""
        pygame.draw.circle(self.surface, COLOR_GOLD_LIGHT, (cx, cy), 6, width=2)
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            x1 = cx + int(math.cos(rad) * 6)
            y1 = cy + int(math.sin(rad) * 6)
            x2 = cx + int(math.cos(rad) * 9)
            y2 = cy + int(math.sin(rad) * 9)
            pygame.draw.line(self.surface, COLOR_GOLD_LIGHT, (x1, y1), (x2, y2), 2)

    # ── 5. Central Floating Card ──────────────────────────────────────
    def _draw_central_card(self):
        """Draw the main glassmorphism setup container."""
        card_w = 540
        card_h = 252
        card_x = (SCREEN_WIDTH - card_w) // 2
        card_y = 150
        card_rect = pygame.Rect(card_x, card_y, card_w, card_h)

        # Glass panel with gold frame
        draw_glass_card(self.surface, card_rect, border_color=COLOR_GOLD_FRAME, border_radius=16)

        # Corner gold diamonds
        for cx, cy in [(card_rect.left + 10, card_rect.top + 10),
                       (card_rect.right - 10, card_rect.top + 10),
                       (card_rect.left + 10, card_rect.bottom - 10),
                       (card_rect.right - 10, card_rect.bottom - 10)]:
            draw_diamond(self.surface, cx, cy, 3, COLOR_GOLD_LIGHT)

        # Card Title: "―◇― Select Game Mode ―◇―"
        sec_y = card_y + 16
        div_text = self.font_section.render("Select Game Mode", True, COLOR_GOLD_LIGHT)
        dt_w = div_text.get_width()
        cx = card_rect.centerx
        self.surface.blit(div_text, (cx - dt_w // 2, sec_y))

        # Flanking gold lines
        line_left_end = cx - dt_w // 2 - 12
        line_right_start = cx + dt_w // 2 + 12
        pygame.draw.line(self.surface, COLOR_GOLD_DARK, (card_x + 35, sec_y + 9), (line_left_end, sec_y + 9), 1)
        pygame.draw.line(self.surface, COLOR_GOLD_DARK, (line_right_start, sec_y + 9), (card_rect.right - 35, sec_y + 9), 1)
        draw_diamond(self.surface, line_left_end, sec_y + 9, 3, COLOR_GOLD_PRIMARY)
        draw_diamond(self.surface, line_right_start, sec_y + 9, 3, COLOR_GOLD_PRIMARY)

        # ── Mode Buttons (Side by Side) ───────────────────────────────
        btn_w = 230
        btn_h = 110
        btn_y = card_y + 44

        # PvP Button (Left)
        self.rect_btn_pvp = pygame.Rect(card_x + 26, btn_y, btn_w, btn_h)
        self._draw_pvp_card(self.rect_btn_pvp, is_active=(self.selected_mode == MODE_PVP))

        # PvAI Button (Right)
        self.rect_btn_pvai = pygame.Rect(card_rect.right - 26 - btn_w, btn_y, btn_w, btn_h)
        self._draw_pvai_card(self.rect_btn_pvai, is_active=(self.selected_mode == MODE_PVAI))

        # ── Options Row (First Player & Difficulty) ───────────────────
        opt_y = btn_y + btn_h + 18

        # Left Column: First Player to Move
        fp_x = card_x + 30
        fp_title = self.font_section.render("First Player to Move", True, COLOR_TEXT_WHITE)
        self.surface.blit(fp_title, (fp_x + 10, opt_y))

        # Pills: [Player 1] (with play arrow if selected) and [Player 2] (with play arrow if selected)
        pill_w = 100
        pill_h = 32
        pill_y = opt_y + 26

        self.rect_pill_p1 = pygame.Rect(fp_x, pill_y, pill_w, pill_h)
        self._draw_pill_button(self.rect_pill_p1, "Player 1", is_selected=(self.first_player == 1), is_gold=True, show_arrow=(self.first_player == 1))

        self.rect_pill_p2 = pygame.Rect(fp_x + pill_w + 12, pill_y, pill_w, pill_h)
        self._draw_pill_button(self.rect_pill_p2, "Player 2", is_selected=(self.first_player == 2), is_gold=True, show_arrow=(self.first_player == 2))

        # Right Column: AI Difficulty
        diff_x = card_rect.right - 245
        diff_title_str = "AI Difficulty" if self.selected_mode == MODE_PVAI else "AI Difficulty (PvAI only)"
        diff_title_col = COLOR_TEXT_WHITE if self.selected_mode == MODE_PVAI else COLOR_TEXT_MUTED
        diff_title = self.font_section.render(diff_title_str, True, diff_title_col)
        self.surface.blit(diff_title, (diff_x + 10, opt_y))

        # 3 Pills: [Easy] [Medium] [Hard]
        dp_w = 66
        dp_h = 32
        dp_y = pill_y

        self.rect_diff_easy = pygame.Rect(diff_x, dp_y, dp_w, dp_h)
        self._draw_pill_button(self.rect_diff_easy, "Easy", is_selected=(self.selected_diff == DIFF_EASY), is_gold=True, dimmed=(self.selected_mode != MODE_PVAI))

        self.rect_diff_med = pygame.Rect(diff_x + dp_w + 8, dp_y, dp_w, dp_h)
        self._draw_pill_button(self.rect_diff_med, "Medium", is_selected=(self.selected_diff == DIFF_MEDIUM), is_gold=True, dimmed=(self.selected_mode != MODE_PVAI))

        self.rect_diff_hard = pygame.Rect(diff_x + (dp_w + 8) * 2, dp_y, dp_w, dp_h)
        self._draw_pill_button(self.rect_diff_hard, "Hard", is_selected=(self.selected_diff == DIFF_HARD), is_gold=True, dimmed=(self.selected_mode != MODE_PVAI))

    def _draw_pvp_card(self, rect: pygame.Rect, is_active: bool):
        """Draw Player vs Player card with two-person avatar icon."""
        mx, my = pygame.mouse.get_pos()
        is_hover = rect.collidepoint(mx, my)

        # Card body
        if is_active:
            draw_gradient_rect(self.surface, rect, (65, 48, 18), (28, 20, 8), border_radius=12)
            pygame.draw.rect(self.surface, COLOR_GOLD_PRIMARY, rect, width=2, border_radius=12)
            # Outer aura
            glow_surf = pygame.Surface((rect.width + 12, rect.height + 12), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (246, 195, 67, 50), (0, 0, rect.width + 12, rect.height + 12), border_radius=16)
            self.surface.blit(glow_surf, (rect.x - 6, rect.y - 6))
        else:
            bg_col = (22, 30, 48) if is_hover else (12, 18, 30)
            border_col = COLOR_GOLD_LIGHT if is_hover else (35, 48, 72)
            pygame.draw.rect(self.surface, bg_col, rect, border_radius=12)
            pygame.draw.rect(self.surface, border_col, rect, width=1, border_radius=12)

        # Two-Player Icon
        icon_cx = rect.centerx
        icon_cy = rect.y + 36
        self._draw_two_players_icon(icon_cx, icon_cy, is_active)

        # Label
        title_col = COLOR_GOLD_LIGHT if is_active else COLOR_TEXT_WHITE
        title_t = self.font_card_title.render("Player vs Player", True, title_col)
        sub_t = self.font_card_sub.render("(PvP)", True, COLOR_GOLD_PRIMARY if is_active else COLOR_TEXT_MUTED)

        self.surface.blit(title_t, title_t.get_rect(center=(rect.centerx, rect.y + 74)))
        self.surface.blit(sub_t, sub_t.get_rect(center=(rect.centerx, rect.y + 94)))

    def _draw_two_players_icon(self, cx: int, cy: int, is_active: bool):
        """Draw two clean human avatar silhouettes."""
        col = (255, 255, 255) if is_active else COLOR_TEXT_MUTED
        # Left person
        pygame.draw.circle(self.surface, col, (cx - 10, cy - 6), 6)
        pygame.draw.arc(self.surface, col, (cx - 20, cy + 2, 20, 16), 0, math.pi, 3)
        # Right person
        pygame.draw.circle(self.surface, col, (cx + 10, cy - 6), 6)
        pygame.draw.arc(self.surface, col, (cx, cy + 2, 20, 16), 0, math.pi, 3)

    def _draw_pvai_card(self, rect: pygame.Rect, is_active: bool):
        """Draw Player vs AI card with robot head avatar icon."""
        mx, my = pygame.mouse.get_pos()
        is_hover = rect.collidepoint(mx, my)

        if is_active:
            draw_gradient_rect(self.surface, rect, (16, 44, 90), (8, 22, 50), border_radius=12)
            pygame.draw.rect(self.surface, COLOR_CYAN_BLUE, rect, width=2, border_radius=12)
            # Outer blue aura
            glow_surf = pygame.Surface((rect.width + 12, rect.height + 12), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (43, 142, 255, 60), (0, 0, rect.width + 12, rect.height + 12), border_radius=16)
            self.surface.blit(glow_surf, (rect.x - 6, rect.y - 6))
        else:
            bg_col = (22, 30, 48) if is_hover else (12, 18, 30)
            border_col = COLOR_CYAN_LIGHT if is_hover else (35, 48, 72)
            pygame.draw.rect(self.surface, bg_col, rect, border_radius=12)
            pygame.draw.rect(self.surface, border_col, rect, width=1, border_radius=12)

        # Robot Icon
        icon_cx = rect.centerx
        icon_cy = rect.y + 36
        self._draw_robot_icon(icon_cx, icon_cy, is_active)

        # Label
        title_col = COLOR_CYAN_LIGHT if is_active else COLOR_TEXT_WHITE
        title_t = self.font_card_title.render("Player vs AI", True, title_col)
        sub_t = self.font_card_sub.render("(PvAI)", True, COLOR_CYAN_BLUE if is_active else COLOR_TEXT_MUTED)

        self.surface.blit(title_t, title_t.get_rect(center=(rect.centerx, rect.y + 74)))
        self.surface.blit(sub_t, sub_t.get_rect(center=(rect.centerx, rect.y + 94)))

    def _draw_robot_icon(self, cx: int, cy: int, is_active: bool):
        """Draw stylized robot avatar icon matching reference image."""
        col = (255, 255, 255) if is_active else COLOR_TEXT_MUTED
        # Antenna
        pygame.draw.line(self.surface, col, (cx, cy - 14), (cx, cy - 8), 2)
        pygame.draw.circle(self.surface, col, (cx, cy - 14), 3)

        # Head box
        head_rect = pygame.Rect(cx - 13, cy - 8, 26, 22)
        pygame.draw.rect(self.surface, col, head_rect, width=2, border_radius=6)

        # Eyes & mouth screen
        pygame.draw.circle(self.surface, col, (cx - 5, cy + 1), 2)
        pygame.draw.circle(self.surface, col, (cx + 5, cy + 1), 2)
        pygame.draw.line(self.surface, col, (cx - 4, cy + 7), (cx + 4, cy + 7), 2)

        # Ears
        pygame.draw.rect(self.surface, col, (cx - 16, cy - 2, 3, 8), border_radius=1)
        pygame.draw.rect(self.surface, col, (cx + 13, cy - 2, 3, 8), border_radius=1)

    def _draw_pill_button(self, rect: pygame.Rect, label: str, is_selected: bool, is_gold: bool, dimmed: bool = False, show_arrow: bool = False):
        """Draw rounded option pill with gold/dark styling and optional vector arrow."""
        mx, my = pygame.mouse.get_pos()
        is_hover = rect.collidepoint(mx, my) and not dimmed

        if is_selected and not dimmed:
            # Active selection: Rich golden capsule
            draw_gradient_rect(self.surface, rect, COLOR_GOLD_PRIMARY, COLOR_GOLD_DARK, border_radius=16)
            pygame.draw.rect(self.surface, COLOR_GOLD_LIGHT, rect, width=1, border_radius=16)
            text_col = (25, 18, 5)  # Dark bold text
        else:
            # Inactive capsule
            bg_col = (28, 38, 58) if is_hover else (12, 18, 30)
            border_col = COLOR_GOLD_FRAME if is_hover else (35, 48, 70)
            pygame.draw.rect(self.surface, bg_col, rect, border_radius=16)
            pygame.draw.rect(self.surface, border_col, rect, width=1, border_radius=16)
            text_col = COLOR_TEXT_MUTED if dimmed else COLOR_TEXT_WHITE

        lbl_t = self.font_pill.render(label, True, text_col)
        if show_arrow:
            total_w = 7 + 6 + lbl_t.get_width()
            start_x = rect.centerx - total_w // 2
            tri_y = rect.centery
            pygame.draw.polygon(self.surface, text_col, [
                (start_x, tri_y - 4),
                (start_x + 6, tri_y),
                (start_x, tri_y + 4),
            ])
            self.surface.blit(lbl_t, (start_x + 13, rect.centery - lbl_t.get_height() // 2))
        else:
            self.surface.blit(lbl_t, lbl_t.get_rect(center=rect.center))

    # ── 6. Large Beveled Golden [▶ Start Game] Button ────────────────
    def _draw_start_button(self):
        """Draw large glowing golden button flanked by ornamental diamond lines."""
        cx = SCREEN_WIDTH // 2
        btn_y = 436
        btn_w = 260
        btn_h = 50

        self.rect_start_btn = pygame.Rect(cx - btn_w // 2, btn_y, btn_w, btn_h)

        mx, my = pygame.mouse.get_pos()
        is_hover = self.rect_start_btn.collidepoint(mx, my)

        # Ornamental diamond divider lines on left and right
        line_y = btn_y + btn_h // 2
        pygame.draw.line(self.surface, COLOR_GOLD_DARK, (cx - 240, line_y), (self.rect_start_btn.left - 24, line_y), 2)
        pygame.draw.line(self.surface, COLOR_GOLD_DARK, (self.rect_start_btn.right + 24, line_y), (cx + 240, line_y), 2)

        # Diamond emblems
        draw_diamond(self.surface, self.rect_start_btn.left - 16, line_y, 5, COLOR_GOLD_PRIMARY)
        draw_diamond(self.surface, self.rect_start_btn.right + 16, line_y, 5, COLOR_GOLD_PRIMARY)

        # Pulsing golden glow behind button
        pulse = abs(math.sin(self._tick * 0.06)) * 6 if not is_hover else 8
        glow_rect = self.rect_start_btn.inflate(12 + pulse, 8 + pulse)
        glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (246, 195, 67, 80), (0, 0, glow_rect.width, glow_rect.height), border_radius=26)
        self.surface.blit(glow_surf, (glow_rect.x, glow_rect.y))

        # Golden button body
        col_top = (255, 230, 110) if is_hover else COLOR_GOLD_PRIMARY
        col_bot = (200, 140, 25) if is_hover else COLOR_GOLD_DARK
        draw_gradient_rect(self.surface, self.rect_start_btn, col_top, col_bot, border_radius=25)
        pygame.draw.rect(self.surface, COLOR_GOLD_LIGHT, self.rect_start_btn, width=2, border_radius=25)

        # Inner highlight arc
        pygame.draw.line(self.surface, (255, 255, 230),
                         (self.rect_start_btn.left + 24, self.rect_start_btn.top + 3),
                         (self.rect_start_btn.right - 24, self.rect_start_btn.top + 3), 1)

        # Text with clean vector play icon
        txt_str = "Start Game"
        txt_surf = self.font_start.render(txt_str, True, (25, 18, 5))
        total_w = 12 + 10 + txt_surf.get_width()
        start_x = self.rect_start_btn.centerx - total_w // 2
        tri_y = self.rect_start_btn.centery
        pygame.draw.polygon(self.surface, (25, 18, 5), [
            (start_x, tri_y - 7),
            (start_x + 11, tri_y),
            (start_x, tri_y + 7),
        ])
        self.surface.blit(txt_surf, (start_x + 22, self.rect_start_btn.centery - txt_surf.get_height() // 2))

        # Bottom hint
        hint = self.font_small.render("Press ENTER or click to start  •  ESC to exit", True, COLOR_TEXT_MUTED)
        self.surface.blit(hint, hint.get_rect(center=(cx, btn_y + btn_h + 22)))

    # ── Event Handling ───────────────────────────────────────────────
    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Handle mouse clicks and keyboard shortcuts."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.selected_mode = MODE_PVP
            elif event.key == pygame.K_2:
                self.selected_mode = MODE_PVAI
            elif event.key == pygame.K_3:
                self.selected_diff = DIFF_EASY
            elif event.key == pygame.K_4:
                self.selected_diff = DIFF_MEDIUM
            elif event.key == pygame.K_5:
                self.selected_diff = DIFF_HARD
            elif event.key == pygame.K_f:
                self.first_player = 2 if self.first_player == 1 else 1
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return "start"
            elif event.key == pygame.K_ESCAPE:
                return "quit"

        # Mouse clicks
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            # Start Game button
            if self.rect_start_btn.collidepoint(pos):
                return "start"

            # Exit button
            if self.rect_btn_exit.collidepoint(pos):
                return "quit"

            # Mode selection
            if self.rect_btn_pvp.collidepoint(pos):
                self.selected_mode = MODE_PVP
            elif self.rect_btn_pvai.collidepoint(pos):
                self.selected_mode = MODE_PVAI

            # First Player pills
            elif self.rect_pill_p1.collidepoint(pos):
                self.first_player = 1
            elif self.rect_pill_p2.collidepoint(pos):
                self.first_player = 2

            # Difficulty pills
            elif self.rect_diff_easy.collidepoint(pos):
                self.selected_diff = DIFF_EASY
            elif self.rect_diff_med.collidepoint(pos):
                self.selected_diff = DIFF_MEDIUM
            elif self.rect_diff_hard.collidepoint(pos):
                self.selected_diff = DIFF_HARD

        return None
