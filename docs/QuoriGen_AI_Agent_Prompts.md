# QuoriGen AI: Prompts for VS Code and Antigravity

Works in the agent chat of VS Code or Antigravity (or any coding agent).

## Setup (do once)

1. Create the project folder `QuoriGen_AI/`.
2. Copy the plan into it as `docs/PLAN.md` (file: `QuoriGen_AI_Ultimate_Final_Plan_v5_corrected.md`).
3. Open the folder in VS Code or Antigravity.
4. Paste the **Master Prompt** first. Then paste **one phase prompt at a time**. Do not move on until the tests of that phase pass.

Tip: if the agent supports a rules or instructions file, save the Master Prompt there so it applies to every chat.

---

## Master Prompt (paste first)

```
You are a senior Python engineer helping me build "QuoriGen AI", my CSE366 Artificial Intelligence project: a Quoridor game with BFS, Minimax, Alpha-Beta Pruning and a Genetic Algorithm (GA).

The single source of truth is docs/PLAN.md. Read it fully before writing any code. If this prompt and the plan disagree, follow the plan and tell me about the difference.

Rules you must follow:
1. Build in the order of the plan: rules -> BFS -> playable game -> AI -> GA -> experiments -> report. Do one phase at a time and stop after each phase.
2. Finish the Must tier (Section 19) before any Should or Could item.
3. Write the tests for a phase before or together with the code. Run them (python -m unittest discover tests) and show me the result. Never say a phase is done if a test fails.
4. Follow the folder structure in Section 11 and the GameState definition in Section 10.1. The game/ package must never import Pygame.
5. Use Python 3.10+, type hints, short docstrings, and clear names. Keep code simple.
6. All randomness uses seeded random.Random objects (Section 20.1). No global random, no time-based seeds, no set/dict-order dependence.
7. Search must undo every applied move with try/finally, also when SearchTimeout is raised (Appendix A.1).
8. GA ranking is lexicographic: win_points, then path_adv, then -ind_id (Section 8.2). Keep training, benchmark and held-out opponents and seeds separate (Sections 7.7 and 8.3).
9. Use the paired permutation test for paired experiments (Sections 9.4 and 9.5, Appendix A.9).
10. Do not invent rules or numbers that are not in the plan. If something is unclear, ask me one short question. Do not change the plan.
11. After each phase, reply with: files created, tests passed, what is left, and any risk.

Start by reading docs/PLAN.md and replying with a 10-line summary of the project and the phase list. Do not write code yet.
```

---

## Phase prompts (paste one at a time)

### Phase 0: Project scaffold

```
Phase 0. Read Sections 11, 17, 20 and Appendix B of docs/PLAN.md.
Create the full folder structure with empty modules and docstrings, config.py (Appendix B.1), requirements.txt with pinned versions (pygame, numpy, matplotlib), README.md skeleton, .gitignore, and an empty tests/ package.
Check that "python -m unittest discover tests" runs. Then stop and report.
```

### Phase 1: Game rules (Week 1)

```
Phase 1. Read Sections 3, 10.1 and 12 of docs/PLAN.md.
Implement game/board.py, player.py, rules.py, move.py, game_engine.py:
- 9x9 board, start rows, first mover, 10 walls each, wall anchors and orientation exactly as in Section 3.3.
- Pawn moves, straight and diagonal jumps, blocked jumps (Section 3.4).
- Wall legality: overlap, crossing, out of bounds, no walls left, and the BFS no-blocking check.
- Turn cap draw and threefold repetition draw (Sections 3.5 and 3.6).
- GameState with apply(move) and undo(move), a state hash that includes the current player, and a text serializer.
Write tests: test_rules.py, test_jump.py, test_wall_blocking.py, test_apply_undo.py, test_state_hash.py, test_repetition.py, test_serialization.py. Run them all and report. Stop.
```

### Phase 2: BFS and wall legality

```
Phase 2. Read Sections 4, 5.1 and 6.5 of docs/PLAN.md.
Implement algorithms/bfs.py: shortest distance, shortest path, reachability to the goal row. Path length ignores the opponent pawn (Section 5.1). Use flat arrays or precomputed neighbor tables.
Connect it to the wall legality check. Write test_bfs.py and test_differential.py (fast code vs a slow, obviously correct version on random positions). Run the tests and report. Stop.
```

### Phase 3: Playable Pygame game (Week 2)

```
Phase 3. Read Sections 10.2 and 13 of docs/PLAN.md.
Implement interface/display.py, controls.py, menu.py and main.py: draw the board, pawns, walls and wall counts; click to move; hover to preview a wall and click to place it; key to rotate the wall; highlight legal moves including jumps; red preview and a message for illegal walls; game-over screen with Play Again; menu for Player vs Player, Player vs AI, difficulty and first player.
Player vs Player must work completely now. Leave the AI options as stubs. Write a fuzz test (test_fuzz.py) with thousands of random-playout games. Tell me how to run the game. Stop.
```

