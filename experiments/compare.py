"""Experiment comparison: statistics, tables, graphs (Section 9).

Usage: python -m experiments.compare --results results/
"""

import argparse
import csv
import json
import os
import platform
import sys
import os
from random import Random

import matplotlib.pyplot as plt

from agents.alphabeta_agent import AlphaBetaAgent
from agents.bfs_agent import BFSAgent
from agents.ga_agent import GAAgent
from agents.heldout_agents import AI1Aggressive, AI3PathOnly
from agents.random_agent import RandomAgent
from agents.minimax_agent import MinimaxAgent
from experiments.simulate import simulate_game
from experiments.stats import (
    bootstrap_ci,
    paired_permutation_test,
    pair_scores,
    wilson_interval,
)


MATCHUPS = [
    ("ai1_random", "AI1 vs Random", "ai1", "random", "heldout"),
    ("ai2_ai1", "AI2 vs AI1", "ai2", "ai1", "heldout"),
    ("ai3_ai2", "AI3 vs AI2", "ai3", "ai2", "heldout"),
    ("ai3_ai1", "AI3 vs AI1", "ai3", "ai1", "benchmark"),
    ("ai4_ai3", "AI4 vs AI3", "ai4", "ai3", "benchmark"),
    ("ai4_ai1", "AI4 vs AI1", "ai4", "ai1", "benchmark"),
    ("ai4_random", "AI4 vs Random", "ai4", "random", "heldout"),
    ("ai4_ai1_aggressive", "AI4 vs HO-1", "ai4", "ai1_aggressive", "heldout"),
    ("ai4_ai3_path_only", "AI4 vs HO-2", "ai4", "ai3_path_only", "heldout"),
]


def make_agent(kind: str, rng: Random, depth: int = 2):
    if kind == "random":
        return RandomAgent(name="Random", rng=rng)
    if kind == "ai1":
        return BFSAgent(name="AI1_BFS", rng=rng)
    if kind == "ai2":
        return MinimaxAgent(name="AI2_Minimax", depth=depth, rng=rng)
    if kind == "ai3":
        return AlphaBetaAgent(name="AI3_AlphaBeta", depth=depth, rng=rng)
    if kind == "ai4":
        return GAAgent(name="AI4_GA", depth=depth, rng=rng)
    if kind == "ai1_aggressive":
        return AI1Aggressive(name="HO1_Aggressive", rng=rng)
    if kind == "ai3_path_only":
        return AI3PathOnly(name="HO2_PathOnly", depth=depth, rng=rng)
    raise ValueError(f"Unknown agent kind: {kind}")


def run_matchup(
    matchup_id: str,
    label: str,
    agent_a_kind: str,
    agent_b_kind: str,
    opponent_role: str,
    games: int,
    base_seed: int,
    depth: int,
    output_path: str,
    opening_mode: str = "randomized",
) -> list[dict]:
    rows = []
    paired = matchup_id in {"ai4_ai3", "ai3_ai1"}
    game_index = 0

    pair_count = games // 2 if paired else 0
    iterations = pair_count if paired else games

    for iteration in range(iterations):
        if paired:
            seed = base_seed + iteration
            pair_id = iteration
            starting_orders = (True, False)
        else:
            seed = base_seed + iteration
            pair_id = None
            starting_orders = ((iteration % 2 == 0),)

        for first_is_a in starting_orders:
            agent_a_p1 = make_agent(agent_a_kind, Random(seed * 2 + 1), depth)
            agent_b_p2 = make_agent(agent_b_kind, Random(seed * 2 + 2), depth)
            agent_a_p2 = make_agent(agent_a_kind, Random(seed * 2 + 3), depth)
            agent_b_p1 = make_agent(agent_b_kind, Random(seed * 2 + 4), depth)

            if first_is_a:
                agent_p1, agent_p2 = agent_a_p1, agent_b_p2
                first_player = 1
            else:
                agent_p1, agent_p2 = agent_b_p1, agent_a_p2
                first_player = 2

            result = simulate_game(
                agent_p1,
                agent_p2,
                seed=seed,
                opening_mode=opening_mode,
                pair_id=pair_id,
            )

            rows.append({
                "match_up": matchup_id,
                "opponent_role": opponent_role,
                "seed_set": "experiment",
                "game_id": game_index,
                "pair_id": pair_id if pair_id is not None else "",
                "seed": seed,
                "opening_mode": opening_mode,
                "move_generation": "candidate",
                "k_candidates": 16,
                "depth_plies": depth,
                "first_player": first_player,
                "winner": result.winner,
                "end_reason": result.end_reason,
                "plies": result.plies,
                "avg_time_per_move": "",
                "nodes_total": "",
                "walls_placed_p1": result.walls_placed_p1,
                "walls_placed_p2": result.walls_placed_p2,
                "effective_walls_p1": result.effective_walls_p1,
                "effective_walls_p2": result.effective_walls_p2,
                "end_distance_p1": result.end_distance_p1,
                "end_distance_p2": result.end_distance_p2,
            })
            game_index += 1

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    write_csv(output_path, rows)
    return rows


