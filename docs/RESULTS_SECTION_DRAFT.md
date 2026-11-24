# 5. Results and Analysis

## 5.1 Experimental Setup

Experiments used randomized openings, a depth of 2 plies, candidate move generation, `K = 16`, 50 games per match-up, and Python 3.15.2. The complete run metadata is in `results/metadata.json`.

## 5.2 GA Training

The full GA run used the `full_r1` checkpoint and log. Generation 19 selected a hall-of-fame finalist and final selection chose:

- Weights: `[1.0, 1.0365186840917051, 1.7992753783540456, 2.3754844904695265]`
- Fixed selection result: win-score rate `0.9375` across 48 games.

Held-out benchmark and opponent results are recorded in `weights.json`. These numbers are not paired-permutation results and must not be reported as statistical proof.

## 5.3 Match-up Results

| Match-up | Wins | Draws | Losses | Agent-perspective win-score rate |
|---|---:|---:|---:|---:|
| AI 1 vs Random | 25 | 0 | 25 | 50% |
| AI 2 vs AI 1 | 22 | 0 | 28 | 44% |
| AI 3 vs AI 2 | 24 | 1 | 25 | 49% |
| AI 3 vs AI 1 | 19 | 0 | 31 | 38% |
| AI 4 vs AI 3 | 45 | 0 | 5 | 90% |
| AI 4 vs AI 1 | 26 | 0 | 24 | 52% |
| AI 4 vs Random | 25 | 0 | 25 | 50% |
| AI 4 vs HO-1 | 35 | 0 | 15 | 70% |
| AI 4 vs HO-2 | 23 | 0 | 27 | 46% |

The paired permutation result for AI 4 vs AI 3 was `p = 0.000030`. The paired result for AI 3 vs AI 1 was `p = 0.179028`.

## 5.4 Candidate Generator

The candidate-versus-complete benchmark compared 10 sampled positions and reported 0 missed complete-generator best moves.

## 5.5 Limitations

- The 50-game match-ups are small samples.
- The independent match-up tables use the CSV naming convention; paired results must use the pair unit.
- Random-search baseline, round robin, ablation, playtest, normal openings and backup demo remain unfinished or optional.
- Pygame PvAI menu and background AI worker remain incomplete even though the PvP game and headless agents are implemented.

