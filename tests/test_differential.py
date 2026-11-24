"""Differential test: fast BFS vs slow reference on random positions (Section 20.6)."""

import unittest
import random
from collections import deque
from config import BOARD_SIZE
from game.board import is_valid_position, DIRECTIONS, wall_edges
from game.player import P1_START, P2_START, P1_GOAL_ROW, P2_GOAL_ROW
from game.move import WallMove, H, V
from algorithms.bfs import bfs_shortest_distance, bfs_shortest_path


def reference_bfs_distance(start, target_row, blocked_edges):
    """Slow, simple reference BFS implementation for differential testing."""
    if start[0] == target_row:
        return 0
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        curr, dist = queue.popleft()
        if curr[0] == target_row:
            return dist
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = curr[0] + dr, curr[1] + dc
            nxt = (nr, nc)
            if not (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE):
                continue
            edge = (curr, nxt) if curr < nxt else (nxt, curr)
            if edge in blocked_edges:
                continue
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, dist + 1))
    return -1


class TestDifferential(unittest.TestCase):
    def test_random_positions_fast_vs_reference(self):
        """Test 100 random board configurations comparing fast BFS to reference BFS."""
        rng = random.Random(366)

        for _ in range(100):
            # Generate random wall set (0 to 10 random non-overlapping walls)
            blocked_edges = set()
            placed_walls = set()

            for _ in range(12):
                r = rng.randint(0, 7)
                c = rng.randint(0, 7)
                o = rng.choice([H, V])
                w = WallMove(r, c, o)
                # Simple collision check for reference
                if w in placed_walls:
                    continue
                placed_walls.add(w)
                for edge in wall_edges(r, c, o):
                    blocked_edges.add(edge)

            # Random test starts
            start1 = (rng.randint(0, 8), rng.randint(0, 8))
            start2 = (rng.randint(0, 8), rng.randint(0, 8))

            # Test Distance
            d_fast_1 = bfs_shortest_distance(start1, P1_GOAL_ROW, blocked_edges)
            d_ref_1 = reference_bfs_distance(start1, P1_GOAL_ROW, blocked_edges)
            self.assertEqual(d_fast_1, d_ref_1)

            d_fast_2 = bfs_shortest_distance(start2, P2_GOAL_ROW, blocked_edges)
            d_ref_2 = reference_bfs_distance(start2, P2_GOAL_ROW, blocked_edges)
            self.assertEqual(d_fast_2, d_ref_2)

            # Test Path consistency
            path1 = bfs_shortest_path(start1, P1_GOAL_ROW, blocked_edges)
            if d_fast_1 == -1:
                self.assertIsNone(path1)
            else:
                self.assertIsNotNone(path1)
                self.assertEqual(len(path1) - 1, d_fast_1)
                self.assertEqual(path1[0], start1)
                self.assertEqual(path1[-1][0], P1_GOAL_ROW)


if __name__ == "__main__":
    unittest.main()
