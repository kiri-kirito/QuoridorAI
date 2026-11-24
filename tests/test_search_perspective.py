"""Tests for MAX/MIN following root_agent and current_player (Section 5.6)."""

import unittest
from random import Random
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2
from algorithms.search import search, SearchStats

INF = 1e9


class TestSearchPerspective(unittest.TestCase):
    def test_search_perspective_p1_vs_p2(self):
        """When it's root_agent's turn, it maximizes. When opponent's turn, it minimizes."""
        # Initial board, P1 to move.
        s = GameState(current_player=PLAYER_1)
        stats = SearchStats()

        # From P1's perspective: P1 is current_player -> maximizing.
        # P1 can move forward towards row 0, improving P1's position.
        score_p1 = search(
            s,
            depth=1,
            alpha=-INF,
            beta=INF,
            root_agent=PLAYER_1,
            use_alpha_beta=True,
            stats=stats,
        )

        # From P2's perspective: P1 is current_player -> minimizing.
        # Since P1 moves forward towards row 0, it reduces P1's distance,
        # which makes P2's evaluation worse (negative).
        stats.reset()
        score_p2 = search(
            s,
            depth=1,
            alpha=-INF,
            beta=INF,
            root_agent=PLAYER_2,
            use_alpha_beta=True,
            stats=stats,
        )

        # Therefore, score_p1 > 0 and score_p2 < 0
        self.assertGreater(score_p1, 0)
        self.assertLess(score_p2, 0)


if __name__ == "__main__":
    unittest.main()
