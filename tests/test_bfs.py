"""Tests for BFS shortest path, walls and unreachable goals."""

import unittest
from game.state import GameState
from game.player import P1_START, P2_START, P1_GOAL_ROW, P2_GOAL_ROW, PLAYER_1, PLAYER_2
from game.move import WallMove, H, V
from algorithms.bfs import (
    bfs_shortest_distance,
    bfs_shortest_path,
    bfs_has_path,
    is_wall_legal_fast,
)


class TestBFS(unittest.TestCase):
    def test_empty_board_shortest_distance(self):
        # Empty board: P1 at (8, 4), goal row 0 -> distance = 8
        d1 = bfs_shortest_distance(P1_START, P1_GOAL_ROW, set())
        self.assertEqual(d1, 8)

        # P2 at (0, 4), goal row 8 -> distance = 8
        d2 = bfs_shortest_distance(P2_START, P2_GOAL_ROW, set())
        self.assertEqual(d2, 8)

    def test_empty_board_shortest_path(self):
        # Deterministic straight path up for P1: (8, 4), (7, 4), ..., (0, 4)
        path = bfs_shortest_path(P1_START, P1_GOAL_ROW, set())
        self.assertIsNotNone(path)
        self.assertEqual(len(path), 9)  # 8 steps = 9 vertices
        self.assertEqual(path[0], P1_START)
        self.assertEqual(path[-1][0], P1_GOAL_ROW)
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)

    def test_shortest_path_around_wall(self):
        # Place H wall at (7, 3) blocking (7,3)<->(8,3) and (7,4)<->(8,4).
        # P1 at (8, 4) cannot move straight up to (7, 4).
        # P1 can move right to (8, 5) and then up:
        # (8,4) -> (8,5) -> (7,5) -> ... -> (0,5): 9 steps total (1 step right, 8 steps up).
        state = GameState(walls={WallMove(7, 3, H)})
        d = bfs_shortest_distance(P1_START, P1_GOAL_ROW, state.blocked_edges)
        self.assertEqual(d, 9)

        path = bfs_shortest_path(P1_START, P1_GOAL_ROW, state.blocked_edges)
        self.assertIsNotNone(path)
        self.assertEqual(len(path), 10)  # 9 steps = 10 cells

    def test_unreachable_goal(self):
        # Completely surround (0, 0)
        from game.board import wall_edges
        blocked = set(wall_edges(0, 0, H)).union(wall_edges(0, 0, V))

        has_path = bfs_has_path((0, 0), 8, blocked)
        self.assertFalse(has_path)
        dist = bfs_shortest_distance((0, 0), 8, blocked)
        self.assertEqual(dist, -1)
        path = bfs_shortest_path((0, 0), 8, blocked)
        self.assertIsNone(path)


if __name__ == "__main__":
    unittest.main()
