"""Statistics helpers for QuoriGen AI experiment results."""

from __future__ import absolute_import

import itertools
import math
import random


def wilson_interval(wins: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson 95% interval for a decisive-game win rate."""
    if total <= 0:
        raise ValueError("total must be positive")
    if wins < 0 or wins > total:
        raise ValueError("wins must be between zero and total")

    p = wins / total
    denominator = 1.0 + z * z / total
    center = (p + z * z / (2.0 * total)) / denominator
    half = z * math.sqrt(
        p * (1.0 - p) / total + z * z / (4.0 * total * total)
    ) / denominator
    return center - half, center + half


def bootstrap_ci(scores: list[float], reps: int = 10_000, seed: int = 366) -> tuple[float, float]:
    """Bootstrap 95% interval for mean game scores."""
    if not scores:
        raise ValueError("scores must not be empty")
    if reps < 1:
        raise ValueError("reps must be positive")

    rng = random.Random(seed)
    n = len(scores)
    means = sorted(
        sum(rng.choice(scores) for _ in range(n)) / n
        for _ in range(reps)
    )
    low_index = int(0.025 * reps)
    high_index = int(0.975 * reps)
    return means[low_index], means[high_index]


def paired_permutation_test(
    differences: list[float],
    n_perm: int = 100_000,
    seed: int = 366,
) -> float:
    """Two-sided paired sign-flip permutation test."""
    if not differences:
        raise ValueError("differences must not be empty")

    n = len(differences)
    observed = abs(sum(differences))
    tolerance = 1e-12

    if n <= 20:
        hits = 0
        for signs in itertools.product((1, -1), repeat=n):
            flipped = sum(
                sign * difference
                for sign, difference in zip(signs, differences)
            )
            if abs(flipped) >= observed - tolerance:
                hits += 1
        return hits / (2 ** n)

    rng = random.Random(seed)
    hits = 0
    for _ in range(n_perm):
        flipped_sum = sum(
            difference if rng.random() < 0.5 else -difference
            for difference in differences
        )
        if abs(flipped_sum) >= observed - tolerance:
            hits += 1
    return (hits + 1) / (n_perm + 1)


def pair_scores(results: list[dict]) -> list[float]:
    """Build pair scores for agent A from a list of paired game records."""
    scores_by_pair: dict[int, list[float]] = {}
    for row in results:
        pair_id = row.get("pair_id")
        if pair_id is None:
            continue
        pair_id = int(pair_id)
        first_player = int(row["first_player"])
        winner = row["winner"]
        if first_player == 1:
            score = 1.0 if winner == "P1" else 0.5 if winner == "draw" else 0.0
        else:
            score = 1.0 if winner == "P2" else 0.5 if winner == "draw" else 0.0
        scores_by_pair.setdefault(pair_id, []).append(score)

    return [
        sum(scores) / len(scores)
        for scores in scores_by_pair.values()
        if scores
    ]
