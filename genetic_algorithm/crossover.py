"""GA crossover: blend crossover BLX-0.5 (Section 8.1)."""

from random import Random
from genetic_algorithm.population import Individual, repair_genes


def blend_crossover(parent1: Individual, parent2: Individual, alpha: float = 0.5, rng: Random | None = None) -> tuple[Individual, Individual]:
    """BLX-alpha crossover between two parents producing two valid children."""
    if rng is None:
        rng = Random(366)

    child1_genes = []
    child2_genes = []

    for g1, g2 in zip(parent1.genes, parent2.genes):
        c_min = min(g1, g2)
        c_max = max(g1, g2)
        diff = c_max - c_min
        low = c_min - alpha * diff
        high = c_max + alpha * diff

        child1_genes.append(rng.uniform(low, high))
        child2_genes.append(rng.uniform(low, high))

    return Individual(child1_genes), Individual(child2_genes)
