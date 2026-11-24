"""Equal-budget random-search baseline for GA comparison (Section 8.6, Appendix A.7).

Features:
- Candidate-level checkpointing and resume support.
- Real-time progress reporting with ETA.
- Configurable workers (multiprocessing).
- Full held-out evaluation matching weights.json schema.
- Safe output: never overwrites GA weights.json.

Usage:
    python -m genetic_algorithm.random_search --budget 480 --workers 4
"""

import os
import sys
import time
import json
import argparse
from random import Random
from config import GA_SELECTION_GAMES
from genetic_algorithm.population import Individual, repair_genes
from genetic_algorithm.fitness import (
    evaluate_individual,
    evaluate_population_parallel,
    EvaluationResult,
)
from genetic_algorithm.train import get_selection_seeds, get_heldout_seeds

DEFAULT_CHECKPOINT = os.path.join("checkpoints", "random_search_checkpoint.json")
DEFAULT_OUTPUT = os.path.join("results", "random_search_full.json")


def generate_candidates(count: int, seed: int) -> list[Individual]:
    """Deterministically generate a list of random candidate individuals."""
    rng = Random(seed)
    candidates = []
    for i in range(count):
        raw_genes = [
            rng.uniform(0.1, 10.0),
            rng.uniform(0.0, 10.0),
            rng.uniform(0.0, 10.0),
        ]
        repaired = repair_genes(raw_genes)
        candidates.append(Individual(repaired, ind_id=i + 1))
    return candidates


def save_checkpoint(
    checkpoint_path: str,
    completed: list[dict],
    best_candidate: dict,
    best_result: dict,
    total_budget: int,
    seed: int,
    depth: int,
    elapsed_seconds: float,
):
    """Atomically save random search progress."""
    os.makedirs(os.path.dirname(checkpoint_path) or ".", exist_ok=True)
    temp_path = checkpoint_path + ".tmp"
    data = {
        "version": 1,
        "seed": seed,
        "depth": depth,
        "total_budget": total_budget,
        "completed_count": len(completed),
        "elapsed_seconds": round(elapsed_seconds, 2),
        "best_candidate": best_candidate,
        "best_result": best_result,
        "completed": completed,
    }
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(temp_path, checkpoint_path)


def load_checkpoint(checkpoint_path: str) -> dict | None:
    """Load checkpoint if available and valid."""
    if not os.path.exists(checkpoint_path):
        return None
    try:
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[Warning] Could not load checkpoint from {checkpoint_path}: {e}")
        return None


