"""Paired AI 3 vs AI 4 comparison on held-out opponent types (H4)."""

import argparse
import csv
import os
from random import Random

from agents.alphabeta_agent import AlphaBetaAgent
from agents.ga_agent import GAAgent
from agents.heldout_agents import AI1Aggressive, AI3PathOnly
from agents.random_agent import RandomAgent
from experiments.simulate import simulate_game
from experiments.stats import pair_scores, paired_permutation_test


def make_ai3() -> AlphaBetaAgent:
    return AlphaBetaAgent("AI3_Default", depth=2, rng=Random(366))


def make_ai4() -> GAAgent:
    return GAAgent("AI4_GA", depth=2, rng=Random(366))


def make_heldout(kind: str, seed: int):
    rng = Random(seed)
    if kind == "random":
        return RandomAgent("Random", rng=rng)
    if kind == "ai1_aggressive":
        return AI1Aggressive("HO1_Aggressive", rng=rng)
    if kind == "ai3_path_only":
        return AI3PathOnly("HO2_PathOnly", depth=2, rng=rng)
    raise ValueError(kind)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", type=int, default=25)
    parser.add_argument("--base-seed", type=int, default=910000)
    parser.add_argument("--output", default="results/heldout_comparison.csv")
    args = parser.parse_args()

    rows = []
    for opponent_kind in ("random", "ai1_aggressive", "ai3_path_only"):
        for pair_id in range(args.pairs):
            seed = args.base_seed + pair_id
            for ai4_first in (True, False):
                ai3 = make_ai3()
                ai4 = make_ai4()
                opponent = make_heldout(opponent_kind, seed * 3 + 11)

                if ai4_first:
                    agent_p1, agent_p2 = ai4, opponent
                    ai4_is_p1 = True
                else:
                    agent_p1, agent_p2 = opponent, ai4
                    ai4_is_p1 = False

                ai4_result = simulate_game(
                    agent_p1,
                    agent_p2,
                    seed=seed,
                    opening_mode="randomized",
                    pair_id=pair_id,
                )

                ai4_won = (
                    ai4_result.winner == "P1" if ai4_is_p1
                    else ai4_result.winner == "P2"
                )

                ai3_first = not ai4_first
                if ai3_first:
                    pass

                ai3 = make_ai3()
                opponent_again = make_heldout(opponent_kind, seed * 3 + 11)
                if ai4_first:
                    ai3_p1, ai3_p2 = ai3, opponent_again
                    ai3_is_p1 = True
                else:
                    ai3_p1, ai3_p2 = opponent_again, ai3
                    ai3_is_p1 = False

                ai3_result = simulate_game(
                    ai3_p1,
                    ai3_p2,
                    seed=seed,
                    opening_mode="randomized",
                    pair_id=pair_id,
                )
                ai3_won = (
                    ai3_result.winner == "P1" if ai3_is_p1
                    else ai3_result.winner == "P2"
                )

                ai4_score = 1.0 if ai4_won else 0.0
                ai3_score = 1.0 if ai3_won else 0.0
                rows.append({
                    "opponent": opponent_kind,
                    "pair_id": pair_id,
                    "seed": seed,
                    "ai4_first": ai4_first,
                    "ai4_score": ai4_score,
                    "ai3_score": ai3_score,
                    "ai4_winner": ai4_result.winner,
                    "ai3_winner": ai3_result.winner,
                })

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    for opponent_kind in ("random", "ai1_aggressive", "ai3_path_only"):
        opponent_rows = [row for row in rows if row["opponent"] == opponent_kind]
        ai4_pair_scores = []
        ai3_pair_scores = []
        for pair_id in range(args.pairs):
            pair_rows = [row for row in opponent_rows if row["pair_id"] == pair_id]
            ai4_pair_scores.append(sum(row["ai4_score"] for row in pair_rows) / len(pair_rows))
            ai3_pair_scores.append(sum(row["ai3_score"] for row in pair_rows) / len(pair_rows))

        differences = [
            ai4_score - ai3_score
            for ai4_score, ai3_score in zip(ai4_pair_scores, ai3_pair_scores)
        ]
        print(
            f"{opponent_kind}: AI4={sum(ai4_pair_scores)/len(ai4_pair_scores):.3f} "
            f"AI3={sum(ai3_pair_scores)/len(ai3_pair_scores):.3f} "
            f"p={paired_permutation_test(differences):.6f}"
        )


if __name__ == "__main__":
    main()
