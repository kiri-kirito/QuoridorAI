"""Smoke test: confirms the test framework and project imports work."""

import unittest


class TestSmoke(unittest.TestCase):
    """Phase 0 — verify project scaffold is importable and tests run."""

    def test_config_imports(self):
        """config.py can be imported and has expected constants."""
        import config
        self.assertEqual(config.BOARD_SIZE, 9)
        self.assertEqual(config.WALLS_PER_PLAYER, 10)
        self.assertEqual(config.MAX_PLIES, 200)
        self.assertEqual(config.WIN_SCORE, 1_000_000)
        self.assertEqual(config.MASTER_SEED, 366)

    def test_packages_importable(self):
        """All packages can be imported."""
        import game
        import algorithms
        import agents
        import genetic_algorithm
        import experiments
        import tools

    def test_seed_ranges_disjoint(self):
        """Training, selection and held-out seed bases are well separated."""
        import config
        self.assertLess(config.TRAIN_SEED_BASE, config.SELECTION_SEED_BASE)
        self.assertLess(config.SELECTION_SEED_BASE, config.HELDOUT_SEED_BASE)


if __name__ == "__main__":
    unittest.main()
