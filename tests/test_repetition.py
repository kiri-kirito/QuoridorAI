"""Tests for threefold repetition draw rule."""

import unittest
from game.game_engine import GameEngine
from game.state import STATUS_ONGOING, STATUS_DRAW
from game.move import PawnMove, WallMove, H


class TestRepetition(unittest.TestCase):
    def test_threefold_repetition_triggers_draw(self):
        engine = GameEngine()

        # Both pawns shuffle back and forth
        # Ply 0: initial state (count = 1)
        # P1: (8,4)->(7,4)
        engine.make_move(PawnMove(7, 4))
        # P2: (0,4)->(1,4)
        engine.make_move(PawnMove(1, 4))
        # P1: (7,4)->(8,4)
        engine.make_move(PawnMove(8, 4))
        # P2: (1,4)->(0,4) -> Back to initial state (count = 2)
        engine.make_move(PawnMove(0, 4))
        self.assertEqual(engine.state.game_status, STATUS_ONGOING)

        # Shuffle second time
        # P1: (8,4)->(7,4)
        engine.make_move(PawnMove(7, 4))
        # P2: (0,4)->(1,4)
        engine.make_move(PawnMove(1, 4))
        # P1: (7,4)->(8,4)
        engine.make_move(PawnMove(8, 4))
        # P2: (1,4)->(0,4) -> Back to initial state 3rd time (count = 3) -> DRAW!
        engine.make_move(PawnMove(0, 4))

        self.assertEqual(engine.state.game_status, STATUS_DRAW)
        self.assertEqual(engine.state.end_reason, "repetition")

    def test_wall_placement_resets_repetition_counter(self):
        engine = GameEngine()

        # Shuffle once
        engine.make_move(PawnMove(7, 4))
        engine.make_move(PawnMove(1, 4))
        engine.make_move(PawnMove(8, 4))
        engine.make_move(PawnMove(0, 4))  # count = 2 for initial state

        # Now P1 places a wall
        engine.make_move(WallMove(4, 4, H))
        # Wall was placed! Board permanently altered, repetition counts cleared
        self.assertEqual(len(engine.state_history_counts), 1)  # only current state with wall
        self.assertEqual(engine.state.game_status, STATUS_ONGOING)


if __name__ == "__main__":
    unittest.main()
