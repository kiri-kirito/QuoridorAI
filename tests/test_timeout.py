"""Tests for iterative-deepening timeout: legal move returned, state unchanged (Section 6.6, 12, Appendix A.1)."""

import unittest
from random import Random
from game.state import GameState
from game.player import PLAYER_1
from algorithms.search import (
    choose_move_iterative_deepening,
    search_root,
    SearchStats,
    SearchTimeout,
)
from algorithms.move_generator import generate_all_legal_moves


class TestTimeout(unittest.TestCase):
    def test_timeout_returns_legal_move(self):
        """Even with an impossibly small timeout (e.g. 0.000001s), a legal move must be returned."""
        state = GameState()
        rng = Random(366)

        move, stats = choose_move_iterative_deepening(
            state=state,
            root_agent=PLAYER_1,
            use_alpha_beta=True,
            max_depth=5,
            time_limit=0.000001,  # immediate timeout
            rng=rng,
        )
        all_legal = generate_all_legal_moves(state)
        self.assertIn(move, all_legal)

    def test_forced_timeout_leaves_state_completely_unmodified(self):
        """Section 6.6 & 12:

        After a forced SearchTimeout, the complete state (positions, walls,
        wall counts, player, status, ply count, state hash) must be identical
        to before the search.
        """
        state = GameState()
        orig_key = state.state_key()
        orig_hash = hash(state)
        orig_ply = state.ply_count
        orig_blocked = set(state.blocked_edges)

        stats = SearchStats()
        rng = Random(366)

        # Force timeout during search_root
        with self.assertRaises(SearchTimeout):
            search_root(
                state=state,
                depth=4,
                root_agent=PLAYER_1,
                use_alpha_beta=True,
                stats=stats,
                rng=rng,
                deadline=-1.0,  # in the past -> immediate timeout deep in search
            )

        # State must be completely restored by try/finally blocks
        self.assertEqual(state.state_key(), orig_key)
        self.assertEqual(hash(state), orig_hash)
        self.assertEqual(state.ply_count, orig_ply)
        self.assertEqual(state.blocked_edges, orig_blocked)
        self.assertEqual(len(state._undo_stack), 0)


if __name__ == "__main__":
    unittest.main()
