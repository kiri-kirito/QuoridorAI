"""Candidate generator quality measurement (Section 6.4).

Compares candidate vs complete move generation on representative positions.
Usage: python -m experiments.candidate_quality
"""

import argparse
import csv
import os
from random import Random

from algorithms.evaluation import evaluate
from algorithms.move_generator import (
    generate_all_legal_moves,
    generate_candidate_moves,
)
from algorithms.search import INF
from game.move import WallMove


def score_move_complete(state, move, root_agent, weights=None) -> float:
    state.apply(move)
    try:
        if state.is_terminal():
            if state.game_status == "p1_won":
                return 1_000_000 if root_agent == 1 else -1_000_000
            if state.game_status == "p2_won":
                return 1_000_000 if root_agent == 2 else -1_000_000
            return 0.0

        maximizing = state.current_player == root_agent
        moves = generate_all_legal_moves(state)
        if not moves:
            return evaluate(state, root_agent, weights or [1.0, 1.0, 0.3, 0.3])

        values = []
        for child in moves:
            state.apply(child)
            try:
                values.append(evaluate(
                    state,
                    root_agent,
                    weights or [1.0, 1.0, 0.3, 0.3],
                ))
            finally:
                state.undo(child)
        return max(values) if maximizing else min(values)
    finally:
        state.undo(move)


def make_positions(count: int, seed: int) -> list:
    from game.state import GameState

    rng = Random(seed)
    positions = []
    for index in range(count):
        state = GameState()
        for _ in range(index % 20):
            if state.is_terminal():
                break
            pawn_moves = generate_all_legal_moves(state)
            pawn_moves = [move for move in pawn_moves if not isinstance(move, WallMove)]
            if pawn_moves:
                state.apply(rng.choice(pawn_moves))
        positions.append(state)
    return positions


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--positions", type=int, default=10)
    parser.add_argument("--seed", type=int, default=366)
    parser.add_argument("--output", default="results/candidate_quality.csv")
    args = parser.parse_args()

    rows = []
    for index, state in enumerate(make_positions(args.positions, args.seed)):
        root_agent = state.current_player
        complete_moves = generate_all_legal_moves(state)
        candidate_moves = generate_candidate_moves(state)
        candidate_keys = set(candidate_moves)

        complete_scored = [
            (score_move_complete(state, move, root_agent), move)
            for move in complete_moves
        ]
        if not complete_scored:
            continue
        best_complete_score = max(score for score, _ in complete_scored)
        best_complete_moves = [
            move for score, move in complete_scored
            if abs(score - best_complete_score) < 1e-9
        ]

        miss = not any(move in candidate_keys for move in best_complete_moves)
        rows.append({
            "position_id": index,
            "complete_moves": len(complete_moves),
            "candidate_moves": len(candidate_moves),
            "best_complete_score": best_complete_score,
            "missed_best_move": miss,
        })

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", newline="", encoding="utf-8") as csv_file:
        if rows:
            writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    miss_count = sum(bool(row["missed_best_move"]) for row in rows)
    miss_rate = miss_count / len(rows) if rows else 0.0
    print(f"Candidate quality: {miss_count}/{len(rows)} misses ({miss_rate:.2%})")


if __name__ == "__main__":
    main()
