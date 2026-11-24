"""Tests for state serialization: state to text and back gives identical state and hash."""

import unittest
from game.state import GameState, STATUS_ONGOING
from game.player import PLAYER_2
from game.move import WallMove, H, V
from tools.serialize import state_to_text, text_to_state


class TestSerialization(unittest.TestCase):
    def test_default_state_roundtrip(self):
        s1 = GameState()
        text = state_to_text(s1)
        s2 = text_to_state(text)

        self.assertEqual(s1.state_key(), s2.state_key())
        self.assertEqual(hash(s1), hash(s2))
        self.assertEqual(s1.ply_count, s2.ply_count)
        self.assertEqual(s1.end_reason, s2.end_reason)

    def test_custom_state_with_walls_roundtrip(self):
        walls = {WallMove(1, 2, H), WallMove(5, 6, V)}
        s1 = GameState(
            p1_position=(5, 3),
            p2_position=(2, 4),
            walls=walls,
            p1_walls_left=7,
            p2_walls_left=8,
            current_player=PLAYER_2,
            game_status=STATUS_ONGOING,
            ply_count=15,
            end_reason=None,
        )

        text = state_to_text(s1)
        s2 = text_to_state(text)

        self.assertEqual(s1.state_key(), s2.state_key())
        self.assertEqual(hash(s1), hash(s2))
        self.assertEqual(s1.ply_count, s2.ply_count)
        self.assertEqual(s1.walls, s2.walls)
        self.assertEqual(s1.blocked_edges, s2.blocked_edges)


if __name__ == "__main__":
    unittest.main()
