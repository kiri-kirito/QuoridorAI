"""Tests for wall overlap, crossing, out of bounds and path-blocking rejection."""

import unittest
from game.state import GameState
from game.player import PLAYER_1
from game.move import WallMove, H, V
from game.rules import is_legal_wall_move


class TestWallBlocking(unittest.TestCase):
    def test_out_of_bounds(self):
        state = GameState()
        # Out of bounds anchors: board is 0..8 cells, wall anchors are 0..7
        self.assertFalse(is_legal_wall_move(state, WallMove(-1, 0, H)))
        self.assertFalse(is_legal_wall_move(state, WallMove(0, -1, H)))
        self.assertFalse(is_legal_wall_move(state, WallMove(8, 0, H)))
        self.assertFalse(is_legal_wall_move(state, WallMove(0, 8, V)))
        # Boundary valid
        self.assertTrue(is_legal_wall_move(state, WallMove(0, 0, H)))
        self.assertTrue(is_legal_wall_move(state, WallMove(7, 7, V)))

    def test_exact_overlap(self):
        w = WallMove(3, 3, H)
        state = GameState(walls={w})
        self.assertFalse(is_legal_wall_move(state, WallMove(3, 3, H)))

    def test_crossing_wall(self):
        # A horizontal wall and vertical wall with the same anchor intersect at the midpoint
        w = WallMove(3, 3, H)
        state = GameState(walls={w})
        self.assertFalse(is_legal_wall_move(state, WallMove(3, 3, V)))

    def test_shared_half_wall_segment_overlap(self):
        # H wall at (3, 3) covers columns 3 and 4 at row 3.
        # H wall at (3, 2) covers columns 2 and 3 at row 3 -> shares column 3 segment!
        # H wall at (3, 4) covers columns 4 and 5 at row 3 -> shares column 4 segment!
        w = WallMove(3, 3, H)
        state = GameState(walls={w})
        self.assertFalse(is_legal_wall_move(state, WallMove(3, 2, H)))
        self.assertFalse(is_legal_wall_move(state, WallMove(3, 4, H)))
        # But H wall at (3, 1) does not overlap
        self.assertTrue(is_legal_wall_move(state, WallMove(3, 1, H)))
        # And H wall at (3, 5) does not overlap
        self.assertTrue(is_legal_wall_move(state, WallMove(3, 5, H)))

        # Same for vertical:
        wv = WallMove(3, 3, V)
        state_v = GameState(walls={wv})
        self.assertFalse(is_legal_wall_move(state_v, WallMove(2, 3, V)))
        self.assertFalse(is_legal_wall_move(state_v, WallMove(4, 3, V)))
        self.assertTrue(is_legal_wall_move(state_v, WallMove(1, 3, V)))
        self.assertTrue(is_legal_wall_move(state_v, WallMove(5, 3, V)))

    def test_path_blocking_rejected(self):
        # Build a box of walls around P2 at (0, 4) leaving only one opening, then close it.
        # P2 is at (0, 4).
        # H wall at (0, 3) blocks (0, 3)<->(1, 3) and (0, 4)<->(1, 4)
        # H wall at (0, 5) blocks (0, 5)<->(1, 5) and (0, 6)<->(1, 6)
        # V wall at (0, 3) blocks (0, 3)<->(0, 4) and (1, 3)<->(1, 4)
        # Now P2 at (0, 4) can only move right to (0, 5).
        # If we place V wall at (0, 4), it blocks (0, 4)<->(0, 5) and completely traps P2!
        w1 = WallMove(0, 3, H)
        w2 = WallMove(0, 5, H)
        w3 = WallMove(0, 3, V)
        state = GameState(walls={w1, w2, w3}, current_player=PLAYER_1)

        trapping_wall = WallMove(0, 4, V)
        self.assertFalse(is_legal_wall_move(state, trapping_wall))


if __name__ == "__main__":
    unittest.main()
