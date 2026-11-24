"""GA training loop with checkpoints and --resume support (Section 8, Appendix A.3)."""

import os
import sys
import json
import argparse
import csv
from random import Random
from config import (
    TRAIN_SEED_BASE,
    SELECTION_SEED_BASE,
    HELDOUT_SEED_BASE,
    GA_GAMES_PER_INDIVIDUAL,
    GA_REFINE_TOP,
    GA_REFINE_EXTRA_GAMES,
    GA_SELECTION_GAMES,
)
from genetic_algorithm.population import Individual, initialize_population, reset_ind_counter
from genetic_algorithm.fitness import evaluate_individual, combine_results, EvaluationResult
from genetic_algorithm.fitness import evaluate_population_parallel
from genetic_algorithm.selection import tournament_select
from genetic_algorithm.crossover import blend_crossover
from genetic_algorithm.mutation import mutate_individual

CHECKPOINT_DIR = "checkpoints"


def get_seeds_for_generation(base_seed: int, gen: int, count: int = 16) -> list[int]:
    """Disjoint deterministic training seed generator per generation."""
    offset = gen * 1000 + 100
    return [TRAIN_SEED_BASE + base_seed + offset + i for i in range(count)]


def get_refine_seeds_for_generation(base_seed: int, gen: int, count: int = 32) -> list[int]:
    """Disjoint deterministic refinement seeds per generation."""
    offset = gen * 1000 + 500
    return [TRAIN_SEED_BASE + base_seed + offset + i for i in range(count)]


def get_selection_seeds(count: int = GA_SELECTION_GAMES) -> list[int]:
    return [SELECTION_SEED_BASE + i for i in range(count)]


def get_heldout_seeds(count: int = 50) -> list[int]:
    return [HELDOUT_SEED_BASE + i for i in range(count)]