### Phase 4: Random AI, AI 1 and the simulator (Week 3)

```
Phase 4. Read Sections 7.1, 7.2, 9.1 and 20.1 of docs/PLAN.md.
Implement agents/random_agent.py and agents/bfs_agent.py exactly as specified, a common Agent interface, and experiments/simulate.py (headless, no Pygame, seeded, with random openings, turn cap and pair_id support). Write test_ai.py: every agent returns a legal move, games finish within the cap, the same seed gives the same game. Run a 100-game AI 1 vs Random test and report the win-score rate. Stop.
```

### Phase 5: Evaluation, move generators, Minimax and Alpha-Beta (Weeks 3-4)

```
Phase 5. Read Sections 5, 6 and 7.3-7.4 and Appendix A.1 of docs/PLAN.md.
Implement algorithms/evaluation.py (agent perspective, fixed w1 = 1, default weights), move_generator.py (complete generator AND candidate generator with cap K and the exact tie-break order of Section 6.2), and search.py (one search with a use_alpha_beta flag, plies as depth, iterative deepening with timeout, node counter).
Use try/finally around every apply/undo exactly as in Appendix A.1.
Implement agents AI 2 and AI 3. Write tests: test_evaluation.py, test_move_generator.py, test_candidate_generator.py, test_search_perspective.py, test_equivalence.py (200+ positions), test_timeout.py (including the check that the full state is unchanged after a forced timeout). Report node counts for AI 2 vs AI 3 at depth 2 and 3. Stop.
```

### Phase 6: Genetic Algorithm (Weeks 4-5)

```
Phase 6. Read Sections 7.7, 8 and Appendices A.3, A.6, A.7 and B.2 of docs/PLAN.md.
First measure the time per game at depth 2 and tell me the real GA cost.
Implement the genetic_algorithm/ package: 3 genes [w2, w3, w4] with w1 = 1, repair rule, lexicographic rank_key, tournament selection, blend crossover, Gaussian mutation, elitism, refinement of the top 6 (16 + 32 games), checkpoints with --resume, spawn-safe multiprocessing, separate training, selection and held-out seed ranges.
Implement the held-out opponents HO-1 and HO-2 (Section 7.7). Save weights.json and a generation log. Implement the equal-budget random-search baseline.
Write test_ga.py and test_determinism.py. Run a SMALL training run first (small population, few generations) to prove the pipeline works, then wait for my approval before the full run. Stop.
```

### Phase 7: Experiments and statistics (Week 6)

```
Phase 7. Read Section 9, Section 19.3 and Appendices A.4, A.5, A.9 and B.3 of docs/PLAN.md.
Implement experiments/compare.py and a stats module: Wilson interval, bootstrap interval, paired permutation test, effect size. Run the match-ups of Section 9.2 with randomized openings, paired seeds for AI 4 vs AI 3 and AI 3 vs AI 1, and write results to results/ in the CSV format of B.3 (including opponent_role and seed_set). Draw graphs: win-rate bars, nodes vs depth, time vs depth, GA fitness per generation. Write test_stats.py and the reproducibility metadata file. Report H1, H2 and H3 honestly, also if they fail. Stop.
```

### Phase 8: README, report help and final check (Weeks 6-7)

```
Phase 8. Read Sections 16, 18, 21 and 22 of docs/PLAN.md.
Finish the README (install, play, test, train the GA, rerun experiments). Check every item of the Final Checklist (Section 18) and list what is done, what is missing and what is risky. Draft the report sections 5 (Results and Analysis) tables from results/. Do not invent any numbers: use only the real CSV results.
```

---

## Helper prompts

**Fix a failing test**

```
Test <name> fails. Read the error, explain the root cause in 3 lines, fix the code (not the test, unless the test is wrong, and say so), run the full test suite, and show the result.
```

**Review before moving on**

```
Review the code of the last phase against docs/PLAN.md. List every place where it differs from the plan, every missing test, and every possible bug (especially apply/undo, sign errors between Player 1 and Player 2, and non-seeded randomness). Do not change code yet. Give me a numbered list ordered by risk.
```

**Slow search**

```
The search is too slow. Profile with cProfile, show the top 5 hotspots, then apply the speed techniques of Sections 6.3 and 6.5 one at a time. After each change run test_equivalence.py and test_differential.py to prove the results did not change. Report the time per move before and after.
```

**Explain for the presentation**

```
Explain <BFS / Minimax / Alpha-Beta / GA> as used in my code in simple words, with one small example from this project, in under 150 words. Point to the exact file and function.
```

---

## Habits that save time

- One phase per chat session. Start a new chat for each phase and paste the Master Prompt again if the agent forgets the rules.
- Use git: commit after every passing phase (`git commit -m "Phase 1 done"`).
- If the agent changes the rules or numbers, say: "Follow docs/PLAN.md. Undo that change."
- Run the tests yourself before you accept a phase.
