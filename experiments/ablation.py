"""Evaluation ablation: remove one default weight at a time."""

import argparse
import csv
import os
from random import Random

from agents.alphabeta_agent import AlphaBetaAgent
from experiments.simulate import simulate_game


VARIANTS = {
    "full": [1.0, 1.0, 0.3, 0.3],
    "w1_zero": [0.0, 1.0, 0.3, 0.3],
    "w2_zero": [1.0, 0.0, 0.3, 0.3],
    "w3_zero": [1.0, 1.0, 0.0, 0.3],
    "w4_zero": [1.0, 1.0, 0.3, 0.0],
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", type=int, default=25)
    parser.add_argument("--base-seed", type=int, default=900000)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--output", default="results/ablation.csv")
    args = parser.parse_args()

    rows = []
    for variant, weights in VARIANTS.items():
        for pair in range(args.pairs):
            seed = args.base_seed + pair
            scores = []
            for first_variant in (True, False):
                if first_variant:
                    p1 = AlphaBetaAgent("variant", depth=args.depth, weights=weights, rng=Random(seed * 2 + 1))
                    p2 = AlphaBetaAgent("baseline", depth=args.depth, rng=Random(seed * 2 + 2))
                    variant_player = "P1"
                else:
                    p1 = AlphaBetaAgent("baseline", depth=args.depth, rng=Random(seed * 2 + 3))
                    p2 = AlphaBetaAgent("variant", depth=args.depth, weights=weights, rng=Random(seed * 2 + 4))
                    variant_player = "P2"

                result = simulate_game(p1, p2, seed=seed, opening_mode="randomized", pair_id=pair)
                won = result.winner == variant_player
                score = 1.0 if won else 0.5 if result.winner == "draw" else 0.0
                scores.append(score)

            rows.append({
                "variant": variant,
                "pair_id": pair,
                "seed": seed,
                "pair_score_variant": sum(scores) / 2.0,
                "wins_variant": sum(score == 1.0 for score in scores),
                "draws_variant": sum(score == 0.5 for score in scores),
                "losses_variant": sum(score == 0.0 for score in scores),
            })

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
