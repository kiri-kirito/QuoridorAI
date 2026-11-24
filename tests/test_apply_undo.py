"""Tests for apply/undo restoring every search-relevant field."""

import unittest
import random
from game.state import GameState
from game.player import PLAYER_1
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move


class TestApplyUndo(unittest.TestCase):
    def test_single_pawn_apply_undo(self):
        state = GameState()
        orig_key = state.state_key()
        orig_hash = hash(state)

        move = PawnMove(7, 4)
        state.apply(move)
        self.assertEqual(state.p1_position, (7, 4))
        self.assertEqual(state.ply_count, 1)

        state.undo(move)
        self.assertEqual(state.state_key(), orig_key)
        self.assertEqual(hash(state), orig_hash)
        self.assertEqual(state.p1_position, (8, 4))
        self.assertEqual(state.ply_count, 0)
        self.assertEqual(state.current_player, PLAYER_1)

    def test_single_wall_apply_undo(self):
        state = GameState()
        orig_key = state.state_key()
        orig_hash = hash(state)

        wall = WallMove(4, 4, H)
        state.apply(wall)
        self.assertIn(wall, state.walls)
        self.assertEqual(state.p1_walls_left, 9)
        self.assertEqual(state.ply_count, 1)

        state.undo(wall)
        self.assertEqual(state.state_key(), orig_key)
        self.assertEqual(hash(state), orig_hash)
        self.assertNotIn(wall, state.walls)
        self.assertEqual(state.p1_walls_left, 10)
        self.assertEqual(len(state.blocked_edges), 0)

    def test_random_sequence_apply_undo(self):
        """Play a sequence of random legal moves, then undo them all and assert state is identical."""
        rng = random.Random(42)
        state = GameState()
        initial_key = state.state_key()
        initial_hash = hash(state)

        applied_moves = []
        for _ in range(30):
            if state.is_terminal():
                break

            # 50% chance pawn move, 50% wall move if available
            pawn_moves = get_legal_pawn_moves(state)
            do_wall = rng.random() < 0.5 and (
                (state.p1_walls_left > 0 if state.current_player == PLAYER_1 else state.p2_walls_left > 0)
            )

            chosen_move = None
            if do_wall:
                # Try finding a random legal wall
                for _ in range(20):
                    r = rng.randint(0, 7)
                    c = rng.randint(0, 7)
                    o = rng.choice([H, V])
                    w = WallMove(r, c, o)
                    if is_legal_wall_move(state, w):
                        chosen_move = w
                        break

            if chosen_move is None and pawn_moves:
                chosen_move = rng.choice(pawn_moves)

            if chosen_move is None:
                break

            state.apply(chosen_move)
            applied_moves.append(chosen_move)

        # Now undo everything in reverse
        for m in reversed(applied_moves):
            state.undo(m)

        self.assertEqual(state.state_key(), initial_key)
        self.assertEqual(hash(state), initial_hash)
        self.assertEqual(state.ply_count, 0)
        self.assertEqual(len(state._undo_stack), 0)


if __name__ == "__main__":
    unittest.main()
