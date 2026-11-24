"""QuoridorAI — main entry point.

Launches the Pygame interface for playing Quoridor.
"""

import sys
from random import Random
import pygame
from game.state import GameState
from game.game_engine import GameEngine
from game.move import WallMove
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from interface.display import BoardRenderer, SCREEN_WIDTH, SCREEN_HEIGHT
from interface.controls import InputController
from interface.menu import GameMenu, MODE_PVP
from interface.ai_worker import choose_ai_move


def run_game():
    pygame.init()
    pygame.display.set_caption("QuoridorAI")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    clock = pygame.time.Clock()

    renderer = BoardRenderer(screen)
    controller = InputController()
    menu = GameMenu(screen)

    app_state = "menu"  # "menu" or "playing"
    engine = GameEngine()
    ai_rng = Random(366)
    ai_thinking = False
    difficulty = "Medium"

    running = True
    while running:
        dt = clock.tick(60)

        # Handle window resize: keep aspect ratio, letterbox
        current_size = screen.get_size()
        if current_size != (SCREEN_WIDTH, SCREEN_HEIGHT):
            # Create a render surface at native resolution, then scale
            render_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            render_surface = screen

        # Update renderer and menu surface to render_surface
        renderer.surface = render_surface
        menu.surface = render_surface

        # -----------------------------
        # 1. Menu State
        # -----------------------------
        if app_state == "menu":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.VIDEORESIZE:
                    screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                    continue
                action = menu.handle_event(event)
                if action == "start":
                    # Initialize game with selected starting player
                    init_state = GameState(current_player=menu.first_player)
                    engine = GameEngine(init_state)
                    if menu.selected_diff.startswith("Easy"):
                        difficulty = "Easy"
                    elif menu.selected_diff.startswith("Hard"):
                        difficulty = "Hard"
                    else:
                        difficulty = "Medium"
                    app_state = "playing"
                elif action == "quit":
                    running = False

            menu.draw()

            if render_surface is not screen:
                scaled = pygame.transform.smoothscale(render_surface, screen.get_size())
                screen.blit(scaled, (0, 0))

            pygame.display.flip()
            continue

        # -----------------------------
        # 2. Playing State
        # -----------------------------
        # Map mouse to native coords if window was resized
        raw_mx, raw_my = pygame.mouse.get_pos()
        sw, sh = screen.get_size()
        mx = int(raw_mx * SCREEN_WIDTH / sw)
        my = int(raw_my * SCREEN_HEIGHT / sh)

        # Compute hover wall preview
        hover_anchor = controller.get_wall_anchor_at_pos(mx, my, controller.wall_orientation)
        hover_wall = None
        is_hover_valid = False
        if hover_anchor is not None and not engine.state.is_terminal():
            hover_wall = WallMove(hover_anchor[0], hover_anchor[1], controller.wall_orientation)
            is_hover_valid = is_legal_wall_move(engine.state, hover_wall)

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                continue

            # Remap mouse events to native resolution
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
                ex, ey = event.pos
                native_pos = (int(ex * SCREEN_WIDTH / sw), int(ey * SCREEN_HEIGHT / sh))
                event = pygame.event.Event(event.type, {
                    **{k: v for k, v in event.__dict__.items() if k != 'pos'},
                    'pos': native_pos,
                })

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    app_state = "menu"
                    continue
                if engine.state.is_terminal() and event.key == pygame.K_SPACE:
                    # Play Again
                    init_state = GameState(current_player=menu.first_player)
                    engine = GameEngine(init_state)
                    continue

            # Process human move if game is ongoing
            if not engine.state.is_terminal():
                move = controller.handle_event(event, engine.state)
                if move is not None:
                    engine.make_move(move)

        # PvAI: the human is Player 1 and the AI is Player 2.
        if (
            menu.selected_mode == "pvai"
            and not engine.state.is_terminal()
            and engine.state.current_player == 2
            and not ai_thinking
        ):
            ai_thinking = True
            controller.status_message = "AI is thinking..."
            renderer.draw(
                state=engine.state,
                legal_pawns=get_legal_pawn_moves(engine.state),
                hover_wall=None,
                is_wall_valid=False,
                status_message=controller.status_message,
                game_mode=menu.selected_mode,
            )
            if render_surface is not screen:
                scaled = pygame.transform.smoothscale(render_surface, screen.get_size())
                screen.blit(scaled, (0, 0))
            pygame.display.flip()
            pygame.event.pump()

            ai_move = choose_ai_move(engine.state, difficulty, ai_rng)
            if not engine.make_move(ai_move):
                controller.status_message = "AI move was invalid."
            else:
                controller.status_message = ""
            ai_thinking = False

        # Legal pawn moves to highlight
        legal_pawns = (
            get_legal_pawn_moves(engine.state) if not engine.state.is_terminal() else []
        )

        renderer.draw(
            state=engine.state,
            legal_pawns=legal_pawns,
            hover_wall=hover_wall,
            is_wall_valid=is_hover_valid,
            status_message=controller.status_message,
            game_mode=menu.selected_mode,
        )

        if render_surface is not screen:
            scaled = pygame.transform.smoothscale(render_surface, screen.get_size())
            screen.blit(scaled, (0, 0))

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


def main():
    """Start QuoridorAI."""
    run_game()


if __name__ == "__main__":
    main()
