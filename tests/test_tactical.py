"""Tests for tactical positions: expected moves from hand-made positions."""

import unittest
from game.state import GameState
from game.move import PawnMove, WallMove, H, V
from game.player import PLAYER_1, PLAYER_2
from game.rules import get_legal_pawn_moves, is_legal_wall_move


class TestTactical(unittest.TestCase):
    """Should tier — tactical position tests."""
    def test_win_in_one(self):
        state = GameState(p1_position=(1, 4), p2_position=(7, 4), current_player=PLAYER_1)
        moves = get_legal_pawn_moves(state)
        self.assertIn(PawnMove(0, 4), moves)

    def test_straight_jump(self):
        state = GameState(p1_position=(4, 4), p2_position=(3, 4), current_player=PLAYER_1)
        self.assertIn(PawnMove(2, 4), get_legal_pawn_moves(state))

    def test_diagonal_jump_with_wall_behind_opponent(self):
        wall = WallMove(2, 4, H)
        state = GameState(
            p1_position=(4, 4),
            p2_position=(3, 4),
            walls={wall},
            current_player=PLAYER_1,
        )
        moves = get_legal_pawn_moves(state)
        self.assertIn(PawnMove(3, 3), moves)
        self.assertIn(PawnMove(3, 5), moves)
        self.assertNotIn(PawnMove(2, 4), moves)

    def test_wall_between_pawns_blocks_jump(self):
        wall = WallMove(3, 4, H)
        state = GameState(
            p1_position=(4, 4),
            p2_position=(3, 4),
            walls={wall},
            current_player=PLAYER_1,
        )
        self.assertNotIn(PawnMove(2, 4), get_legal_pawn_moves(state))

    def test_full_blocking_wall_is_illegal(self):
        state = GameState(
            p1_position=(8, 4),
            p2_position=(0, 4),
            walls={
                WallMove(0, 3, H),
                WallMove(0, 5, H),
                WallMove(0, 3, V),
            },
            current_player=PLAYER_1,
        )
        self.assertFalse(is_legal_wall_move(state, WallMove(0, 4, V)))

    def test_no_walls_left_only_pawn_moves(self):
        state = GameState(p1_walls_left=0, current_player=PLAYER_1)
        from algorithms.move_generator import generate_candidate_moves
        moves = generate_candidate_moves(state)
        self.assertTrue(all(isinstance(move, PawnMove) for move in moves))


if __name__ == "__main__":
    unittest.main()
