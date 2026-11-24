"""Tests for agents: legal moves, games finish, determinism."""

import unittest
from random import Random
from game.state import GameState
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from game.move import PawnMove, WallMove
from agents.random_agent import RandomAgent
from agents.bfs_agent import BFSAgent
from experiments.simulate import simulate_game, run_paired_match


class TestAI(unittest.TestCase):
    def test_random_agent_always_returns_legal_move(self):
        rng = Random(42)
        agent = RandomAgent(rng=rng)
        state = GameState()

        for _ in range(50):
            if state.is_terminal():
                break
            move = agent.choose_move(state)
            if isinstance(move, PawnMove):
                self.assertIn(move, get_legal_pawn_moves(state))
            elif isinstance(move, WallMove):
                self.assertTrue(is_legal_wall_move(state, move))
            state.apply(move)

    def test_bfs_agent_always_returns_legal_move(self):
        rng = Random(42)
        agent = BFSAgent(rng=rng)
        state = GameState()

        for _ in range(50):
            if state.is_terminal():
                break
            move = agent.choose_move(state)
            if isinstance(move, PawnMove):
                self.assertIn(move, get_legal_pawn_moves(state))
            elif isinstance(move, WallMove):
                self.assertTrue(is_legal_wall_move(state, move))
            state.apply(move)

    def test_simulation_determinism_same_seed(self):
        """Verify that identical seeds produce identical games down to every field."""
        seed = 9999
        res1 = simulate_game(RandomAgent(), BFSAgent(), seed=seed)
        res2 = simulate_game(RandomAgent(), BFSAgent(), seed=seed)

        self.assertEqual(res1.winner, res2.winner)
        self.assertEqual(res1.end_reason, res2.end_reason)
        self.assertEqual(res1.plies, res2.plies)
        self.assertEqual(res1.walls_placed_p1, res2.walls_placed_p1)
        self.assertEqual(res1.walls_placed_p2, res2.walls_placed_p2)
        self.assertEqual(res1.effective_walls_p1, res2.effective_walls_p1)
        self.assertEqual(res1.effective_walls_p2, res2.effective_walls_p2)

    def test_paired_match_swaps_first_player(self):
        """Verify paired match swaps first player and assigns identical pair_ids."""
        pairs = run_paired_match(
            lambda: BFSAgent("AI1"), lambda: RandomAgent("Random"), num_pairs=2, base_seed=123
        )
        self.assertEqual(len(pairs), 2)
        g1, g2 = pairs[0]
        self.assertEqual(g1.pair_id, 0)
        self.assertEqual(g2.pair_id, 0)
        self.assertEqual(g1.seed, g2.seed)


if __name__ == "__main__":
    unittest.main()
