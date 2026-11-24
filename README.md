# QuoriGen AI

**Course:** CSE366 Artificial Intelligence  
**Project:** An intelligent Quoridor game using BFS, Minimax, Alpha-Beta Pruning and a Genetic Algorithm

## Overview

QuoriGen AI is a 9×9 Quoridor board game with AI opponents of increasing strength:
- **Random AI** — baseline random player
- **AI 1** — BFS-based shortest-path strategy
- **AI 2** — Minimax with depth-limited search
- **AI 3** — Minimax + Alpha-Beta Pruning (same result, fewer nodes)
- **AI 4** — GA-trained evaluation weights

## Requirements

- Python 3.15.2 (verified) or Python 3.10+
- Dependencies: `pip install -r requirements.txt`

On this Windows setup, use:

```powershell
py -3.15 -m pip install -r requirements.txt
py -3.15 -m unittest discover tests
py -3.15 main.py
```

## Quick Start

```bash
# Play the game
python main.py

# Run all tests
python -m unittest discover tests

# Train the GA
python -m genetic_algorithm.train --seed 366 --run-id r1

# Random-search baseline
python -m genetic_algorithm.random_search --seed 366

# Run experiments
python -m experiments.simulate --match ai4:ai3 --games 100 --openings randomized --depth 2
python -m experiments.round_robin --games 100 --depth 2
python -m experiments.candidate_quality
python -m experiments.compare --results results/
```

Verified under Python 3.15.2:

```powershell
py -3.15 -m pip install -r requirements.txt
py -3.15 -m unittest discover tests
py -3.15 main.py
py -3.15 -m genetic_algorithm.train --seed 366 --run-id r1 --pop-size 24 --generations 20 --depth 2 --resume --workers 4
py -3.15 -m genetic_algorithm.random_search --seed 366 --budget 480 --depth 2 --workers 4
py -3.15 -m experiments.compare --results results/ --games 50 --base-seed 700000 --depth 2
py -3.15 -m experiments.compare --results results/ --games 50 --base-seed 700000 --depth 2 --matchups ai4_ai3,ai3_ai1
py -3.15 -m experiments.candidate_quality --positions 10 --seed 366 --output results/candidate_quality.csv
py -3.15 -m experiments.compare --opening-mode normal --matchups ai4_ai3,ai3_ai1 --games 50
py -3.15 -m experiments.heldout_comparison --pairs 25
py -3.15 -m experiments.round_robin --pairs 25 --depth 2
py -3.15 -m experiments.ablation --pairs 25 --depth 2
```

## Project Structure

See `docs/PLAN.md` Section 11 for the full folder layout.

## Reproducibility

- Set `PYTHONHASHSEED=0` for experiment and training runs.
- All randomness uses seeded `random.Random` objects.
- See `results/metadata.json` for exact versions and seeds after experiments.

## Phase 7 Results

The 50-game match-up run and corrected paired rerun are stored in `results/`.

- AI 4 vs AI 3: 45 wins, 5 losses, 90% agent-perspective win-score rate across the paired rerun.
- AI 3 vs AI 1: 19 wins, 31 losses, 38% agent-perspective win-score rate.
- Paired permutation result: AI 4 vs AI 3 `p = 0.000030`; AI 3 vs AI 1 `p = 0.179028`.
- Candidate-quality benchmark: 0 misses across 50 sampled positions.

## License

Academic project — not for redistribution.
