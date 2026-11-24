"""Headless AI vs AI simulator (Section 9.1, Appendix B.3).

No Pygame. Seeded. Supports:
- Random openings (first 2 plies per side / 4 plies total).
- Normal openings.
- Turn cap (200 plies) and repetition detection.
- Paired games with swapped starting player and pair_id tracking.
- Logging match metrics: wins, walls placed, effective walls, distances, etc.
"""

from typing import Union, NamedTuple
from random import Random
from config import MAX_PLIES, RANDOM_OPENING_PLIES
from game.state import (
    GameState,
    STATUS_ONGOING,
    STATUS_P1_WON,
    STATUS_P2_WON,
    STATUS_DRAW,
)
from game.player import PLAYER_1, PLAYER_2, goal_row
from game.move import PawnMove, WallMove
from game.rules import get_legal_pawn_moves
from game.game_engine import GameEngine
from agents.base_agent import Agent
from algorithms.bfs import bfs_shortest_distance


class GameResult(NamedTuple):
    winner: str             # "P1", "P2", or "draw"
    winner_agent: str       # Name of winning agent or "draw"
    end_reason: str         # "goal", "turn_cap", or "repetition"
    plies: int
    walls_placed_p1: int
    walls_placed_p2: int
    effective_walls_p1: int
    effective_walls_p2: int
    end_distance_p1: int
    end_distance_p2: int
    pair_id: int | None
    seed: int


def simulate_game(
    agent_p1: Agent,
    agent_p2: Agent,
    seed: int,
    opening_mode: str = "randomized",  # "randomized" or "normal"
    pair_id: int | None = None,
) -> GameResult:
    """Run one full deterministic headless game between two agents."""
    game_rng = Random(seed)

    # Seed the agents independently derived from game seed
    agent_p1.rng = Random(seed * 2 + 1)
    agent_p2.rng = Random(seed * 2 + 2)

    engine = GameEngine()

    walls_placed = {PLAYER_1: 0, PLAYER_2: 0}
    effective_walls = {PLAYER_1: 0, PLAYER_2: 0}

    # 1. Opening phase
    # Randomized openings: first 2 plies per side (4 plies total) are random legal pawn moves
    opening_plies = RANDOM_OPENING_PLIES if opening_mode == "randomized" else 0

    while not engine.state.is_terminal():
        current_p = engine.state.current_player
        active_agent = agent_p1 if current_p == PLAYER_1 else agent_p2
        opp_p = PLAYER_2 if current_p == PLAYER_1 else PLAYER_1

        if engine.state.ply_count < opening_plies:
            # Play a random legal pawn move
            pawns = get_legal_pawn_moves(engine.state)
            pawns.sort(key=lambda m: (m.row, m.col))
            move = game_rng.choice(pawns)
        else:
            move = active_agent.choose_move(engine.state)

        # Track wall effectiveness before applying
        if isinstance(move, WallMove):
            walls_placed[current_p] += 1
            ai_goal = goal_row(current_p)
            opp_goal = goal_row(opp_p)
            pos_ai = (
                engine.state.p1_position
                if current_p == PLAYER_1
                else engine.state.p2_position
            )
            pos_opp = (
                engine.state.p2_position
                if current_p == PLAYER_1
                else engine.state.p1_position
            )

            d_ai_before = bfs_shortest_distance(pos_ai, ai_goal, engine.state.blocked_edges)
            d_opp_before = bfs_shortest_distance(pos_opp, opp_goal, engine.state.blocked_edges)

            engine.state.apply(move)
            d_ai_after = bfs_shortest_distance(pos_ai, ai_goal, engine.state.blocked_edges)
            d_opp_after = bfs_shortest_distance(pos_opp, opp_goal, engine.state.blocked_edges)
            engine.state.undo(move)

            # Section 9.3: Effective wall if (D_opp_after - D_opp) - (D_AI_after - D_AI) >= 1
            eff_gain = (d_opp_after - d_opp_before) - (d_ai_after - d_ai_before)
            if eff_gain >= 1:
                effective_walls[current_p] += 1

        success = engine.make_move(move)
        if not success:
            raise RuntimeError(
                f"Agent {active_agent.name} attempted illegal move {move} at ply {engine.state.ply_count}"
            )

    # Outcome
    if engine.state.game_status == STATUS_P1_WON:
        winner = "P1"
        winner_agent = agent_p1.name
    elif engine.state.game_status == STATUS_P2_WON:
        winner = "P2"
        winner_agent = agent_p2.name
    else:
        winner = "draw"
        winner_agent = "draw"

    end_d_p1 = bfs_shortest_distance(
        engine.state.p1_position, goal_row(PLAYER_1), engine.state.blocked_edges
    )
    end_d_p2 = bfs_shortest_distance(
        engine.state.p2_position, goal_row(PLAYER_2), engine.state.blocked_edges
    )

    return GameResult(
        winner=winner,
        winner_agent=winner_agent,
        end_reason=engine.state.end_reason or "unknown",
        plies=engine.state.ply_count,
        walls_placed_p1=walls_placed[PLAYER_1],
        walls_placed_p2=walls_placed[PLAYER_2],
        effective_walls_p1=effective_walls[PLAYER_1],
        effective_walls_p2=effective_walls[PLAYER_2],
        end_distance_p1=end_d_p1,
        end_distance_p2=end_d_p2,
        pair_id=pair_id,
        seed=seed,
    )


def run_paired_match(
    agent_a_factory,
    agent_b_factory,
    num_pairs: int,
    base_seed: int = 366,
    opening_mode: str = "randomized",
) -> list[tuple[GameResult, GameResult]]:
    """Run paired match with swapped starting players sharing opening seed (Section 9.5)."""
    results: list[tuple[GameResult, GameResult]] = []

    for pair_idx in range(num_pairs):
        pair_seed = base_seed + pair_idx

        # Game 1: A is P1, B is P2
        agent_a = agent_a_factory()
        agent_b = agent_b_factory()
        res1 = simulate_game(
            agent_a, agent_b, seed=pair_seed, opening_mode=opening_mode, pair_id=pair_idx
        )

        # Game 2: B is P1, A is P2 (swapped starting player)
        agent_a2 = agent_a_factory()
        agent_b2 = agent_b_factory()
        res2 = simulate_game(
            agent_b2, agent_a2, seed=pair_seed, opening_mode=opening_mode, pair_id=pair_idx
        )

        results.append((res1, res2))

    return results
