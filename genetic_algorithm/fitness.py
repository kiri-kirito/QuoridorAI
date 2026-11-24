"""GA fitness evaluation and lexicographic ranking (Section 8.2).

Exact specification from Section 8.2 of PLAN.md:
    win_points     = 2 * wins + draws
    win_score_rate = win_points / (2 * total_games)
    path_adv_game  = clip(D_opp_end - D_AI_end, -10, +10) / 10
    path_adv       = mean(path_adv_game over all games)
    rank_key       = (win_points, path_adv, -ind_id)
"""

from typing import NamedTuple
from random import Random
import multiprocessing as mp
from config import FITNESS_PATH_CLIP
from genetic_algorithm.population import Individual
from agents.alphabeta_agent import AlphaBetaAgent
from agents.bfs_agent import BFSAgent
from experiments.simulate import simulate_game


class EvaluationResult(NamedTuple):
    ind_id: int
    win_points: int
    wins: int
    draws: int
    losses: int
    total_games: int
    win_score_rate: float
    path_adv: float
    game_details: list[dict]

    @property
    def rank_key(self) -> tuple[int, float, int]:
        """Lexicographic comparison key: (win_points, path_adv, -ind_id)."""
        return (self.win_points, self.path_adv, -self.ind_id)


def clip_value(val: float, low: float, high: float) -> float:
    return max(low, min(high, val))


def make_opponent(opponent_type: str, rng: Random):
    if opponent_type == "ai1":
        return BFSAgent(name="AI1_BFS", rng=rng)
    elif opponent_type == "ai3_default":
        return AlphaBetaAgent(name="AI3_Default", depth=2, rng=rng)
    elif opponent_type == "random":
        from agents.random_agent import RandomAgent
        return RandomAgent(name="Random", rng=rng)
    elif opponent_type == "ai1_aggressive":
        from agents.heldout_agents import AI1Aggressive
        return AI1Aggressive(name="HO1_Aggressive", rng=rng)
    elif opponent_type == "ai3_path_only":
        from agents.heldout_agents import AI3PathOnly
        return AI3PathOnly(name="HO2_PathOnly", depth=2, rng=rng)
    else:
        raise ValueError(f"Unknown opponent type: {opponent_type}")


def evaluate_individual(
    individual: Individual,
    opponent_pool: list[str],
    seeds: list[int],
    depth: int = 2,
) -> EvaluationResult:
    """Evaluate an Individual over a set of seeds against an opponent pool.

    Each game pairs an opponent from opponent_pool with alternating starting colors.
    """
    wins = 0
    draws = 0
    losses = 0
    path_advs: list[float] = []
    game_details = []

    total_games = len(seeds)

    for i, s in enumerate(seeds):
        opp_name = opponent_pool[i % len(opponent_pool)]
        ind_is_p1 = (i % 2 == 0)

        # Build agents
        candidate_agent = AlphaBetaAgent(
            name=f"Ind_{individual.ind_id}",
            depth=depth,
            weights=individual.full_weights,
            rng=Random(s * 3 + 1),
        )
        opp_agent = make_opponent(opp_name, rng=Random(s * 3 + 2))

        agent_p1 = candidate_agent if ind_is_p1 else opp_agent
        agent_p2 = opp_agent if ind_is_p1 else candidate_agent

        res = simulate_game(agent_p1, agent_p2, seed=s, opening_mode="randomized")

        # Determine candidate outcome
        cand_won = (ind_is_p1 and res.winner == "P1") or (not ind_is_p1 and res.winner == "P2")
        cand_lost = (ind_is_p1 and res.winner == "P2") or (not ind_is_p1 and res.winner == "P1")
        cand_draw = (res.winner == "draw")

        if cand_won:
            wins += 1
        elif cand_draw:
            draws += 1
        else:
            losses += 1

        d_ai_end = res.end_distance_p1 if ind_is_p1 else res.end_distance_p2
        d_opp_end = res.end_distance_p2 if ind_is_p1 else res.end_distance_p1

        # path_adv_game = clip(D_opp_end - D_AI_end, -10, +10) / 10
        raw_diff = float(d_opp_end - d_ai_end)
        adv_game = clip_value(raw_diff, -FITNESS_PATH_CLIP, FITNESS_PATH_CLIP) / FITNESS_PATH_CLIP
        path_advs.append(adv_game)

        game_details.append({
            "seed": s,
            "opponent": opp_name,
            "ind_is_p1": ind_is_p1,
            "winner": res.winner,
            "plies": res.plies,
        })

    win_points = 2 * wins + draws
    win_score_rate = win_points / (2 * total_games) if total_games > 0 else 0.0
    mean_path_adv = sum(path_advs) / len(path_advs) if path_advs else 0.0

    return EvaluationResult(
        ind_id=individual.ind_id,
        win_points=win_points,
        wins=wins,
        draws=draws,
        losses=losses,
        total_games=total_games,
        win_score_rate=win_score_rate,
        path_adv=mean_path_adv,
        game_details=game_details,
    )


