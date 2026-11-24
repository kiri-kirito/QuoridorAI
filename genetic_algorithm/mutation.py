"""GA mutation: Gaussian noise, per-gene rate, clamping and repair (Section 8.1)."""

from random import Random
from genetic_algorithm.population import Individual, repair_genes


def mutate_individual(
    individual: Individual,
    mutation_rate: float = 0.2,
    sigma: float = 1.0,
    rng: Random | None = None,
) -> Individual:
    """Mutate genes with Gaussian noise with per-gene probability mutation_rate."""
    if rng is None:
        rng = Random(366)

    mutated_genes = list(individual.genes)
    for i in range(len(mutated_genes)):
        if rng.random() < mutation_rate:
            noise = rng.gauss(0.0, sigma)
            mutated_genes[i] += noise

    # Repair and clamp
    repaired = repair_genes(mutated_genes)
    return Individual(repaired)
