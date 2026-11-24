"""Pygame menu: PvP, PvAI, difficulty, first player selection (Section 13)."""

import pygame
from interface.display import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BG, COLOR_TEXT, COLOR_TEXT_MUTED

# Menu states
MODE_PVP = "pvp"
MODE_PVAI = "pvai"

DIFF_EASY = "Easy (Random/AI 1)"
DIFF_MEDIUM = "Medium (AI 3 - Depth 2)"
DIFF_HARD = "Hard (AI 4 - Depth 3)"


class GameMenu:
    def __init__(self, surface: pygame.Surface):
        self.surface = surface
        self.font_title = pygame.font.SysFont("Arial", 32, bold=True)
        self.font_opt = pygame.font.SysFont("Arial", 20)
        self.font_small = pygame.font.SysFont("Arial", 15)

        self.selected_mode: str = MODE_PVP
        self.selected_diff: str = DIFF_MEDIUM
        self.first_player: int = 1  # 1 or 2

    def draw(self):
        """Draw interactive setup menu."""
        self.surface.fill(COLOR_BG)

        # Title
        t = self.font_title.render("QuoriGen AI", True, (250, 166, 26))
        t_rect = t.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.surface.blit(t, t_rect)

        sub = self.font_opt.render("CSE366 Artificial Intelligence Project", True, COLOR_TEXT_MUTED)
        sub_rect = sub.get_rect(center=(SCREEN_WIDTH // 2, 120))
        self.surface.blit(sub, sub_rect)

        # Mode Options
        y = 180
        m_head = self.font_opt.render("Select Game Mode [Press 1 or 2]:", True, COLOR_TEXT)
        self.surface.blit(m_head, (80, y))

        pvp_color = (67, 181, 129) if self.selected_mode == MODE_PVP else COLOR_TEXT_MUTED
        pvai_color = (67, 181, 129) if self.selected_mode == MODE_PVAI else COLOR_TEXT_MUTED

        pvp_txt = self.font_opt.render("  [1] Player vs Player (PvP)", True, pvp_color)
        pvai_txt = self.font_opt.render("  [2] Player vs AI (PvAI)", True, pvai_color)

        self.surface.blit(pvp_txt, (100, y + 34))
        self.surface.blit(pvai_txt, (100, y + 68))

        # First Player Selection
        y = 310
        fp_head = self.font_opt.render("First Player to Move [Press F to Toggle]:", True, COLOR_TEXT)
        self.surface.blit(fp_head, (80, y))

        fp_txt = self.font_opt.render(f"  Starting Player: Player {self.first_player}", True, (250, 166, 26))
        self.surface.blit(fp_txt, (100, y + 34))

        # Difficulty selection for PvAI
        y = 365
        diff_head = self.font_opt.render("AI Difficulty [Press 3 Easy, 4 Medium, 5 Hard]:", True, COLOR_TEXT)
        self.surface.blit(diff_head, (80, y))
        diff_txt = self.font_opt.render(f"  {self.selected_diff}", True, (250, 166, 26))
        self.surface.blit(diff_txt, (100, y + 34))

        # Instructions
        start_txt = self.font_title.render("Press ENTER to Start Game", True, (255, 255, 255))
        start_rect = start_txt.get_rect(center=(SCREEN_WIDTH // 2, 480))
        self.surface.blit(start_txt, start_rect)

        esc_txt = self.font_small.render("Press ESC to exit anytime.", True, COLOR_TEXT_MUTED)
        esc_rect = esc_txt.get_rect(center=(SCREEN_WIDTH // 2, 530))
        self.surface.blit(esc_txt, esc_rect)

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Handle menu interactions. Return 'start' to launch game, 'quit' to exit."""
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
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return "start"
            elif event.key == pygame.K_ESCAPE:
                return "quit"
        return None