def combine_results(r1: EvaluationResult, r2: EvaluationResult) -> EvaluationResult:
    """Combine two evaluation results (e.g. 16 original + 32 refinement games)."""
    assert r1.ind_id == r2.ind_id
    total_games = r1.total_games + r2.total_games
    wins = r1.wins + r2.wins
    draws = r1.draws + r2.draws
    losses = r1.losses + r2.losses
    win_points = 2 * wins + draws
    win_score_rate = win_points / (2 * total_games) if total_games > 0 else 0.0

    # Weighted path adv
    combined_path_adv = (
        (r1.path_adv * r1.total_games) + (r2.path_adv * r2.total_games)
    ) / total_games

    return EvaluationResult(
        ind_id=r1.ind_id,
        win_points=win_points,
        wins=wins,
        draws=draws,
        losses=losses,
        total_games=total_games,
        win_score_rate=win_score_rate,
        path_adv=combined_path_adv,
        game_details=r1.game_details + r2.game_details,
    )


def _play_evaluation_job(args: tuple) -> dict:
    """Spawn-safe worker for one individual/opponent/seed job."""
    weights, opponent_name, seed, ind_is_p1, ind_id, depth = args
    candidate_agent = AlphaBetaAgent(
        name=f"Ind_{ind_id}",
        depth=depth,
        weights=weights,
        rng=Random(seed * 3 + 1),
    )
    opp_agent = make_opponent(opponent_name, rng=Random(seed * 3 + 2))
    agent_p1 = candidate_agent if ind_is_p1 else opp_agent
    agent_p2 = opp_agent if ind_is_p1 else candidate_agent
    res = simulate_game(agent_p1, agent_p2, seed=seed, opening_mode="randomized")

    cand_won = (ind_is_p1 and res.winner == "P1") or (not ind_is_p1 and res.winner == "P2")
    cand_lost = (ind_is_p1 and res.winner == "P2") or (not ind_is_p1 and res.winner == "P1")
    cand_draw = res.winner == "draw"

    d_ai_end = res.end_distance_p1 if ind_is_p1 else res.end_distance_p2
    d_opp_end = res.end_distance_p2 if ind_is_p1 else res.end_distance_p1
    raw_diff = float(d_opp_end - d_ai_end)
    adv_game = clip_value(raw_diff, -FITNESS_PATH_CLIP, FITNESS_PATH_CLIP) / FITNESS_PATH_CLIP

    if cand_won:
        outcome = "win"
    elif cand_draw:
        outcome = "draw"
    elif cand_lost:
        outcome = "loss"
    else:
        outcome = "draw"
    return {
        "outcome": outcome,
        "path_adv": adv_game,
        "details": {
            "seed": seed,
            "opponent": opponent_name,
            "ind_is_p1": ind_is_p1,
            "winner": res.winner,
            "plies": res.plies,
        },
    }


def evaluate_population_parallel(
    population: list[Individual],
    opponent_pool: list[str],
    seeds: list[int],
    depth: int = 2,
    workers: int = 1,
) -> dict[int, EvaluationResult]:
    """Evaluate a population with process workers; worker count 1 keeps serial behavior."""
    results: dict[int, EvaluationResult] = {}
    if workers <= 1:
        for ind in population:
            results[ind.ind_id] = evaluate_individual(ind, opponent_pool, seeds, depth=depth)
        return results

    ctx = mp.get_context("spawn")
    for ind in population:
        jobs = []
        for i, seed in enumerate(seeds):
            opp_name = opponent_pool[i % len(opponent_pool)]
            ind_is_p1 = i % 2 == 0
            jobs.append((ind.full_weights, opp_name, seed, ind_is_p1, ind.ind_id, depth))

        with ctx.Pool(min(workers, len(jobs))) as pool:
            worker_results = pool.map(_play_evaluation_job, jobs)

        wins = sum(r["outcome"] == "win" for r in worker_results)
        draws = sum(r["outcome"] == "draw" for r in worker_results)
        losses = sum(r["outcome"] == "loss" for r in worker_results)
        total_games = len(worker_results)
        win_points = 2 * wins + draws
        path_adv = (
            sum(r["path_adv"] for r in worker_results) / total_games
            if total_games
            else 0.0
        )
        results[ind.ind_id] = EvaluationResult(
            ind_id=ind.ind_id,
            win_points=win_points,
            wins=wins,
            draws=draws,
            losses=losses,
            total_games=total_games,
            win_score_rate=win_points / (2 * total_games) if total_games else 0.0,
            path_adv=path_adv,
            game_details=[r["details"] for r in worker_results],
        )
    return results
