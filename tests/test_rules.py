"""Tests for pawn moves, edges, one action per turn, wall count, win detection, turn cap draw."""

import unittest
from config import MAX_PLIES, WALLS_PER_PLAYER
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_P1_WON,
    STATUS_P2_WON,
    STATUS_DRAW,
)
from game.player import PLAYER_1, PLAYER_2, P1_START, P2_START
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from game.game_engine import GameEngine


class TestRules(unittest.TestCase):
    def test_initial_state(self):
        state = GameState()
        self.assertEqual(state.p1_position, P1_START)
        self.assertEqual(state.p2_position, P2_START)
        self.assertEqual(state.p1_walls_left, WALLS_PER_PLAYER)
        self.assertEqual(state.p2_walls_left, WALLS_PER_PLAYER)
        self.assertEqual(state.current_player, PLAYER_1)
        self.assertEqual(state.game_status, STATUS_ONGOING)
        self.assertEqual(state.ply_count, 0)

    def test_pawn_moves_edges_and_turn_alternation(self):
        engine = GameEngine()
        # P1 at (8, 4) -> legal moves: (7, 4), (8, 3), (8, 5) (cannot move down out of bounds)
        moves = get_legal_pawn_moves(engine.state)
        self.assertCountEqual(
            moves, [PawnMove(7, 4), PawnMove(8, 3), PawnMove(8, 5)]
        )

        # Move P1 up to (7, 4)
        success = engine.make_move(PawnMove(7, 4))
        self.assertTrue(success)
        self.assertEqual(engine.state.p1_position, (7, 4))
        self.assertEqual(engine.state.current_player, PLAYER_2)
        self.assertEqual(engine.state.ply_count, 1)

        # P2 at (0, 4) -> legal moves: (1, 4), (0, 3), (0, 5)
        moves_p2 = get_legal_pawn_moves(engine.state)
        self.assertCountEqual(
            moves_p2, [PawnMove(1, 4), PawnMove(0, 3), PawnMove(0, 5)]
        )

    def test_win_detection_p1(self):
        state = GameState(p1_position=(1, 4), current_player=PLAYER_1)
        state.apply(PawnMove(0, 4))
        self.assertEqual(state.game_status, STATUS_P1_WON)
        self.assertEqual(state.end_reason, "goal")

    def test_win_detection_p2(self):
        state = GameState(p2_position=(7, 4), current_player=PLAYER_2)
        state.apply(PawnMove(8, 4))
        self.assertEqual(state.game_status, STATUS_P2_WON)
        self.assertEqual(state.end_reason, "goal")

    def test_turn_cap_draw(self):
        state = GameState(ply_count=MAX_PLIES - 1, current_player=PLAYER_1)
        state.apply(PawnMove(7, 4))
        self.assertEqual(state.ply_count, MAX_PLIES)
        self.assertEqual(state.game_status, STATUS_DRAW)
        self.assertEqual(state.end_reason, "turn_cap")

    def test_wall_count_decrements_and_exhaustion(self):
        state = GameState(p1_walls_left=1, current_player=PLAYER_1)
        w = WallMove(4, 4, H)
        self.assertTrue(is_legal_wall_move(state, w))
        state.apply(w)
        self.assertEqual(state.p1_walls_left, 0)
        self.assertEqual(state.current_player, PLAYER_2)

        # If P1 tries to place another wall when walls_left is 0
        state.current_player = PLAYER_1
        w2 = WallMove(2, 2, H)
        self.assertFalse(is_legal_wall_move(state, w2))


if __name__ == "__main__":
    unittest.main()