def save_checkpoint(
    run_id: str,
    gen: int,
    population: list[Individual],
    hall_of_fame: list[Individual],
    best_ind: Individual,
    best_result: EvaluationResult,
    rng_state: tuple,
    next_generation: int,
    phase: str,
    generations_without_improvement: int,
    previous_best_key: tuple[int, float, int] | None,
):
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)
    ckpt_path = os.path.join(CHECKPOINT_DIR, f"checkpoint_{run_id}.json")
    data = {
        "version": 2,
        "run_id": run_id,
        "generation": gen,
        "next_generation": next_generation,
        "phase": phase,
        "population": [{"id": ind.ind_id, "genes": ind.genes} for ind in population],
        "hall_of_fame": [{"id": ind.ind_id, "genes": ind.genes} for ind in hall_of_fame],
        "best_ind": {"id": best_ind.ind_id, "genes": best_ind.genes},
        "best_result": {
            "win_points": best_result.win_points,
            "win_score_rate": best_result.win_score_rate,
            "path_adv": best_result.path_adv,
        },
        "rng_state": rng_state,
        "generations_without_improvement": generations_without_improvement,
        "previous_best_key": previous_best_key,
    }
    with open(ckpt_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_checkpoint(run_id: str):
    ckpt_path = os.path.join(CHECKPOINT_DIR, f"checkpoint_{run_id}.json")
    if not os.path.exists(ckpt_path):
        return None
    with open(ckpt_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    pop = [Individual(item["genes"], ind_id=item["id"]) for item in data["population"]]
    hof = [Individual(item["genes"], ind_id=item["id"]) for item in data["hall_of_fame"]]
    rng_state = data.get("rng_state")
    if rng_state is not None:
        rng_state = (rng_state[0], tuple(rng_state[1]), rng_state[2])
    return {
        "version": data.get("version", 1),
        "generation": data["generation"],
        "next_generation": data.get("next_generation"),
        "phase": data.get("phase", "legacy"),
        "population": pop,
        "hall_of_fame": hof,
        "rng_state": rng_state,
        "generations_without_improvement": data.get(
            "generations_without_improvement", 0
        ),
        "previous_best_key": (
            tuple(data["previous_best_key"])
            if data.get("previous_best_key") is not None
            else None
        ),
    }


def write_generation_log(path: str, row: list) -> None:
    """Replace a generation's row so replaying a legacy checkpoint does not duplicate it."""
    header = [
        "generation", "best_ind_id", "win_points", "wins", "draws",
        "losses", "games", "win_score_rate", "path_adv",
        "w1", "w2", "w3", "w4",
    ]
    rows = []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as log_file:
            reader = csv.reader(log_file)
            existing_header = next(reader, None)
            if existing_header == header:
                rows = [existing for existing in reader if existing and existing[0] != str(row[0])]

    with open(path, "w", newline="", encoding="utf-8") as log_file:
        writer = csv.writer(log_file)
        writer.writerow(header)
        rows.append(row)
        rows.sort(key=lambda existing: int(existing[0]))
        writer.writerows(rows)


def train_ga(
    pop_size: int = 24,
    generations: int = 20,
    seed: int = 366,
    run_id: str = "r1",
    resume: bool = False,
    depth: int = 2,
    weights_output: str = "weights.json",
    workers: int = 1,
):
    rng = Random(seed)
    opponent_pool = ["ai1", "ai3_default"]

    start_gen = 0
    hall_of_fame: list[Individual] = []
    generations_without_improvement = 0
    previous_best_key = None
    os.makedirs("results", exist_ok=True)
    generation_log_path = os.path.join("results", f"ga_generation_log_{run_id}.csv")

    if resume:
        ckpt = load_checkpoint(run_id)
        if ckpt:
            population = ckpt["population"]
            hall_of_fame = ckpt["hall_of_fame"]
            rng_state = ckpt["rng_state"]
            if ckpt["version"] >= 2:
                start_gen = ckpt["next_generation"]
                if ckpt["phase"] == "final_selection":
                    start_gen = generations
            else:
                # Legacy checkpoints were saved before reproduction. Replay that
                # generation to reconstruct its next population deterministically.
                start_gen = ckpt["generation"]
            generations_without_improvement = ckpt["generations_without_improvement"]
            previous_best_key = ckpt["previous_best_key"]
            if rng_state is not None:
                rng.setstate(rng_state)
            max_id = max(
                [ind.ind_id for ind in population + hall_of_fame],
                default=0,
            )
            reset_ind_counter(max_id)
            print(f"Resumed from generation {start_gen} (run_id: {run_id})")
        else:
            print(f"No checkpoint found for {run_id}, starting fresh.")
            reset_ind_counter()
            population = initialize_population(pop_size, rng)
    else:
        reset_ind_counter()
        population = initialize_population(pop_size, rng)

    print(f"--- Starting GA Training (Pop: {pop_size}, Gens: {generations}, Run: {run_id}) ---")

    for gen in range(start_gen, generations):
        train_seeds = get_seeds_for_generation(seed, gen, GA_GAMES_PER_INDIVIDUAL)
        refine_seeds = get_refine_seeds_for_generation(seed, gen, GA_REFINE_EXTRA_GAMES)

        # Stage 1: Evaluate entire population (16 games each)
        pop_results: dict[int, EvaluationResult] = {}
        pop_results = evaluate_population_parallel(
            population, opponent_pool, train_seeds, depth=depth, workers=workers
        )

        # Stage 3: Refine top 6 individuals with 32 extra games
        sorted_by_rank = sorted(
            population, key=lambda ind: pop_results[ind.ind_id].rank_key, reverse=True
        )
        top_6 = sorted_by_rank[:GA_REFINE_TOP]
        refined_results: dict[int, EvaluationResult] = {}
        top_ref_results = evaluate_population_parallel(
            top_6, opponent_pool, refine_seeds, depth=depth, workers=workers
        )
        for ind in top_6:
            refined_results[ind.ind_id] = combine_results(
                pop_results[ind.ind_id],
                top_ref_results[ind.ind_id],
            )

        # Select top 2 elites based on 48-game refined ranking
        top_6_refined_sorted = sorted(
            top_6, key=lambda ind: refined_results[ind.ind_id].rank_key, reverse=True
        )
        elites = [top_6_refined_sorted[0].copy(), top_6_refined_sorted[1].copy()]
        gen_best = top_6_refined_sorted[0]
        gen_best_res = refined_results[gen_best.ind_id]

        if not any(ind.genes == gen_best.genes for ind in hall_of_fame):
            hall_of_fame.append(gen_best.copy())

        gen_key = gen_best_res.rank_key
        if previous_best_key is None or gen_key > previous_best_key:
            generations_without_improvement = 0
        else:
            generations_without_improvement += 1
        previous_best_key = gen_key if previous_best_key is None else max(previous_best_key, gen_key)

        write_generation_log(
            generation_log_path,
            [
                gen, gen_best.ind_id, gen_best_res.win_points, gen_best_res.wins,
                gen_best_res.draws, gen_best_res.losses, gen_best_res.total_games,
                round(gen_best_res.win_score_rate, 6),
                round(gen_best_res.path_adv, 6),
                *[round(w, 6) for w in gen_best.full_weights],
            ],
        )

        print(
            f"Gen {gen:02d} Complete | Best ID: {gen_best.ind_id} | "
            f"Win Rate (48g): {gen_best_res.win_score_rate:.2%} | "
            f"Path Adv: {gen_best_res.path_adv:+.2f} | "
            f"Weights: {[round(w, 2) for w in gen_best.full_weights]}"
        )

        stop_training = gen == generations - 1 or generations_without_improvement >= 5
        if stop_training:
            save_checkpoint(
                run_id,
                gen,
                population,
                hall_of_fame,
                gen_best,
                gen_best_res,
                rng.getstate(),
                next_generation=gen + 1,
                phase="final_selection",
                generations_without_improvement=generations_without_improvement,
                previous_best_key=previous_best_key,
            )
            if generations_without_improvement >= 5:
                print(f"Early stop: no improvement for 5 generations.")
            break

        # Stage 2: Parent tournament selection uses the 16-game results
        children: list[Individual] = []
        needed_children = pop_size - len(elites)
        while len(children) < needed_children:
            p1 = tournament_select(population, pop_results, tournament_size=3, rng=rng)
            p2 = tournament_select(population, pop_results, tournament_size=3, rng=rng)
            c1, c2 = blend_crossover(p1, p2, alpha=0.5, rng=rng)
            c1 = mutate_individual(c1, mutation_rate=0.15, rng=rng)
            children.append(c1)
            if len(children) < needed_children:
                c2 = mutate_individual(c2, mutation_rate=0.15, rng=rng)
                children.append(c2)

        population = elites + children
        save_checkpoint(
            run_id,
            gen,
            population,
            hall_of_fame,
            gen_best,
            gen_best_res,
            rng.getstate(),
            next_generation=gen + 1,
            phase="training",
            generations_without_improvement=generations_without_improvement,
            previous_best_key=previous_best_key,
        )

    # Stage 4: Final Selection on fixed SELECTION_SEEDS (48 games each)
    print("\n--- Final Selection on Held-Out Selection Seeds ---")
    unique_candidates: dict[tuple, Individual] = {}
    for ind in hall_of_fame + population:
        key = tuple(round(x, 4) for x in ind.genes)
        if key not in unique_candidates:
            unique_candidates[key] = ind

    cand_list = list(unique_candidates.values())
    sel_seeds = get_selection_seeds(GA_SELECTION_GAMES)
    sel_results = [
        evaluate_individual(ind, opponent_pool, sel_seeds, depth=depth)
        for ind in cand_list
    ]

    best_idx = max(range(len(cand_list)), key=lambda i: sel_results[i].rank_key)
    overall_best = cand_list[best_idx]
    overall_best_res = sel_results[best_idx]

    print(
        f"OVERALL BEST: ID {overall_best.ind_id} | "
        f"Win Rate: {overall_best_res.win_score_rate:.2%} | "
        f"Weights: {overall_best.full_weights}"
    )

    heldout_seeds = get_heldout_seeds(50)
    benchmark_report = {}
    for opponent in ["ai1", "ai3_default"]:
        report = evaluate_individual(
            overall_best,
            [opponent],
            heldout_seeds,
            depth=depth,
        )
        benchmark_report[opponent] = {
            "win_score_rate": round(report.win_score_rate, 4),
            "wins": report.wins,
            "draws": report.draws,
            "losses": report.losses,
            "games": report.total_games,
        }

    heldout_report = {}
    for opponent in ["random", "ai1_aggressive", "ai3_path_only"]:
        report = evaluate_individual(
            overall_best,
            [opponent],
            heldout_seeds,
            depth=depth,
        )
        heldout_report[opponent] = {
            "win_score_rate": round(report.win_score_rate, 4),
            "wins": report.wins,
            "draws": report.draws,
            "losses": report.losses,
            "games": report.total_games,
        }

    # Save weights.json (Appendix B.2 format)
    weights_data = {
        "weights": overall_best.full_weights,
        "fixed_w1": 1.0,
        "depth_plies": depth,
        "run_id": run_id,
        "selection_result": {
            "win_score_rate": round(overall_best_res.win_score_rate, 4),
            "path_adv": round(overall_best_res.path_adv, 4),
            "games": overall_best_res.total_games,
        },
        "ranking_rule": "lexicographic: win_points, then path_adv, then -ind_id",
        "opponent_pool": opponent_pool,
        "benchmark_opponents": ["ai1", "ai3_default"],
        "heldout_opponent_types": ["random", "ai1_aggressive", "ai3_path_only"],
        "training_seeds": f"seeds_for_generation from master seed {seed}",
        "selection_seeds": "SELECTION_SEEDS",
        "heldout_seeds": "HELDOUT_SEEDS",
        "heldout_report": {
            "benchmarks": benchmark_report,
            "unseen_opponent_types": heldout_report,
        },
    }
    with open(weights_output, "w", encoding="utf-8") as f:
        json.dump(weights_data, f, indent=2)
    print(f"Saved optimized weights to {weights_output}")

    return overall_best, overall_best_res


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=366)
    parser.add_argument("--run-id", type=str, default="r1")
    parser.add_argument("--pop-size", type=int, default=24)
    parser.add_argument("--generations", type=int, default=20)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()

    train_ga(
        pop_size=args.pop_size,
        generations=args.generations,
        seed=args.seed,
        run_id=args.run_id,
        resume=args.resume,
        depth=args.depth,
        workers=args.workers,
    )
