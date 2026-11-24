"""Tests for evaluation: sign rule, mirrored position, terminal and draw scores."""

import unittest
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_P1_WON,
    STATUS_P2_WON,
    STATUS_DRAW,
)
from game.player import PLAYER_1, PLAYER_2
from game.move import WallMove, H
from algorithms.evaluation import evaluate, terminal_score
from config import WIN_SCORE


class TestEvaluation(unittest.TestCase):
    def test_terminal_scores(self):
        s_p1_win = GameState(game_status=STATUS_P1_WON)
        # From P1's perspective: win
        self.assertEqual(terminal_score(s_p1_win, root_agent=PLAYER_1, remaining_depth=2), WIN_SCORE + 2)
        # From P2's perspective: loss
        self.assertEqual(terminal_score(s_p1_win, root_agent=PLAYER_2, remaining_depth=2), -(WIN_SCORE + 2))

        # Draw
        s_draw = GameState(game_status=STATUS_DRAW)
        self.assertEqual(terminal_score(s_draw, root_agent=PLAYER_1), 0.0)
        self.assertEqual(terminal_score(s_draw, root_agent=PLAYER_2), 0.0)

    def test_mirrored_position_symmetry(self):
        """Section 5.2: An agent playing as P1 and as P2 must use the same function with data swapped.

        Mirrored position must produce identical score from root_agent's perspective.
        """
        # Position A: P1 at (6, 4) [dist 6 to row 0], P2 at (2, 4) [dist 6 to row 8].
        # Walls left: P1 has 8, P2 has 9.
        s_a = GameState(
            p1_position=(6, 4),
            p2_position=(2, 4),
            p1_walls_left=8,
            p2_walls_left=9,
            current_player=PLAYER_1,
        )
        score_p1 = evaluate(s_a, root_agent=PLAYER_1)

        # Mirror Position B: P2 at (2, 4) [dist 6 to row 8], P1 at (6, 4) [dist 6 to row 0].
        # Swap wall counts: P2 has 8, P1 has 9.
        s_b = GameState(
            p1_position=(6, 4),
            p2_position=(2, 4),
            p1_walls_left=9,
            p2_walls_left=8,
            current_player=PLAYER_2,
        )
        score_p2 = evaluate(s_b, root_agent=PLAYER_2)

        self.assertAlmostEqual(score_p1, score_p2, places=6)

    def test_sign_rule_advantage(self):
        # When AI is closer to goal than opponent, score should be higher
        # P1 at (4, 4) (dist 4), P2 at (2, 4) (dist 6). Equal walls.
        s1 = GameState(p1_position=(4, 4), p2_position=(2, 4), current_player=PLAYER_1)
        score_closer = evaluate(s1, root_agent=PLAYER_1)

        # P1 at (7, 4) (dist 7), P2 at (2, 4) (dist 6).
        s2 = GameState(p1_position=(7, 4), p2_position=(2, 4), current_player=PLAYER_1)
        score_further = evaluate(s2, root_agent=PLAYER_1)

        self.assertGreater(score_closer, score_further)


if __name__ == "__main__":
    unittest.main()