def run_random_search(
    budget_evals: int = 480,
    seed: int = 366,
    depth: int = 2,
    output_path: str = DEFAULT_OUTPUT,
    checkpoint_path: str = DEFAULT_CHECKPOINT,
    resume: bool = True,
    workers: int = 1,
    run_heldout: bool = True,
) -> dict:
    """Run equal-budget random-search baseline with candidate checkpointing."""
    opponent_pool = ["ai1", "ai3_default"]
    sel_seeds = get_selection_seeds(GA_SELECTION_GAMES)
    candidates = generate_candidates(budget_evals, seed)

    completed: list[dict] = []
    best_ind: Individual | None = None
    best_res: EvaluationResult | None = None
    start_idx = 0
    total_elapsed = 0.0

    if resume:
        ckpt = load_checkpoint(checkpoint_path)
        if ckpt and ckpt.get("seed") == seed and ckpt.get("depth") == depth:
            saved_count = ckpt.get("completed_count", 0)
            if saved_count <= budget_evals:
                completed = ckpt.get("completed", [])
                start_idx = len(completed)
                total_elapsed = ckpt.get("elapsed_seconds", 0.0)
                best_cand_data = ckpt.get("best_candidate")
                best_res_data = ckpt.get("best_result")
                if best_cand_data and best_res_data:
                    best_ind = Individual(best_cand_data["genes"], ind_id=best_cand_data["ind_id"])
                    best_res = EvaluationResult(
                        ind_id=best_res_data["ind_id"],
                        win_points=best_res_data["win_points"],
                        wins=best_res_data["wins"],
                        draws=best_res_data["draws"],
                        losses=best_res_data["losses"],
                        total_games=best_res_data["total_games"],
                        win_score_rate=best_res_data["win_score_rate"],
                        path_adv=best_res_data["path_adv"],
                        game_details=[],
                    )
            best_rate_str = f"{best_res.win_score_rate:.2%}" if best_res else "N/A"
            print(f"Resuming Random Search from candidate {start_idx + 1}/{budget_evals} "
                  f"(previous elapsed: {total_elapsed / 60:.1f}m, current best win rate: {best_rate_str})", flush=True)

    if start_idx == 0:
        print(f"--- Starting Random Search Baseline ({budget_evals} candidates, seed={seed}, depth={depth}, workers={workers}) ---")

    recent_times: list[float] = []

    for idx in range(start_idx, budget_evals):
        candidate = candidates[idx]
        t0 = time.perf_counter()

        # Evaluate candidate across selection seeds
        if workers > 1:
            res_dict = evaluate_population_parallel(
                [candidate],
                opponent_pool,
                sel_seeds,
                depth=depth,
                workers=workers,
            )
            result = res_dict[candidate.ind_id]
        else:
            result = evaluate_individual(candidate, opponent_pool, sel_seeds, depth=depth)

        dt = time.perf_counter() - t0
        total_elapsed += dt
        recent_times.append(dt)
        if len(recent_times) > 10:
            recent_times.pop(0)

        # Check if new best
        if best_res is None or result.rank_key > best_res.rank_key:
            best_ind = candidate
            best_res = result

        # Record completed
        completed.append({
            "ind_id": candidate.ind_id,
            "weights": candidate.full_weights,
            "win_score_rate": round(result.win_score_rate, 4),
            "win_points": result.win_points,
            "wins": result.wins,
            "draws": result.draws,
            "losses": result.losses,
            "path_adv": round(result.path_adv, 4),
        })

        # Save candidate-level checkpoint
        save_checkpoint(
            checkpoint_path,
            completed=completed,
            best_candidate={"ind_id": best_ind.ind_id, "genes": best_ind.genes, "weights": best_ind.full_weights},
            best_result={
                "ind_id": best_res.ind_id,
                "win_points": best_res.win_points,
                "wins": best_res.wins,
                "draws": best_res.draws,
                "losses": best_res.losses,
                "total_games": best_res.total_games,
                "win_score_rate": round(best_res.win_score_rate, 4),
                "path_adv": round(best_res.path_adv, 4),
            },
            total_budget=budget_evals,
            seed=seed,
            depth=depth,
            elapsed_seconds=total_elapsed,
        )

        avg_dt = sum(recent_times) / len(recent_times)
        remaining_candidates = budget_evals - (idx + 1)
        eta_sec = remaining_candidates * avg_dt
        eta_min = eta_sec / 60.0

        print(
            f"[{idx + 1}/{budget_evals}] Cand ID {candidate.ind_id}: "
            f"Win Rate: {result.win_score_rate:.1%} | "
            f"Best So Far: {best_res.win_score_rate:.1%} (ID {best_ind.ind_id}) | "
            f"Time: {dt:.1f}s | ETA: {eta_min:.1f}m",
            flush=True,
        )

    assert best_ind is not None and best_res is not None

    print(f"\nRandom Search Complete!")
    print(f"Best Candidate ID: {best_ind.ind_id}")
    print(f"Weights: {best_ind.full_weights}")
    print(f"Selection Win Rate: {best_res.win_score_rate:.2%} across {best_res.total_games} games")

    benchmark_report = {}
    heldout_report = {}

    if run_heldout:
        print("\nEvaluating Best Candidate on Held-Out Opponents (50 games each)...")
        heldout_seeds = get_heldout_seeds(50)

        for opponent in ["ai1", "ai3_default"]:
            rep = evaluate_individual(best_ind, [opponent], heldout_seeds, depth=depth)
            benchmark_report[opponent] = {
                "win_score_rate": round(rep.win_score_rate, 4),
                "wins": rep.wins,
                "draws": rep.draws,
                "losses": rep.losses,
                "games": rep.total_games,
            }
            print(f"  vs {opponent}: {rep.win_score_rate:.1%} ({rep.wins}W / {rep.draws}D / {rep.losses}L)")

        for opponent in ["random", "ai1_aggressive", "ai3_path_only"]:
            rep = evaluate_individual(best_ind, [opponent], heldout_seeds, depth=depth)
            heldout_report[opponent] = {
                "win_score_rate": round(rep.win_score_rate, 4),
                "wins": rep.wins,
                "draws": rep.draws,
                "losses": rep.losses,
                "games": rep.total_games,
            }
            print(f"  vs {opponent}: {rep.win_score_rate:.1%} ({rep.wins}W / {rep.draws}D / {rep.losses}L)")

    final_data = {
        "weights": best_ind.full_weights,
        "fixed_w1": 1.0,
        "depth_plies": depth,
        "run_id": f"random_search_{budget_evals}",
        "selection_result": {
            "win_score_rate": round(best_res.win_score_rate, 4),
            "path_adv": round(best_res.path_adv, 4),
            "games": best_res.total_games,
        },
        "ranking_rule": "lexicographic: win_points, then path_adv, then -ind_id",
        "opponent_pool": opponent_pool,
        "benchmark_opponents": ["ai1", "ai3_default"],
        "heldout_opponent_types": ["random", "ai1_aggressive", "ai3_path_only"],
        "training_seeds": f"generated randomly from seed {seed}",
        "selection_seeds": "SELECTION_SEEDS",
        "heldout_seeds": "HELDOUT_SEEDS",
        "heldout_report": {
            "benchmarks": benchmark_report,
            "unseen_opponent_types": heldout_report,
        },
        "total_candidates_evaluated": budget_evals,
        "total_elapsed_seconds": round(total_elapsed, 2),
    }

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=2)

    print(f"\nFinal result successfully written to: {output_path}")
    return final_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Random Search Baseline with Checkpointing")
    parser.add_argument("--seed", type=int, default=366)
    parser.add_argument("--budget", type=int, default=480)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT)
    parser.add_argument("--checkpoint", type=str, default=DEFAULT_CHECKPOINT)
    parser.add_argument("--no-resume", action="store_true", help="Start fresh ignoring existing checkpoint")
    parser.add_argument("--no-heldout", action="store_true", help="Skip held-out evaluation at end")
    args = parser.parse_args()

    run_random_search(
        budget_evals=args.budget,
        seed=args.seed,
        depth=args.depth,
        output_path=args.output,
        checkpoint_path=args.checkpoint,
        resume=not args.no_resume,
        workers=args.workers,
        run_heldout=not args.no_heldout,
    )
