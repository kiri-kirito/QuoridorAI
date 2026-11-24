"""Equal-budget random-search baseline for GA comparison (Section 8.6, Appendix A.7).

Usage: python -m genetic_algorithm.random_search --seed 366
"""

import json
import argparse
from random import Random
from config import GA_SELECTION_GAMES
from genetic_algorithm.population import Individual, repair_genes
from genetic_algorithm.fitness import evaluate_population_parallel
from genetic_algorithm.train import get_selection_seeds


def run_random_search(
    budget_evals: int = 480,
    seed: int = 366,
    depth: int = 2,
    output_path: str = "random_search_weights.json",
    workers: int = 1,
):
    rng = Random(seed)
    opponent_pool = ["ai1", "ai3_default"]
    sel_seeds = get_selection_seeds(GA_SELECTION_GAMES)

    print(f"--- Running Random-Search Baseline ({budget_evals} candidates, seed {seed}) ---")

    candidates = [
        Individual(repair_genes([rng.uniform(0.1, 10.0), rng.uniform(0.0, 10.0), rng.uniform(0.0, 10.0)]))
        for _ in range(budget_evals)
    ]

    results = evaluate_population_parallel(
        candidates,
        opponent_pool,
        sel_seeds,
        depth=depth,
        workers=workers,
    )
    result_list = [results[ind.ind_id] for ind in candidates]

    best_idx = max(range(len(candidates)), key=lambda i: result_list[i].rank_key)
    best_ind = candidates[best_idx]
    best_res = result_list[best_idx]

    print(f"Random Search Best: {best_ind.full_weights} | Win Rate: {best_res.win_score_rate:.2%}")

    data = {
        "weights": best_ind.full_weights,
        "fixed_w1": 1.0,
        "depth_plies": depth,
        "selection_result": {
            "win_score_rate": round(best_res.win_score_rate, 4),
            "path_adv": round(best_res.path_adv, 4),
            "games": best_res.total_games,
        },
        "ranking_rule": "lexicographic: win_points, then path_adv, then -ind_id",
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Saved random search result to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=366)
    parser.add_argument("--budget", type=int, default=480)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=str, default="random_search_weights.json")
    args = parser.parse_args()

    run_random_search(
        budget_evals=args.budget,
        seed=args.seed,
        depth=args.depth,
        output_path=args.output,
        workers=args.workers,
    )
