"""Tests for straight jump, diagonal jump, edge cases and blocked jumps."""

import unittest
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves


class TestJump(unittest.TestCase):
    def test_straight_jump(self):
        # P1 at (4, 4), P2 at (3, 4). P1's turn. No walls.
        # P1 can straight jump over P2 to (2, 4).
        state = GameState(p1_position=(4, 4), p2_position=(3, 4), current_player=PLAYER_1)
        moves = get_legal_pawn_moves(state)
        # Normal moves: (5, 4), (4, 3), (4, 5). Towards P2: straight jump to (2, 4)
        self.assertIn(PawnMove(2, 4), moves)
        self.assertNotIn(PawnMove(3, 4), moves)  # Cannot land on opponent
        self.assertEqual(len(moves), 4)

    def test_diagonal_jump_when_edge_behind_opponent(self):
        # P2 at edge (0, 4), P1 at (1, 4). P1's turn.
        # Moving up to (0, 4) meets P2. Straight jump would go to (-1, 4) which is off-board.
        # So P1 can diagonally jump to (0, 3) and (0, 5).
        state = GameState(p1_position=(1, 4), p2_position=(0, 4), current_player=PLAYER_1)
        moves = get_legal_pawn_moves(state)
        self.assertIn(PawnMove(0, 3), moves)
        self.assertIn(PawnMove(0, 5), moves)
        self.assertIn(PawnMove(2, 4), moves)  # down
        self.assertIn(PawnMove(1, 3), moves)  # left
        self.assertIn(PawnMove(1, 5), moves)  # right
        self.assertEqual(len(moves), 5)

    def test_diagonal_jump_when_wall_behind_opponent(self):
        # P1 at (4, 4), P2 at (3, 4). Wall behind P2: H wall at (2, 4).
        # H wall at (2, 4) blocks (2, 4)<->(3, 4) and (2, 5)<->(3, 5).
        # So straight jump from (3, 4) to (2, 4) is blocked!
        # Diagonal jumps should be available: (3, 3) and (3, 5).
        wall = WallMove(2, 4, H)
        state = GameState(
            p1_position=(4, 4),
            p2_position=(3, 4),
            walls={wall},
            current_player=PLAYER_1,
        )
        moves = get_legal_pawn_moves(state)
        self.assertNotIn(PawnMove(2, 4), moves)
        self.assertIn(PawnMove(3, 3), moves)
        self.assertIn(PawnMove(3, 5), moves)

    def test_both_diagonals_blocked(self):
        # P1 at (4, 4), P2 at (3, 4).
        # Wall behind P2 blocks straight jump: H wall at (2, 4)
        # Wall to the left of P2: V wall at (2, 3) blocks (2, 3)<->(2, 4) and (3, 3)<->(3, 4)
        # Wall to the right of P2: V wall at (2, 4) blocks (2, 4)<->(2, 5) and (3, 4)<->(3, 5)
        # Note: Vertical wall at (2, c) blocks row 2 and row 3 across col c and c+1.
        # Now straight jump to (2, 4) is blocked AND diagonal moves from (3, 4) to (3, 3) and (3, 5) are blocked.
        # Meanwhile (4, 4) can move to (5, 4), (4, 3), and (4, 5).
        w_behind = WallMove(2, 4, H)
        w_left = WallMove(2, 3, V)
        w_right = WallMove(2, 4, V)
        state = GameState(
            p1_position=(4, 4),
            p2_position=(3, 4),
            walls={w_behind, w_left, w_right},
            current_player=PLAYER_1,
        )
        moves = get_legal_pawn_moves(state)
        # Straight jump and diagonal jumps are blocked
        self.assertNotIn(PawnMove(2, 4), moves)
        self.assertNotIn(PawnMove(3, 3), moves)
        self.assertNotIn(PawnMove(3, 5), moves)
        self.assertNotIn(PawnMove(3, 4), moves)
        self.assertCountEqual(
            moves, [PawnMove(5, 4), PawnMove(4, 3), PawnMove(4, 5)]
        )


if __name__ == "__main__":
    unittest.main()
