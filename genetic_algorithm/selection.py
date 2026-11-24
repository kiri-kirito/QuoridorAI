"""GA selection: tournament selection with elitism (Section 8.1)."""

from random import Random
from genetic_algorithm.population import Individual
from genetic_algorithm.fitness import EvaluationResult


def tournament_select(
    population: list[Individual],
    results_map: dict[int, EvaluationResult],
    tournament_size: int = 3,
    rng: Random | None = None,
) -> Individual:
    """Select one parent using tournament selection based strictly on rank_key."""
    if rng is None:
        rng = Random(366)

    sample = rng.sample(population, tournament_size)
    best = max(sample, key=lambda ind: results_map[ind.ind_id].rank_key)
    return best
