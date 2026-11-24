"""GA population management: individuals, initialization, ind_id assignment (Section 8.1, 8.2)."""

from random import Random
from config import GA_FIXED_W1, GA_MIN_W2

_GLOBAL_IND_COUNTER = 0


def next_ind_id() -> int:
    global _GLOBAL_IND_COUNTER
    _GLOBAL_IND_COUNTER += 1
    return _GLOBAL_IND_COUNTER


def reset_ind_counter(start: int = 0):
    global _GLOBAL_IND_COUNTER
    _GLOBAL_IND_COUNTER = start


def repair_genes(genes: list[float]) -> list[float]:
    """Section 5.4 & 8.1 Repair rule:

    - Genes are [w2, w3, w4] (w1 is fixed at 1.0).
    - Enforce w2 >= 0.1 (an agent that ignores its own path length is degenerate).
    - Clamp every gene to [0.0, 10.0].
    """
    w2, w3, w4 = genes
    w2 = max(GA_MIN_W2, min(10.0, float(w2)))
    w3 = max(0.0, min(10.0, float(w3)))
    w4 = max(0.0, min(10.0, float(w4)))
    return [w2, w3, w4]


class Individual:
    """Represents a candidate chromosome in the GA population."""

    def __init__(self, genes: list[float], ind_id: int | None = None):
        self.genes: list[float] = repair_genes(genes)
        self.ind_id: int = ind_id if ind_id is not None else next_ind_id()

    @property
    def full_weights(self) -> list[float]:
        """Return [w1, w2, w3, w4] with w1 fixed at 1.0."""
        return [GA_FIXED_W1, self.genes[0], self.genes[1], self.genes[2]]

    def copy(self) -> "Individual":
        """Return a copy keeping the same genes and stable ind_id."""
        return Individual(genes=list(self.genes), ind_id=self.ind_id)

    def __repr__(self) -> str:
        return f"Ind(id={self.ind_id}, genes={[round(x, 3) for x in self.genes]})"


def initialize_population(pop_size: int, rng: Random) -> list[Individual]:
    """Create a random initial population of Individuals."""
    population: list[Individual] = []
    for _ in range(pop_size):
        genes = [
            rng.uniform(GA_MIN_W2, 10.0),  # w2
            rng.uniform(0.0, 10.0),        # w3
            rng.uniform(0.0, 10.0),        # w4
        ]
        population.append(Individual(genes))
    return population