def write_csv(path: str, rows: list[dict]) -> None:
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def summarize_matchup(rows: list[dict], matchup_id: str = "") -> dict:
    wins = sum(
        (int(row["first_player"]) == 1 and row["winner"] == "P1")
        or (int(row["first_player"]) == 2 and row["winner"] == "P2")
        for row in rows
    )
    losses = sum(
        (int(row["first_player"]) == 1 and row["winner"] == "P2")
        or (int(row["first_player"]) == 2 and row["winner"] == "P1")
        for row in rows
    )
    draws = sum(row["winner"] == "draw" for row in rows)
    total = len(rows)
    win_score = (wins + 0.5 * draws) / total if total else 0.0
    decisive = wins + losses
    wilson = wilson_interval(wins, decisive) if decisive else (None, None)
    bootstrap = bootstrap_ci(
        [
            1.0
            if (
                (int(r["first_player"]) == 1 and r["winner"] == "P1")
                or (int(r["first_player"]) == 2 and r["winner"] == "P2")
            )
            else 0.5
            if r["winner"] == "draw"
            else 0.0
            for r in rows
        ],
        reps=10_000,
        seed=366,
    ) if rows else (None, None)
    return {
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "games": total,
        "win_score_rate": win_score,
        "decisive": decisive,
        "wilson": wilson,
        "bootstrap": bootstrap,
    }


def draw_win_rate_graph(summaries: dict, output_path: str) -> None:
    labels = list(summaries)
    rates = [summaries[label]["win_score_rate"] for label in labels]
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(labels, rates)
    ax.set_ylim(0.0, 1.0)
    ax.set_ylabel("Win-score rate")
    ax.set_title("QuoriGen AI Match-up Results")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="results/")
    parser.add_argument("--games", type=int, default=50)
    parser.add_argument("--base-seed", type=int, default=700_000)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument(
        "--matchups",
        default="",
        help="Comma-separated matchup IDs; empty runs all match-ups",
    )
    parser.add_argument(
        "--opening-mode",
        choices=("randomized", "normal"),
        default="randomized",
    )
    args = parser.parse_args()

    os.makedirs(args.results, exist_ok=True)
    all_rows = []
    summaries = {}

    selected_ids = {
        item.strip()
        for item in args.matchups.split(",")
        if item.strip()
    }
    selected_matchups = [
        matchup
        for matchup in MATCHUPS
        if not selected_ids or matchup[0] in selected_ids
    ]

    for matchup_id, label, agent_a, agent_b, role in selected_matchups:
        output_path = os.path.join(args.results, f"{matchup_id}.csv")
        rows = run_matchup(
            matchup_id,
            label,
            agent_a,
            agent_b,
            role,
            args.games,
            args.base_seed,
            args.depth,
            output_path,
            args.opening_mode,
        )
        all_rows.extend(rows)
        summaries[matchup_id] = summarize_matchup(rows, matchup_id)
        print(
            f"{label}: "
            f"{summaries[matchup_id]['wins']}W/"
            f"{summaries[matchup_id]['draws']}D/"
            f"{summaries[matchup_id]['losses']}L "
            f"rate={summaries[matchup_id]['win_score_rate']:.3f}"
        )

        if matchup_id in {"ai4_ai3", "ai3_ai1"}:
            pair_means = pair_scores(rows)
            differences = [score - 0.5 for score in pair_means]
            p_value = paired_permutation_test(differences)
            mean_difference = (
                sum(differences) / len(differences)
                if differences
                else 0.0
            )
            print(
                f"  paired permutation: pairs={len(pair_means)}, "
                f"effect={mean_difference:+.3f}, p={p_value:.6f}"
            )

    combined_path = os.path.join(args.results, "experiment_results.csv")
    write_csv(combined_path, all_rows)
    draw_win_rate_graph(
        summaries,
        os.path.join(args.results, "win_rate_bar.png"),
    )

    metadata = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cpu": platform.processor() or "unknown",
        "cpu_count": os.cpu_count(),
        "games_per_matchup": args.games,
        "base_seed": args.base_seed,
        "depth_plies": args.depth,
        "opening_mode": args.opening_mode,
        "move_generation": "candidate",
        "k_candidates": 16,
    }
    with open(os.path.join(args.results, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"Saved CSV results and graphs in {args.results}")


if __name__ == "__main__":
    main()
