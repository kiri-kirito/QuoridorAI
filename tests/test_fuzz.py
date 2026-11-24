"""Fuzz test: thousands of random-playout games that never crash, never reach an illegal state and always end (Section 12, 20.6)."""

import unittest
import random
from config import MAX_PLIES
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_P1_WON,
    STATUS_P2_WON,
    STATUS_DRAW,
)
from game.player import PLAYER_1, PLAYER_2
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from game.game_engine import GameEngine


class TestFuzz(unittest.TestCase):
    def test_random_playouts(self):
        """Run 1,000 random-playout games to ensure the engine never crashes or produces invalid states."""
        rng = random.Random(366)
        num_games = 1000

        completed_games = 0
        end_reasons = {"goal": 0, "turn_cap": 0, "repetition": 0}

        for game_idx in range(num_games):
            engine = GameEngine()

            while not engine.state.is_terminal():
                # 50% chance to place a wall if walls remain, otherwise move pawn
                current_player = engine.state.current_player
                walls_left = (
                    engine.state.p1_walls_left
                    if current_player == PLAYER_1
                    else engine.state.p2_walls_left
                )

                chosen_move = None
                pawn_moves = get_legal_pawn_moves(engine.state)

                if walls_left > 0 and rng.random() < 0.5:
                    # Attempt up to 15 random wall candidates
                    for _ in range(15):
                        r = rng.randint(0, 7)
                        c = rng.randint(0, 7)
                        o = rng.choice([H, V])
                        w = WallMove(r, c, o)
                        if is_legal_wall_move(engine.state, w):
                            chosen_move = w
                            break

                if chosen_move is None:
                    # Fall back to legal pawn moves
                    self.assertTrue(
                        len(pawn_moves) > 0,
                        f"Game {game_idx} at ply {engine.state.ply_count} has no legal pawn moves!",
                    )
                    chosen_move = rng.choice(pawn_moves)

                success = engine.make_move(chosen_move)
                self.assertTrue(success)

            # Game finished
            self.assertIn(
                engine.state.game_status,
                [STATUS_P1_WON, STATUS_P2_WON, STATUS_DRAW],
            )
            self.assertIsNotNone(engine.state.end_reason)
            self.assertLessEqual(engine.state.ply_count, MAX_PLIES)
            end_reasons[engine.state.end_reason] += 1
            completed_games += 1

        self.assertEqual(completed_games, num_games)
        # Verify that all termination conditions can happen in random play
        self.assertGreater(end_reasons["goal"], 0)
        self.assertGreater(end_reasons["turn_cap"] + end_reasons["repetition"], 0)


if __name__ == "__main__":
    unittest.main()
