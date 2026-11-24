"""AI 4: GA-trained agent (Section 7.5).

Loads optimized weights from weights.json (or uses fallback if missing).
"""

import json
import os
from typing import Union
from random import Random
from config import DEFAULT_WEIGHTS
from agents.alphabeta_agent import AlphaBetaAgent
from game.state import GameState
from game.move import PawnMove, WallMove


def load_best_weights(weights_path: str = "weights.json") -> list[float]:
    """Load weights from weights.json or return default baseline weights."""
    if os.path.exists(weights_path):
        try:
            with open(weights_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [float(x) for x in data.get("weights", DEFAULT_WEIGHTS)]
        except Exception:
            pass
    return list(DEFAULT_WEIGHTS)


class GAAgent(AlphaBetaAgent):
    def __init__(
        self,
        name: str = "AI4_GA",
        weights_path: str = "weights.json",
        depth: int = 2,
        time_limit: float | None = None,
        rng: Random | None = None,
        override_weights: list[float] | None = None,
    ):
        weights = (
            override_weights
            if override_weights is not None
            else load_best_weights(weights_path)
        )
        super().__init__(
            name=name,
            depth=depth,
            weights=weights,
            time_limit=time_limit,
            rng=rng,
        )
