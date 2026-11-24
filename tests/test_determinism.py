"""Tests for determinism: same seed gives identical results twice (Section 20.1, 12)."""

import unittest
from random import Random
from genetic_algorithm.population import Individual
from genetic_algorithm.fitness import evaluate_individual


class TestDeterminism(unittest.TestCase):
    def test_ga_evaluation_deterministic(self):
        """Evaluating the same individual on the same seeds must return identical results."""
        ind = Individual([1.5, 0.4, 0.2], ind_id=42)
        opponent_pool = ["ai1", "ai3_default"]
        seeds = [10001, 10002, 10003, 10004]

        res1 = evaluate_individual(ind, opponent_pool, seeds, depth=2)
        res2 = evaluate_individual(ind, opponent_pool, seeds, depth=2)

        self.assertEqual(res1.win_points, res2.win_points)
        self.assertEqual(res1.wins, res2.wins)
        self.assertEqual(res1.draws, res2.draws)
        self.assertEqual(res1.losses, res2.losses)
        self.assertAlmostEqual(res1.win_score_rate, res2.win_score_rate, places=6)
        self.assertAlmostEqual(res1.path_adv, res2.path_adv, places=6)
        self.assertEqual(res1.rank_key, res2.rank_key)


if __name__ == "__main__":
    unittest.main()
