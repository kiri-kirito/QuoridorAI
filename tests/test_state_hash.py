"""Tests for state hash changes and restore after apply/undo."""

import unittest
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2
from game.move import PawnMove, WallMove, H


class TestStateHash(unittest.TestCase):
    def test_hash_changes_on_player_move(self):
        s1 = GameState()
        h1 = hash(s1)

        s1.apply(PawnMove(7, 4))
        h2 = hash(s1)
        self.assertNotEqual(h1, h2)

        s1.undo()
        self.assertEqual(hash(s1), h1)

    def test_hash_differentiates_current_player(self):
        s1 = GameState(current_player=PLAYER_1)
        s2 = GameState(current_player=PLAYER_2)
        self.assertNotEqual(hash(s1), hash(s2))

    def test_hash_differentiates_wall_count(self):
        s1 = GameState(p1_walls_left=10)
        s2 = GameState(p1_walls_left=9)
        self.assertNotEqual(hash(s1), hash(s2))

    def test_hash_differentiates_walls_set(self):
        s1 = GameState()
        s2 = GameState(walls={WallMove(2, 2, H)})
        self.assertNotEqual(hash(s1), hash(s2))


if __name__ == "__main__":
    unittest.main()
