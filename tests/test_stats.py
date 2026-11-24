"""Tests for statistical helpers: paired permutation test, Wilson interval, bootstrap."""

import unittest
import math
from experiments.stats import (
    wilson_interval,
    bootstrap_ci,
    paired_permutation_test,
    pair_scores,
)
from experiments.compare import summarize_matchup


class TestStats(unittest.TestCase):
    """Phase 7 — statistics tests."""
    def test_wilson_interval(self):
        low, high = wilson_interval(50, 100)
        self.assertAlmostEqual(low, 0.4038, places=3)
        self.assertAlmostEqual(high, 0.5962, places=3)

    def test_bootstrap_is_seeded_and_valid(self):
        scores = [1.0] * 50 + [0.0] * 50
        first = bootstrap_ci(scores, reps=1000, seed=366)
        second = bootstrap_ci(scores, reps=1000, seed=366)
        self.assertEqual(first, second)
        self.assertLessEqual(first[0], first[1])

    def test_paired_permutation_all_positive_is_small(self):
        p = paired_permutation_test([0.5] * 10)
        self.assertLess(p, 0.01)

    def test_paired_permutation_symmetric_is_not_significant(self):
        p = paired_permutation_test([0.5, -0.5] * 10)
        self.assertGreater(p, 0.5)

    def test_pair_scores_account_for_swapped_starting_player(self):
        rows = [
            {"pair_id": 0, "first_player": 1, "winner": "P1"},
            {"pair_id": 0, "first_player": 2, "winner": "P2"},
            {"pair_id": 1, "first_player": 1, "winner": "P2"},
            {"pair_id": 1, "first_player": 2, "winner": "P1"},
        ]
        scores = pair_scores(rows)
        self.assertEqual(scores, [1.0, 0.0])

    def test_paired_summary_uses_agent_perspective(self):
        rows = [
            {"first_player": "1", "winner": "P1"},
            {"first_player": "2", "winner": "P2"},
            {"first_player": "1", "winner": "P2"},
            {"first_player": "2", "winner": "P1"},
        ]
        summary = summarize_matchup(rows, "ai4_ai3")
        self.assertEqual(summary["wins"], 2)
        self.assertEqual(summary["losses"], 2)

    def test_independent_summary_uses_named_first_agent_perspective(self):
        rows = [
            {"first_player": "1", "winner": "P1"},
            {"first_player": "2", "winner": "P2"},
            {"first_player": "1", "winner": "P2"},
            {"first_player": "2", "winner": "P1"},
        ]
        summary = summarize_matchup(rows, "ai1_random")
        self.assertEqual(summary["wins"], 2)
        self.assertEqual(summary["losses"], 2)


if __name__ == "__main__":
    unittest.main()
