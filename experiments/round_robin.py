"""Round-robin tournament: all agents against each other (Section 9.8).

Usage: python -m experiments.round_robin --games 100 --depth 2
"""

import argparse
import csv
import os
from random import Random

from agents.base_agent import Agent
from agents.random_agent import RandomAgent
from agents.bfs_agent import BFSAgent
from agents.minimax_agent import MinimaxAgent
from agents.alphabeta_agent import AlphaBetaAgent
from agents.ga_agent import GAAgent
from experiments.simulate import simulate_game


AGENTS = ("random", "ai1", "ai2", "ai3", "ai4")


def make_agent(kind: str, seed: int, depth: int = 2) -> Agent:
    rng = Random(seed)
    if kind == "random":
        return RandomAgent("Random", rng=rng)
    if kind == "ai1":
        return BFSAgent("AI1", rng=rng)
    if kind == "ai2":
        return MinimaxAgent("AI2", depth=depth, rng=rng)
    if kind == "ai3":
        return AlphaBetaAgent("AI3", depth=depth, rng=rng)
    if kind == "ai4":
        return GAAgent("AI4", depth=depth, rng=rng)
    raise ValueError(kind)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", type=int, default=25)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--base-seed", type=int, default=800000)
    parser.add_argument("--output", default="results/round_robin.csv")
    args = parser.parse_args()

    rows = []
    matrix = {a: {b: [0.0, 0] for b in AGENTS} for a in AGENTS}

    pair_index = 0
    for a_index, agent_a in enumerate(AGENTS):
        for agent_b in AGENTS[a_index + 1:]:
            for pair in range(args.pairs):
                seed = args.base_seed + pair_index
                pair_index += 1

                for game_order in (0, 1):
                    if game_order == 0:
                        p1 = make_agent(agent_a, seed * 2 + 1, args.depth)
                        p2 = make_agent(agent_b, seed * 2 + 2, args.depth)
                        first_a = True
                    else:
                        p1 = make_agent(agent_b, seed * 2 + 3, args.depth)
                        p2 = make_agent(agent_a, seed * 2 + 4, args.depth)
                        first_a = False

                    result = simulate_game(
                        p1,
                        p2,
                        seed=seed,
                        opening_mode="randomized",
                        pair_id=pair,
                    )
                    if first_a:
                        won = result.winner == "P1"
                        lost = result.winner == "P2"
                    else:
                        won = result.winner == "P2"
                        lost = result.winner == "P1"
                    score = 1.0 if won else 0.5 if result.winner == "draw" else 0.0

                    matrix[agent_a][agent_b][0] += score
                    matrix[agent_a][agent_b][1] += 1
                    matrix[agent_b][agent_a][0] += 1.0 - score
                    matrix[agent_b][agent_a][1] += 1
                    rows.append({
                        "agent_a": agent_a,
                        "agent_b": agent_b,
                        "pair_id": pair,
                        "seed": seed,
                        "first_a": first_a,
                        "winner": result.winner,
                        "end_reason": result.end_reason,
                        "plies": result.plies,
                        "score_agent_a": score,
                    })

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("Round-robin win-score matrix:")
    print("      " + " ".join(f"{name:>6}" for name in AGENTS))
    for agent in AGENTS:
        values = []
        for opponent in AGENTS:
            if agent == opponent:
                values.append("   -  ")
            else:
                total_score, games = matrix[agent][opponent]
                values.append(f"{total_score / games:6.3f}")
        print(f"{agent:>6} " + " ".join(values))


if __name__ == "__main__":
    main()
