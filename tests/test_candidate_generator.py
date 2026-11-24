"""Tests for candidate generator: legality, pawn completeness, wall subset (Section 6.2)."""

import unittest
from game.state import GameState
from game.player import PLAYER_1
from game.move import PawnMove, WallMove
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from algorithms.move_generator import generate_candidate_moves, generate_all_legal_moves


class TestCandidateGenerator(unittest.TestCase):
    def test_candidate_properties(self):
        state = GameState()
        candidates = generate_candidate_moves(state, k=16)
        all_legal = generate_all_legal_moves(state)
        all_legal_set = set(all_legal)

        # 1. Every candidate move is legal
        for m in candidates:
            self.assertIn(m, all_legal_set)

        # 2. Every legal pawn move is included
        pawns_in_candidates = [m for m in candidates if isinstance(m, PawnMove)]
        legal_pawns = get_legal_pawn_moves(state)
        self.assertCountEqual(pawns_in_candidates, legal_pawns)

        # 3. Candidate walls are a subset of all legal walls and <= K
        candidate_walls = [m for m in candidates if isinstance(m, WallMove)]
        self.assertLessEqual(len(candidate_walls), 16)

    def test_candidate_generator_no_walls_left(self):
        state = GameState(p1_walls_left=0, current_player=PLAYER_1)
        candidates = generate_candidate_moves(state, k=16)

        for m in candidates:
            self.assertIsInstance(m, PawnMove)


if __name__ == "__main__":
    unittest.main()
