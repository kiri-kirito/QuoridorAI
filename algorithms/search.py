"""Minimax search with optional Alpha-Beta pruning (Section 6, Appendix A.1).

- Depth is counted in PLIES.
- Maximizing is: (state.current_player == root_agent).
- Evaluation is always from root_agent's perspective.
- Try/finally around every apply/undo to guarantee state restoration on timeout or error.
- SearchTimeout exception propagates to iterative deepening root.
"""

import time
from typing import Union
from random import Random
from config import DEFAULT_WEIGHTS, WIN_SCORE
from game.state import GameState
from game.move import PawnMove, WallMove
from algorithms.move_generator import generate_candidate_moves
from algorithms.evaluation import evaluate, terminal_score

INF = 1e9


class SearchTimeout(Exception):
    """Raised when the search deadline has passed."""
    pass


class SearchStats:
    def __init__(self):
        self.nodes: int = 0

    def reset(self):
        self.nodes = 0


def search(
    state: GameState,
    depth: int,
    alpha: float,
    beta: float,
    root_agent: int,
    use_alpha_beta: bool,
    stats: SearchStats,
    deadline: float | None = None,
    weights: list[float] | tuple[float, ...] = DEFAULT_WEIGHTS,
) -> float:
    """Minimax recursive search node (Appendix A.1)."""
    stats.nodes += 1

    if deadline is not None and time.perf_counter() > deadline:
        raise SearchTimeout()

    if state.is_terminal():
        return terminal_score(state, root_agent, remaining_depth=depth)

    if depth == 0:
        return evaluate(state, root_agent, weights)

    maximizing = (state.current_player == root_agent)
    moves = generate_candidate_moves(state)

    if not moves:
        return evaluate(state, root_agent, weights)

    if maximizing:
        best = -INF
        for m in moves:
            state.apply(m)
            try:
                score = search(
                    state,
                    depth - 1,
                    alpha,
                    beta,
                    root_agent,
                    use_alpha_beta,
                    stats,
                    deadline,
                    weights,
                )
            finally:
                state.undo(m)

            best = max(best, score)
            alpha = max(alpha, best)
            if use_alpha_beta and alpha >= beta:
                break
        return best
    else:
        best = INF
        for m in moves:
            state.apply(m)
            try:
                score = search(
                    state,
                    depth - 1,
                    alpha,
                    beta,
                    root_agent,
                    use_alpha_beta,
                    stats,
                    deadline,
                    weights,
                )
            finally:
                state.undo(m)

            best = min(best, score)
            beta = min(beta, best)
            if use_alpha_beta and alpha >= beta:
                break
        return best


def search_root(
    state: GameState,
    depth: int,
    root_agent: int,
    use_alpha_beta: bool,
    stats: SearchStats,
    rng: Random,
    deadline: float | None = None,
    weights: list[float] | tuple[float, ...] = DEFAULT_WEIGHTS,
) -> tuple[Union[PawnMove, WallMove], float]:
    """Execute search at the root ply, returning (best_move, best_score)."""
    moves = generate_candidate_moves(state)
    if not moves:
        raise RuntimeError("No candidate moves at root!")

    best_score = -INF
    best_moves: list[Union[PawnMove, WallMove]] = []

    alpha = -INF
    beta = INF

    for m in moves:
        state.apply(m)
        try:
            score = search(
                state,
                depth - 1,
                alpha,
                beta,
                root_agent,
                use_alpha_beta,
                stats,
                deadline,
                weights,
            )
        finally:
            state.undo(m)

        if score > best_score + 1e-9:
            best_score = score
            best_moves = [m]
        elif abs(score - best_score) <= 1e-9:
            best_moves.append(m)

        alpha = max(alpha, best_score)

    chosen_move = rng.choice(best_moves)
    return chosen_move, best_score


def choose_move_iterative_deepening(
    state: GameState,
    root_agent: int,
    use_alpha_beta: bool,
    max_depth: int,
    time_limit: float | None = None,
    rng: Random | None = None,
    weights: list[float] | tuple[float, ...] = DEFAULT_WEIGHTS,
) -> tuple[Union[PawnMove, WallMove], SearchStats]:
    """Choose move using iterative deepening with optional timeout (Section 6.6)."""
    if rng is None:
        rng = Random(366)

    stats = SearchStats()
    deadline = time.perf_counter() + time_limit if time_limit is not None else None

    # Safe fallback: first legal move
    legal_candidates = generate_candidate_moves(state)
    best_move = legal_candidates[0]

    depth = 1
    while depth <= max_depth:
        try:
            move, _ = search_root(
                state=state,
                depth=depth,
                root_agent=root_agent,
                use_alpha_beta=use_alpha_beta,
                stats=stats,
                rng=rng,
                deadline=deadline,
                weights=weights,
            )
            best_move = move
        except SearchTimeout:
            # Discard partial iteration and break
            break

        depth += 1

    return best_move, stats
