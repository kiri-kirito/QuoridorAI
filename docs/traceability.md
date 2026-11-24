# QuoriGen AI Objective Traceability

| Objective | Implementation | Evidence |
|---|---|---|
| 9x9 board and complete rules | `game/` | Rule, jump, blocking, apply/undo, repetition and serialization tests |
| BFS shortest paths | `algorithms/bfs.py` | BFS and differential tests |
| Minimax | `algorithms/search.py`, `agents/minimax_agent.py` | Search-perspective and equivalence tests |
| Alpha-Beta pruning | `algorithms/search.py`, `agents/alphabeta_agent.py` | Equivalence test over 205 sampled positions |
| Genetic Algorithm | `genetic_algorithm/`, `weights.json` | Full GA run log and checkpoint, lexicographic ranking tests |
| AI comparison | `experiments/compare.py`, `experiments/simulate.py` | Phase 7 CSV and graph results |

