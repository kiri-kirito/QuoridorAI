"""Tests for GA: weight constraints, ranking, seed separation, opponent roles (Section 8.2, 8.3, 12)."""

import unittest
import os
import tempfile
from random import Random
from genetic_algorithm.population import Individual, repair_genes
from genetic_algorithm.fitness import EvaluationResult
from genetic_algorithm import train as train_module
from genetic_algorithm.train import (
    get_seeds_for_generation,
    get_refine_seeds_for_generation,
    get_selection_seeds,
    get_heldout_seeds,
    load_checkpoint,
    save_checkpoint,
)
from config import (
    TRAIN_SEED_BASE,
    SELECTION_SEED_BASE,
    HELDOUT_SEED_BASE,
    GA_FIXED_W1,
    GA_MIN_W2,
)


class TestGA(unittest.TestCase):
    def test_weight_constraints_and_repair(self):
        """w1 is always fixed at 1.0, w2 >= 0.1, clamped to [0, 10]."""
        # Test degenerate w2 < 0.1
        ind = Individual([0.01, 15.0, -2.0])
        self.assertEqual(ind.full_weights[0], GA_FIXED_W1)
        self.assertGreaterEqual(ind.genes[0], GA_MIN_W2)
        self.assertLessEqual(ind.genes[1], 10.0)
        self.assertGreaterEqual(ind.genes[2], 0.0)
        self.assertEqual(ind.full_weights, [1.0, 0.1, 10.0, 0.0])

    def test_lexicographic_ranking(self):
        """win_points strictly dominates path_adv; path_adv breaks ties; ind_id breaks further ties."""
        # Candidate A: 10 wins (win_points = 20), path_adv = -0.5, id = 1
        r_a = EvaluationResult(
            ind_id=1,
            win_points=20,
            wins=10,
            draws=0,
            losses=6,
            total_games=16,
            win_score_rate=0.625,
            path_adv=-0.5,
            game_details=[],
        )

        # Candidate B: 9 wins, 1 draw (win_points = 19), path_adv = +0.9 (huge advantage), id = 2
        r_b = EvaluationResult(
            ind_id=2,
            win_points=19,
            wins=9,
            draws=1,
            losses=6,
            total_games=16,
            win_score_rate=0.59375,
            path_adv=0.9,
            game_details=[],
        )

        # Candidate A must strictly outrank Candidate B despite B having much higher path_adv
        self.assertGreater(r_a.rank_key, r_b.rank_key)

        # Candidate C: Same win_points as A (20), but higher path_adv (0.2)
        r_c = EvaluationResult(
            ind_id=3,
            win_points=20,
            wins=10,
            draws=0,
            losses=6,
            total_games=16,
            win_score_rate=0.625,
            path_adv=0.2,
            game_details=[],
        )
        self.assertGreater(r_c.rank_key, r_a.rank_key)

        # Candidate D: Identical win_points and path_adv, but lower ind_id
        r_d = EvaluationResult(
            ind_id=0,
            win_points=20,
            wins=10,
            draws=0,
            losses=6,
            total_games=16,
            win_score_rate=0.625,
            path_adv=-0.5,
            game_details=[],
        )
        # r_d has id=0, r_a has id=1 -> -0 > -1 -> r_d outranks r_a
        self.assertGreater(r_d.rank_key, r_a.rank_key)

    def test_seed_ranges_strictly_disjoint(self):
        """Verify training seeds, refinement seeds, selection seeds, and held-out seeds never intersect."""
        all_train_seeds = set()
        for g in range(30):
            t_seeds = get_seeds_for_generation(366, g, count=20)
            r_seeds = get_refine_seeds_for_generation(366, g, count=32)
            # Training and refinement in same generation must not overlap
            self.assertEqual(len(set(t_seeds).intersection(set(r_seeds))), 0)
            all_train_seeds.update(t_seeds)
            all_train_seeds.update(r_seeds)

        selection_seeds = set(get_selection_seeds(100))
        heldout_seeds = set(get_heldout_seeds(100))

        # Check disjointness across all sets
        self.assertEqual(len(all_train_seeds.intersection(selection_seeds)), 0)
        self.assertEqual(len(all_train_seeds.intersection(heldout_seeds)), 0)
        self.assertEqual(len(selection_seeds.intersection(heldout_seeds)), 0)

    def test_checkpoint_resumes_with_next_generation_population(self):
        population = [Individual([1.0, 2.0, 3.0], ind_id=20)]
        next_population = [Individual([1.5, 2.5, 3.5], ind_id=21)]
        result = EvaluationResult(
            ind_id=20,
            win_points=10,
            wins=5,
            draws=0,
            losses=0,
            total_games=5,
            win_score_rate=1.0,
            path_adv=0.2,
            game_details=[],
        )
        rng_state = Random(42).getstate()
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_dir = train_module.CHECKPOINT_DIR
            train_module.CHECKPOINT_DIR = temp_dir
            try:
                save_checkpoint(
                    "resume-test",
                    7,
                    next_population,
                    population,
                    population[0],
                    result,
                    rng_state,
                    next_generation=8,
                    phase="training",
                    generations_without_improvement=2,
                    previous_best_key=result.rank_key,
                )
                checkpoint = load_checkpoint("resume-test")
            finally:
                train_module.CHECKPOINT_DIR = previous_dir

        self.assertEqual(checkpoint["version"], 2)
        self.assertEqual(checkpoint["generation"], 7)
        self.assertEqual(checkpoint["next_generation"], 8)
        self.assertEqual(checkpoint["phase"], "training")
        self.assertEqual(checkpoint["population"][0].ind_id, 21)
        self.assertEqual(checkpoint["population"][0].genes, [1.5, 2.5, 3.5])
        self.assertEqual(checkpoint["rng_state"], rng_state)
        self.assertEqual(checkpoint["generations_without_improvement"], 2)


if __name__ == "__main__":
    unittest.main()
