"""Tests for complete move generator (Section 6.2, 12)."""

import unittest
from game.state import GameState
from game.player import PLAYER_1
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from algorithms.move_generator import generate_all_legal_moves


class TestMoveGenerator(unittest.TestCase):
    def test_complete_generator_contains_all_legal_moves(self):
        state = GameState()
        all_moves = generate_all_legal_moves(state)

        # Check every move returned is legal
        for m in all_moves:
            if isinstance(m, PawnMove):
                self.assertIn(m, get_legal_pawn_moves(state))
            elif isinstance(m, WallMove):
                self.assertTrue(is_legal_wall_move(state, m))

        # Check all legal pawn moves are in the set
        for pm in get_legal_pawn_moves(state):
            self.assertIn(pm, all_moves)

        # On empty initial board, all 128 wall placements are legal!
        wall_moves = [m for m in all_moves if isinstance(m, WallMove)]
        self.assertEqual(len(wall_moves), 128)

    def test_complete_generator_when_zero_walls_left(self):
        state = GameState(p1_walls_left=0, current_player=PLAYER_1)
        all_moves = generate_all_legal_moves(state)

        # Only pawn moves should exist
        for m in all_moves:
            self.assertIsInstance(m, PawnMove)
        self.assertEqual(len(all_moves), len(get_legal_pawn_moves(state)))


if __name__ == "__main__":
    unittest.main()
