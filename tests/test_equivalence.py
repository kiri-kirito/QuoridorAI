"""Tests for AI 2 and AI 3 returning the exact same minimax score on 200+ positions (Section 6.7)."""

import unittest
from random import Random
from game.state import GameState
from game.player import PLAYER_1, PLAYER_2
from game.move import PawnMove, WallMove, H, V
from game.rules import get_legal_pawn_moves, is_legal_wall_move
from algorithms.search import search, SearchStats


def sample_game_positions(count: int = 205, seed: int = 366) -> list[GameState]:
    """Sample diverse positions from random self-play."""
    rng = Random(seed)
    positions: list[GameState] = []

    while len(positions) < count:
        state = GameState()
        # Play up to 40 plies
        for _ in range(40):
            if state.is_terminal():
                break

            pawns = get_legal_pawn_moves(state)
            walls_left = (
                state.p1_walls_left if state.current_player == PLAYER_1 else state.p2_walls_left
            )

            chosen = None
            if walls_left > 0 and rng.random() < 0.4:
                for _ in range(10):
                    r = rng.randint(0, 7)
                    c = rng.randint(0, 7)
                    o = rng.choice([H, V])
                    w = WallMove(r, c, o)
                    if is_legal_wall_move(state, w):
                        chosen = w
                        break

            if chosen is None and pawns:
                chosen = rng.choice(pawns)

            if chosen is None:
                break

            state.apply(chosen)
            # Store non-terminal clone
            if not state.is_terminal():
                positions.append(state.clone())
                if len(positions) >= count:
                    break

    return positions[:count]


class TestEquivalence(unittest.TestCase):
    def test_minimax_and_alphabeta_return_same_scores_200_positions(self):
        """AI 2 and AI 3 must return the identical minimax score on 200+ positions."""
        positions = sample_game_positions(205, seed=42)
        self.assertGreaterEqual(len(positions), 200)

        depth = 2
        INF = 1e9

        total_nodes_minimax = 0
        total_nodes_alphabeta = 0

        for idx, state in enumerate(positions):
            root_agent = state.current_player

            # Minimax without Alpha-Beta
            stats_mm = SearchStats()
            score_mm = search(
                state=state,
                depth=depth,
                alpha=-INF,
                beta=INF,
                root_agent=root_agent,
                use_alpha_beta=False,
                stats=stats_mm,
            )

            # Minimax with Alpha-Beta
            stats_ab = SearchStats()
            score_ab = search(
                state=state,
                depth=depth,
                alpha=-INF,
                beta=INF,
                root_agent=root_agent,
                use_alpha_beta=True,
                stats=stats_ab,
            )

            total_nodes_minimax += stats_mm.nodes
            total_nodes_alphabeta += stats_ab.nodes

            # Equivalence assertion on score
            self.assertAlmostEqual(
                score_mm,
                score_ab,
                places=6,
                msg=f"Position {idx} score mismatch: Minimax={score_mm}, AlphaBeta={score_ab}",
            )
            # Alpha-Beta should explore <= nodes than Minimax
            self.assertLessEqual(stats_ab.nodes, stats_mm.nodes)

        # Confirm substantial overall node reduction
        self.assertLess(total_nodes_alphabeta, total_nodes_minimax)


if __name__ == "__main__":
    unittest.main()
