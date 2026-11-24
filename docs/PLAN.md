# QuoriGen AI: Ultimate Final Project Plan (v5, corrections applied)

**Course:** CSE366 Artificial Intelligence
**Project:** An intelligent Quoridor game using BFS, Minimax, Alpha-Beta Pruning and a Genetic Algorithm
**Language and tools:** Python 3.10+, Pygame, unittest, NumPy (optional), Matplotlib (graphs)

> This document merges the original project outline, the folder-structure guide, the corrected plan, the v3 fixes addendum, the v5 gap review and the v5 final corrections addendum. Follow it top to bottom: rules, then BFS, then a playable game, then AI, then GA, then experiments, then report. Section 19 says what is required and what is optional (Must / Should / Could), so the size of this plan does not become a risk. Section 25 lists exactly what changed from v3 to v5 and which six final corrections were applied.

---

## Table of Contents

1. Project Summary and Objectives
2. What Was Missing and What Is Fixed
3. Complete Game Rules
4. Algorithms and Their Roles
5. Evaluation Function
6. Making Minimax Fast Enough
7. AI Versions to Compare
8. Genetic Algorithm Design
9. Experiment Design
10. System Architecture
11. Folder Structure
12. Testing Plan
13. User Interface Requirements
14. Build Order, Schedule and Milestones
15. Risks and Mitigation
16. Report Outline
17. Project Management
18. Final Checklist
19. Scope Tiers, Non-goals and Success Criteria
20. Engineering Notes (Determinism, Multiprocessing, Budget, Commands, Debug Tools)
21. Course Alignment and Traceability
22. Presentation and Demo Plan
23. Appendix A: Pseudo-code
24. Appendix B: Config and File Formats
25. Revision Notes (v3 to v5)

---

## 1. Project Summary and Objectives

**Main idea.** Build a playable 9x9 Quoridor game (human vs human, human vs AI) with an AI opponent that moves its pawn and places walls strategically, then measure whether each algorithm really helps.

**Objectives**

1. Implement the 9x9 Quoridor board and the full rule set.
2. Use **BFS** to compute shortest paths and to validate that walls never fully block a player.
3. Use **Minimax** to evaluate future moves.
4. Use **Alpha-Beta Pruning** to cut unnecessary search.
5. Use a **Genetic Algorithm (GA)** to tune the evaluation-function weights offline.
6. Compare AI performance with and without pruning and with and without GA, using repeatable experiments.

**Core principle.** The GA tunes the weights of the evaluation function. It does **not** replace Minimax. Finish a fully playable, fully tested game before writing any AI.

---

## 2. What Was Missing and What Is Fixed

### 2.1 Fixed in the corrected plan (already included)

| Missing part | Fix |
|---|---|
| Game rules incomplete | 10 walls each, 2-cell walls, jump rules, no overlap or crossing, one action per turn |
| Search too slow (about 128 wall spots per turn) | Only test candidate walls, add move ordering (separate full and candidate generators, Section 6.2) |
| Evaluation incomplete | Win/loss scores and a clear rule for how BFS treats pawns |
| AI 1 not defined, no baseline | AI 1 defined, Random AI added |
| GA details missing | Population, generations, mutation, fitness, training depth |
| Weak experiment design | 50-100 games per match-up, swap first player, fixed seed |
| Report numbering wrong | Renumbered 1-9 |
| No headless mode | Simulator so GA and tests run without Pygame |
| No time plan or risks | Schedule and risk table |

### 2.2 Fixed in this final version (new)

| # | Gap found | Fix in this document |
|---|---|---|
| 1 | Deterministic agents make 50-100 games identical | Seeded random tie-breaking and random opening moves (Section 9.1) |
| 2 | No draw or maximum-turn rule | 200-ply cap, recorded as a draw (Section 3.5) |
| 3 | Random AI badly defined (mostly walls) | 50/50 pawn vs wall rule (Section 7.1) |
| 4 | AI 1 wall rule undefined | Exact wall-choice rule (Section 7.2) |
| 5 | GA overfits to AI 1, noisy fitness, unbounded weights | Opponent pool, secondary fitness term, normalization, clamping, fresh seeds, held-out validation (Section 8) |
| 6 | Python speed underestimated | Caching, profiling, time limit, multiprocessing (Section 6) |
| 7 | AI 2 vs AI 3 fairness unproven | Same generator and ordering plus an equivalence test (Section 6.7) |
| 8 | Evaluation perspective unclear | Always the agent's own point of view (Section 5.2) |
| 9 | Only four features | Four core weights first; centrality deferred and defined correctly (Section 5.3) |
| 10 | Rule details missing | Start rows, first mover, crossing definition, blocked jumps (Section 3) |
| 11 | Redundant minimax and alpha_beta files | One search engine with a flag (Section 11) |
| 12 | Missing tests (apply/undo, generator) | Expanded test plan (Section 12) |
| 13 | No statistics | Confidence intervals and binomial test (Section 9.4) |
| 14 | Difficulty levels unmapped | Easy/Medium/Hard mapping (Section 7.6) |
| 15 | UI details missing | UI requirements (Section 13) |
| 16 | No project management or buffer | Git, roles, buffer week (Sections 14 and 17) |

### 2.3 Fixed in v4 (from the v3 fixes addendum)

| # | Gap found | Fix in this document |
|---|---|---|
| 17 | Redundant `w5` and wrong centrality direction | `w5` removed; centrality defined as higher-is-better and deferred (Section 5.3) |
| 18 | MAX/MIN assumed Player 1 is MAX | `maximizing = (current_player == root_agent)` (Sections 5.6, A.1) |
| 19 | Test "no legal move missing" conflicted with candidate walls | Two generators: complete and candidate (Section 6.2) |
| 20 | Candidate generator quality never measured | Candidate-quality experiment (Section 6.4) |
| 21 | Depth unit unclear | Depth defined as plies (Section 6.1) |
| 22 | Timeout behavior undefined | Iterative deepening, last completed depth only (Section 6.6) |
| 23 | Transposition table missing | Optional, validated cache (Section 6.8) |
| 24 | GA fitness not reproducible; population/fitness mismatch bug | Exact fitness definition and corrected loop (Sections 8.2, 8.3, A.3) |
| 25 | Draws treated as binary outcomes in confidence intervals | Wins, draws, losses reported separately; Wilson on decisive games, bootstrap on win-score rate (Section 9.4) |
| 26 | Paired games treated as unrelated | Paired design with shared opening seeds (Section 9.5) |
| 27 | Random openings not separated from normal play | Two experiment groups (Section 9.1) |
| 28 | Alpha-Beta claim too strong with candidate moves | Qualified report wording (Section 6.7) |
| 29 | Turn-cap tiebreak mixed with normal wins | Cap is a draw; reported separately (Section 3.5) |
| 30 | Search could freeze the Pygame window | Background worker with state snapshot (Section 10.2) |
| 31 | Game state not explicitly defined | `GameState` fields and hashing rules (Section 10.1) |
| 32 | Reproducibility records missing | Metadata list and exact dependency versions (Sections 9.7, 17) |

### 2.4 Fixed in v5 (second gap review)

| # | Gap found | Fix in this document |
|---|---|---|
| 33 | No random-search baseline for the GA | Equal-budget random search (Section 8.6) |
| 34 | Python reproducibility traps | Seeded RNG objects, total move ordering, per-worker seeds (Section 20.1) |
| 35 | Candidate generator vaguely specified | Exact specification with cap K and tie-break order (Section 6.2) |
| 36 | Pawn oscillation until the turn cap | Threefold repetition rule (Section 3.6) |
| 37 | Redundant GA search space, degenerate vectors, noise, no checkpoints | `w1` fixed, three genes, repair rule, noise control, checkpoint/resume (Sections 5.4, 8.1, 8.3, A.3) |
| 38 | No success criteria or hypotheses | Criteria and pre-planned hypotheses (Section 19.3) |
| 39 | Original template items dropped (board situations, GA configurations) | Tactical positions and GA sensitivity runs (Sections 9.8, 8.6) |
| 40 | Missing experiments | Round robin, ablation, GA run variance, depth transfer (Sections 8.6, 9.8) |
| 41 | No human playtesting | Playtest protocol (Section 9.8) |
| 42 | Weak debugging and test tools | Serializer, ASCII printer, fuzz and differential tests (Section 20.6) |
| 43 | Endgame, horizon effect, phase weights not discussed | Endgame shortcut and limitations (Sections 5.7, 5.8) |
| 44 | Search enhancements and MCTS not listed | Future Work row (Section 16) |
| 45 | "Successful wall" undefined | Effective-wall metric (Section 9.3) |
| 46 | No performance budget | Node estimate and per-move target (Section 20.3) |
| 47 | Multiprocessing breaks on Windows/macOS | Spawn-safe pattern (Section 20.2, A.6) |
| 48 | No resource plan or run commands | Games, hours and commands (Sections 20.4, 20.5) |
| 49 | No minimum viable project or non-goals | Must / Should / Could tiers (Section 19) |
| 50 | No traceability, template check, AI declaration, related work | Section 21 |
| 51 | No presentation plan | Section 22 |

### 2.5 Fixed by the v5 Final Corrections Addendum

| # | Gap found | Fix in this document |
|---|---|---|
| 52 | A search timeout skipped `state.undo(m)` and could corrupt the game state | `try/finally` around every recursive call; state-restore test (Sections 6.6, 12, A.1) |
| 53 | The claim "0.05 cannot outweigh one win" was mathematically wrong | Lexicographic ranking: win points, then path advantage, then ID (Section 8.2) |
| 54 | A binomial test was used on paired games | Paired permutation test for paired designs; binomial only for independent games (Sections 9.4, 9.5, A.9) |
| 55 | AI 3 default was both a training opponent and an "unseen" opponent | Training, benchmark and held-out opponents listed separately; held-out variants added (Sections 7.7, 8.3) |
| 56 | Normal-opening runs were required in one section and optional in another | Normal openings are optional and exploratory everywhere (Sections 9.1, 9.8, 19) |
| 57 | The 48-game re-evaluation was not used consistently in the GA loop | One fitness value per stage, in prose and pseudocode (Sections 8.6, A.3) |

---

## 3. Complete Game Rules

### 3.1 Board and coordinates

- Board is 9x9. Cells are `(row, col)` with `row 0` at the top and `col 0` at the left.
- **Player 1** starts at `(8, 4)` (bottom middle). Goal: any cell in `row 0`.
- **Player 2** starts at `(0, 4)` (top middle). Goal: any cell in `row 8`.
- Each pawn starts in the middle of its own edge.
- **Player 1 moves first.** In experiments the starting player is swapped (Section 9).

### 3.2 Turn actions

On each turn a player does exactly **one** action:

1. **Move the pawn** one step up, down, left or right, or
2. **Place a wall** (only if walls remain).

Each player has **10 walls**. Pawn moves are blocked by walls and by the board edge.

### 3.3 Walls

- A wall is **2 cells long**, horizontal or vertical, and sits between cells.
- A wall is identified by `(r, c, orientation)` where `(r, c)` is the intersection point, `r, c` in `0..7`. That gives 64 anchors times 2 orientations, or **128 possible wall spots**.
    - Horizontal wall `(r, c, H)` blocks movement between `(r, c)` and `(r+1, c)` and between `(r, c+1)` and `(r+1, c+1)`.
    - Vertical wall `(r, c, V)` blocks movement between `(r, c)` and `(r, c+1)` and between `(r+1, c)` and `(r+1, c+1)`.
- **Illegal wall conditions:**
    - **Overlap:** same orientation and same anchor, or same orientation with adjacent anchors in the same line (they share a half-wall segment).
    - **Crossing:** same anchor, different orientation (same midpoint).
    - **Out of bounds:** any part leaves the board.
    - **Blocking:** after placement, either pawn has **no path** to any of its goal cells (checked with BFS on the walls-only graph).
    - **No walls left.**

### 3.4 Jump rules

- **Straight jump:** if the opponent is directly adjacent and no wall lies between you and them, and no wall or edge lies behind them, you jump to the cell directly behind them.
- **Diagonal jump:** if a wall or the board edge is behind the opponent (or the straight jump is otherwise blocked), you may move diagonally to a cell next to the opponent, provided no wall blocks that sideways move.
- **Both diagonals blocked:** no jump move exists in that direction. The pawn simply cannot move that way.
- A pawn cannot land on the opponent's cell.

### 3.5 Winning, draws and turn cap

- The first pawn to reach any cell on its goal row wins.
- **Turn cap:** the game stops after **200 plies** (100 per player). This is a custom simulation rule, not an official Quoridor rule.
- **A game that reaches the cap is recorded as a draw** (counts 0.5 each in the win-score rate) with `end_reason = turn_cap`.
- Games that end by a pawn reaching its goal are recorded with `end_reason = goal`. **Report capped games separately from goal wins.**
- *Alternative (only if you prefer it):* a shortest-distance tiebreak. If you use it, label the result a **turn-cap tiebreak**, record how many games ended that way, and never merge them with ordinary goal wins without saying so. Pick one approach and use it everywhere.
- The cap is also used in simulation and GA training so no game can run forever.

### 3.6 Repetition rule

Two shallow search agents can shuffle their pawns back and forth until the cap. To keep games meaningful:

- A game is a **draw by repetition** (`end_reason = repetition`) when the same state key (Section 10.1) with the same player to move occurs **three times**.
- Walls are permanent, so repetition is only possible while no wall is placed. Clear the repetition counter every time a wall is placed.
- This is a custom simulation rule, not an official Quoridor rule. Report how many games ended by repetition per match-up.
- Optional: add a small repetition penalty inside the evaluation or search to discourage loops. If you do, document it and test it.

---

## 4. Algorithms and Their Roles

| Algorithm | Role | Priority |
|---|---|---|
| BFS | Shortest path length, route validation for walls | Essential |
| Minimax | Strategic decision making | Main AI |
| Alpha-Beta Pruning | Reduce Minimax search without changing its result | Optimization |
| Genetic Algorithm | Optimize evaluation weights offline | Main optimization |

**Theory to cover in the report:**

- **BFS:** queue-based search, shortest path on an unweighted grid.
- **Minimax:** MAX and MIN players, game tree, evaluation function, depth-limited search.
- **Alpha-Beta:** alpha and beta bounds, branch cutting, why it returns the same value as Minimax, best-case complexity improvement with good move ordering.
- **Genetic Algorithm:** population, fitness, selection, crossover, mutation, elitism, best-weight selection.

---

## 5. Evaluation Function

### 5.1 Formula

```
E(s) = w1 * D_opp  -  w2 * D_AI  +  w3 * W_AI  -  w4 * W_opp
```

- `D_AI`, `D_opp`: shortest path length to goal (BFS) for the agent and its opponent.
- `W_AI`, `W_opp`: walls remaining.
- **Terminal states (agent's perspective):**
    - Agent win: `+WIN_SCORE + remaining_depth`, so faster wins are preferred.
    - Agent loss: `-(WIN_SCORE + remaining_depth)`, so slower losses are preferred.
    - Draw (including a turn-cap draw): `0`, or another explicitly documented neutral value.
    - `WIN_SCORE = 1,000,000`.
- For path length, BFS **ignores the opponent pawn** (simpler and faster). Jumps are only used in real move generation.
- Higher score is better for the agent. **Keep this sign rule identical in every file.**

### 5.2 Perspective rule (important)

The evaluation is always computed **from the point of view of the agent that is searching**, not from the point of view of the player to move. An agent playing as Player 1 and as Player 2 must use the same function with its own and its opponent's data swapped. Write one unit test that evaluates a mirrored position and checks the score is identical. The MAX/MIN rule for the search itself is in Section 5.6.

### 5.3 Features: start with four, add centrality only later

- **First implementation:** use only the four core weights `w1..w4`. `w1` is fixed at 1 (Section 5.4), so the GA chromosome has **three genes**: `[w2, w3, w4]`.
- **Removed:** the earlier optional term `w5 * (D_opp - D_AI)` is **redundant**, because the core formula already contains both path distances. It is not used and is not part of the GA chromosome.
- **Centrality (optional, only after the baseline AI and GA pipeline work):** the earlier definition (distance from the center column, lower is better) would reward moving *away* from the center if added with a positive weight. If you test it, define a score where **higher means better**, for example:

```
Centrality = -abs(col - 4)        # higher (closer to 0) is better
E(s) = w1*D_opp - w2*D_AI + w3*W_AI - w4*W_opp + w5*Centrality
```

Document the exact formula and write a test that checks its direction (a more central pawn must give a higher centrality score).

### 5.4 Weight constraints

Only the **ratios** of weights matter: multiplying all weights by the same constant gives identical play. That would make the GA search space redundant, so:

- **Fix `w1 = 1`** and let the GA evolve only `w2, w3, w4`.
- Clamp every evolved weight to `[0, 10]`.
- **Repair rule for degenerate vectors:** after crossover and mutation enforce `w2 >= 0.1` (an agent that ignores its own path length is not meaningful) and clamp. With `w1 = 1` an all-zero vector cannot occur.
- Report weights as they are stored (already normalized by `w1`).

### 5.5 Default baseline weights

Use a hand-tuned set, for example `[1.0, 1.0, 0.3, 0.3]`, as the weights for AI 3. This gives the GA a fair "before" comparison.

### 5.6 Search perspective (MAX and MIN)

At every search node, whether the node is maximizing is decided by **whose turn it is relative to the root agent**, never by assuming Player 1 is MAX:

```python
maximizing = (state.current_player == root_agent)
```

Pass `root_agent` through the search (or store it in a search context object). The evaluation function always returns a score from the root agent's perspective. Test this with the same agent playing as Player 1 and as Player 2.

### 5.7 Endgame shortcut (optional)

When **both players have no walls left**, nobody can change the paths any more, so the game is a pure race. Ignoring pawn interaction (blocking and jumps), the player to move wins if `D_mover <= D_other`.

- Use this as a fast terminal evaluation in search (return a large win or loss score) instead of searching further.
- Because pawns can still block or jump over each other, treat it as a **heuristic**, not an exact solution. Validate it against full search on about 100 sampled endgames and report the disagreement rate.
- If one side still has walls, do not use the shortcut.

### 5.8 Known limitations of the evaluation (state them in the report)

- **Horizon effect:** a shallow search can make a pointless wall look good because the real consequence lies beyond the depth limit.
- **BFS ignores the opponent pawn,** so distances are approximations near the pawns.
- **Fixed weights in all game phases:** opening and endgame may want different weights. Phase-dependent weights are Future Work.
- **Small feature set:** only path lengths and wall counts. Mobility or blocking-potential features are Future Work.

---

## 6. Making Minimax Fast Enough

### 6.1 Search depth means plies

Depth is counted in **plies (individual actions)**, everywhere: configuration, experiments, GA training and the report.

- Depth 1 = one action.
- Depth 2 = two actions, normally one by each player.
- Depth 3 = three actions.

### 6.2 Two move generators

The earlier plan restricted wall candidates but also required a test that "no legal move is missing". Those two requirements conflict, so use two separate functions:

```python
generate_all_legal_moves(state)    # reference: every legal pawn move and every legal wall
generate_candidate_moves(state)    # faster: strategically selected subset
```

Requirements:

- `generate_all_legal_moves()` returns every legal pawn move and every legal wall placement.
- `generate_candidate_moves()` returns a subset chosen for speed.
- Every candidate move must be legal.
- Every legal pawn move must be in the candidate set.
- Candidate walls may be a subset of all legal walls: walls adjacent to either pawn, or on or next to the opponent's shortest path.

Use the complete generator as the reference for tests and selected benchmark positions. Use the candidate generator for normal fast search.

**Candidate generator specification** (so every team member implements the same thing):

1. **Pawn moves:** all legal pawn moves including jumps (always included).
2. **Reference path:** take the opponent's BFS shortest path. BFS must use a **fixed neighbor order** (up, down, left, right) so the same path is returned every time. Optional variant (measure it in Section 6.4): use the union of **all** shortest paths when several tie.
3. **Wall pool:** every legal wall (both orientations) that blocks a step of that path, plus every legal wall touching the four cells around either pawn.
4. **Scoring and cap:** score each wall in the pool by `(D_opp_after - D_opp) - (D_AI_after - D_AI)`. Keep at most **K walls** (default `K = 16`, configurable). Walls with a negative score are dropped unless fewer than 4 walls remain.
5. **Total order for ties:** sort by score (high to low), then orientation (H before V), then row, then column. The order must never depend on set or dict iteration.
6. If the agent has no walls left, the candidate set is just the pawn moves.

### 6.3 Speed techniques

- **Move ordering:** pawn moves along the shortest path first, then walls that increase the opponent's path the most. Good ordering makes Alpha-Beta cut far more branches.
- **Depth limit:** default depth 2-3 plies. Use **depth 2 during GA training**.
- **Apply/undo** moves instead of copying the whole board at each node.
- **Count nodes** in both Minimax and Alpha-Beta for the comparison.

### 6.4 Measure the quality of the candidate generator

Do not assume that walls near the pawns or on the current shortest path are always enough. Run this experiment:

1. Select representative game states (early, middle, late game).
2. Search each state with **all legal moves** at a manageable depth.
3. Search the same states with **candidate moves**.
4. Compare the selected move and the evaluation score.
5. Record how often candidate generation excludes the best move found with the complete generator.

The candidate generator is a speed/quality trade-off, not a guarantee of finding the best move in the full legal game tree. Report the miss rate in the results.

### 6.5 Python speed plan

Every candidate wall needs BFS legality checks for both pawns at every node. Plan for this from the start:

- **Cache** legality checks and shortest distances keyed by the wall set and pawn position.
- **Profile early** (`cProfile`) and optimize BFS (flat arrays, precomputed neighbor tables, bitmasks if needed).
- **Skip the BFS** for walls that cannot block anything (far from both shortest paths).
- **Multiprocessing** for GA training: evaluate individuals in parallel with `multiprocessing.Pool`.
- Measure the **time per game at depth 2** in Week 4, before designing the GA budget.

### 6.6 Timeout behavior (iterative deepening)

For time-limited play (for example 2 seconds per move in human games):

1. Search depth 1 and save its best move.
2. Continue to depth 2, then 3, and so on while time remains.
3. After each **fully completed** depth, store its best move.
4. If the time limit is reached, return the best move from the **last completed depth**.
5. Never use a partially completed iteration as if it were complete, and always return a legal move.

```python
def choose_move(state, root_agent, time_limit):
    deadline = now() + time_limit
    best_move = first_legal_move(state)          # safe fallback
    depth = 1
    while depth <= MAX_DEPTH:
        try:
            move = search_root(state, depth, root_agent, deadline)   # raises SearchTimeout
        except SearchTimeout:
            break                                 # discard the partial iteration
        best_move = move
        depth += 1
    return best_move
```

**State safety.** `SearchTimeout` can be raised deep inside the tree. Every `state.apply(m)` in `search` and in `search_root` is therefore followed by a `try/finally` that calls `state.undo(m)` (Appendix A.1), so the exception always leaves the state exactly as it was before the search. Do not catch and suppress `SearchTimeout` inside `search`; it must propagate up to `choose_move`. In debug mode, `choose_move` can also assert that the state hash is unchanged after the search.

For fixed-depth experiments (depth 1, 2, 3 comparisons) turn the time limit off so results are not affected by machine speed.

### 6.7 Fair AI 2 vs AI 3 comparison

- AI 2 and AI 3 must use the **same move generator, same ordering and same evaluation**. They differ **only** in pruning.
- Add a test that for many positions (at least 200 sampled from real games) both return the **same minimax score**. Compare scores, not moves, because ties may choose different moves.
- Report nodes, time per move and the node reduction ratio.
- **Report wording.** When candidate generation is enabled, the search is over a restricted tree. Use this sentence:

> Alpha-Beta produces the same minimax score as standard Minimax over the same generated candidate-move search tree, while reducing the number of nodes evaluated.

Do not claim that this proves an optimal move in the complete Quoridor game tree.

### 6.8 Transposition table (optional, later)

Only after basic Minimax and Alpha-Beta are correct, consider caching searched states. An entry holds:

- A reliable state hash/key (Section 10.1).
- The search depth.
- The evaluation score.
- The best move, if available.
- The bound type: exact, lower bound or upper bound.

With Alpha-Beta, **never treat a bound as an exact score**. Validate the cached search against the same search without the table (equal scores on the test positions) before relying on it. This is an optional optimization, not a prerequisite for the first working AI.

---

## 7. AI Versions to Compare

| Version | Algorithms | Behavior |
|---|---|---|
| Random AI | None | Baseline (Section 7.1) |
| AI 1 | BFS | Shortest path plus rule-based walls (Section 7.2) |
| AI 2 | BFS + Minimax | Default weights, no pruning |
| AI 3 | BFS + Minimax + Alpha-Beta | Same result as AI 2 but faster |
| AI 4 | AI 3 + Genetic Algorithm | GA-trained weights loaded from `weights.json` |

### 7.1 Random AI (baseline)

There are roughly 100+ legal walls but only 2-5 pawn moves, so a uniform choice would place walls almost every turn and be a trivial opponent. Define it as:

- With probability **0.5**, move the pawn to a random legal pawn move.
- Otherwise place a random legal wall (if none or no walls left, move the pawn).

### 7.2 AI 1 (BFS strategy)

1. Compute `D_AI` and `D_opp` with BFS.
2. If walls remain and `D_opp < D_AI` (the opponent is strictly closer):
   - Among legal candidate walls, pick the one maximizing `(D_opp_after - D_opp) - (D_AI_after - D_AI)`.
   - Only place it if that gain is at least 1. Break ties randomly (seeded).
3. Otherwise move one step along the shortest path (random seeded tie-break among equal paths).

### 7.3 AI 2 (Minimax)

Depth-limited Minimax with the evaluation function and default weights. Same candidate walls and ordering as AI 3.

### 7.4 AI 3 (Minimax + Alpha-Beta)

Same as AI 2 with Alpha-Beta enabled. Must return the same score as AI 2.

### 7.5 AI 4 (GA-trained)

Same as AI 3 but loads the best weights from `weights.json`.

### 7.6 Difficulty levels (for the menu)

| Level | Agent |
|---|---|
| Easy | Random AI or AI 1 |
| Medium | AI 3, depth 2 |
| Hard | AI 4, depth 3 |

### 7.7 Opponent roles: training, benchmark and held-out

An opponent is "unseen" only if the GA never played against it during training or selection. Keep these lists separate in the code, the report and `weights.json`:

| Role | Opponents | Rule |
|---|---|---|
| **Training pool** | AI 1, AI 3 (default weights) | Used to train the GA and to pick the final weights |
| **Known benchmarks** | AI 3 (default weights), AI 1 | Same opponents as the training pool. Test them on held-out *seeds* only. Never call them "unseen opponents" |
| **Held-out opponent types** | Random AI; **HO-1 "AI 1 Aggressive"**; **HO-2 "AI 3 Path-Only"** | Never used in training, selection or tuning. Only these support a claim about generalizing to unseen opponents |

- **HO-1 (AI 1 Aggressive):** as AI 1 (Section 7.2) but without the condition `D_opp < D_AI`: it places the best available wall whenever the gain is at least 1 and walls remain.
- **HO-2 (AI 3 Path-Only):** AI 3 with fixed hand-set weights `[1.0, 1.0, 0.0, 0.0]`, so it ignores wall counts.
- Both variants are small changes to existing agents. The Random AI alone is a weak test, so evaluate at least one of HO-1 or HO-2 if you want to make a generalization claim.

---

## 8. Genetic Algorithm Design

### 8.1 Settings

| Item | Value |
|---|---|
| Individual | Weight list `[w2, w3, w4]` (`w1` fixed at 1, so three genes) |
| Population size | 24 (range 20-30) |
| Generations | 20 (range 15-30), with early stop after 5 generations without improvement |
| Games per individual | 16 (range 10-20), half as first player |
| Training depth | 2 plies, headless, no GUI |
| Selection | Tournament (size 3) plus elitism (keep top 2) |
| Crossover | Blend crossover (BLX-0.5) or one-point |
| Mutation | Gaussian noise (sigma about 10% of range), per-gene rate 10-20% |
| Constraints | Clamp each weight to `[0, 10]`; enforce `w2 >= 0.1` (Section 5.4) |
| Output | Best weights in `weights.json` plus a log of every generation |

### 8.2 Fitness and ranking (exact definition)

Rank candidates **lexicographically**. The win score is the primary key. Path advantage only breaks exact ties, so it can never lift a candidate above one with a better win score.

```
win_points     = 2 * wins + draws                  # integer half-points, so no floating-point error
win_score_rate = win_points / (2 * total_games)    # the number that is reported and stored

path_adv_game  = clip(D_opp_end - D_AI_end, -10, +10) / 10     # one value per game, in [-1, +1]
path_adv       = mean(path_adv_game over all games)

rank_key = (win_points, path_adv, -ind_id)         # larger is better, compared left to right
```

**Ranking rule (used everywhere in the GA):**

1. Higher `win_points` ranks higher.
2. If `win_points` are equal, higher `path_adv` ranks higher (treat values within `1e-9` as equal).
3. If both are equal, the lower `ind_id` ranks higher. `ind_id` is a stable integer given to each individual when it is created, so the final tie-break is deterministic.

Notes:

- `D_AI_end`, `D_opp_end` are the BFS distances at the final position of each game (0 for the player who reached the goal).
- Only compare `rank_key` values that were produced under the **same conditions** (same number of games, opponents and seeds). A 16-game value and a 48-game value are never compared with each other (Section 8.6).
- **No game-length term in the first version.** A short loss is not a good outcome. Add a length term later only if its behavior is explicitly defined and tested, and then reward only faster **wins**, never faster losses.
- The clip range of 10 is a suggested default. Fix it before training and record it in `weights.json`.
- **Why not one weighted formula?** The earlier text claimed that `fitness = win_score_rate + 0.05 * path_adv` could not outrank a whole win. That is wrong: `0.05 * path_adv` can differ by `0.10` between two candidates, and one win in 16 games is only `1/16 = 0.0625` (a draw is `0.03125`). If you still prefer a single weighted formula, the path coefficient `c` must satisfy `2c < 0.5 / N`. For `N = 16` games with half-point draws that means `c < 0.015625` (with `path_adv` in `[-1, +1]`). Lexicographic ranking is preferred because it is easier to explain and to verify with a test.

### 8.3 Fair comparison, no overfitting, and the corrected GA loop

- **Opponent roles (details in Section 7.7).** Training pool: AI 1 and AI 3 (default weights). Known benchmarks: the same two opponents, tested on held-out seeds only. Held-out opponent types: Random AI, HO-1 and HO-2, never used in training, selection or tuning.
- **Same conditions within a generation:** every individual in one generation plays the same opponents and the same seed set.
- **Fresh seeds across generations** are allowed, but rank values from different seed sets are **not comparable with each other**. Re-evaluate the elites on the new seed set before comparing them with new individuals.
- **Three separate seed sets**, taken from disjoint ranges in `config.py` (a test checks that the ranges do not overlap):
    1. *Training seeds* (new each generation) used to rank individuals.
    2. *Selection seeds* (fixed) used once at the end to choose the final best weights from the best-of-generation candidates, so values from different generations can be compared fairly.
    3. *Held-out validation seeds* never used for training or selection, used only for the final report.
- **Two separate held-out reports**, both on the held-out seeds:
    1. *Unseen seeds, known opponents:* AI 3 (default) and AI 1. This tests performance on new conditions.
    2. *Unseen seeds, unseen opponent types:* Random AI, HO-1, HO-2. Only this table supports a claim that the GA weights generalize to other opponents.
- **Fix the population/fitness bug.** The results list belongs to the *old* population. After creating `elites + children` it must not be paired with the new individuals. Track the best individual separately each generation, and evaluate any new population before associating results with its members. Every result must stay tied to the exact individual and evaluation conditions that produced it. The corrected loop is in Appendix A.3.
- Compare against **AI 3 with default weights** so "GA helps" has a fair baseline.

### 8.4 Cost estimate

Per generation: 24 individuals x 16 games = 384 games, plus the refinement of the top 6 with 32 extra games each = 192 games (Section 8.6), so **576 games per generation**. Over 20 generations that is **11,520 games**. The final selection adds about 44 candidates x 48 games, roughly 2,100 games. Total: about **13,600 games**. At 2 seconds per game that is about 7.6 hours on one core, and about 1.9 hours on 4 cores with `multiprocessing`. Measure real game time first, then reduce population, generations or games per individual if needed. Running overnight is acceptable.

### 8.5 Expected honest outcome

If the GA shows no improvement, report it honestly and discuss why (only 3 free weights, noisy fitness, strong default weights).

### 8.6 Noise control, checkpoints, baselines and extra GA experiments

**Noise.** With 16 games per individual the standard error of a win rate near 50% is about `sqrt(0.25 / 16) = 0.125`. Two individuals must differ by a lot before the ranking is reliable. Mitigations:

- All individuals in a generation play the **same seeds** (already required).
- Re-evaluate only the **top 6** of each generation with **48 games in total** (their original 16 games plus **32 new games** on separate refinement seeds, the same for all six) before choosing the elites and the generation's best (the loop in Appendix A.3).
- Use more games for the final selection (Section 8.3 selection seeds).

**Which fitness value is used where.** The refinement reorders only the six refined candidates, which are compared with each other under identical conditions. It does not replace the 16-game values used for parent selection, because mixing 48-game values with 16-game values would compare candidates under different noise levels.

| Stage | Value used for ranking | Games and seeds |
|---|---|---|
| 1. Population evaluation (each generation) | `rank_key` from 16 games | Training seeds of that generation, same for every individual |
| 2. Tournament parent selection | The same 16-game `rank_key` for **every** individual (refined values are not mixed in) | As in stage 1 |
| 3. Elite choice and hall of fame (within a generation) | 48-game `rank_key`, **top 6 only** | Original 16 games + 32 new games on refinement seeds, identical for all six |
| 4. Final candidate selection | 48-game `rank_key`, all candidates | `SELECTION_SEEDS`, fixed |
| 5. Final held-out reporting | `win_score_rate` plus the statistics of Section 9.4 | `HELDOUT_SEEDS`, never used for any choice |

Store the refined result in its own field. It never overwrites the 16-game result of the same individual.

**Checkpointing.** Save a checkpoint after every generation (population, fitness, generation number, RNG state, run id) to `checkpoints/`. `train.py --resume` must continue from the last checkpoint, so a crash at hour 3 does not lose the run.

**Baselines and extra experiments:**

1. **Random-search baseline (Should).** Sample the same number of random weight vectors as the GA evaluated (same game budget, same opponents, same seeds), keep the best by the same fitness, and compare it with the GA result on the held-out seeds. This shows whether the *GA* helped or whether *any* tuning would have.
2. **Independent GA runs (Could).** Run 3-5 GA runs with different master seeds. Report whether the weight ratios converge and how much the final win rates vary.
3. **Sensitivity (Could).** Compare population 12 vs 24 and mutation rate 5% vs 15%. This covers the original template's "different GA configurations".
4. **Depth transfer (Could).** Weights trained at depth 2 are tested at depth 3 against AI 3 (default weights) at depth 3.


---

## 9. Experiment Design

### 9.1 Opening groups: randomized (primary) and normal (optional)

Deterministic agents would replay the same game every time, so variety is needed. Random opening moves are not chosen by the tested AI, so the two kinds of opening are kept apart and labeled in the CSV and the report:

1. **Randomized openings (primary, required):** the first 2 plies per side (4 plies total) are seeded random legal pawn moves. Ties among equal-score moves are broken with the seeded RNG. All Must and Should match-ups, GA training and the planned hypotheses H1-H3 use this group.
2. **Normal openings (optional, exploratory, Could tier):** the agents choose every action from the first move. Variety comes only from seeded tie-breaking. Run this group only if time allows. Label its results as exploratory. No hypothesis, success criterion or "project complete" decision depends on it.

Use one master seed per experiment and a per-game seed derived from it (`seed + game_index`). Log all seeds in the CSV. GA training uses randomized openings for variety.

### 9.2 Match-ups

- AI 1 vs Random, AI 2 vs AI 1, AI 3 vs AI 2 (equivalence and speed), AI 3 vs AI 1, **AI 4 vs AI 3 (default weights)**, AI 4 vs AI 1, AI 4 vs Random, AI 4 vs HO-1, AI 4 vs HO-2.
- Mark every match-up in the CSV as `benchmark` (opponent was in the training pool) or `heldout` (opponent type never used in training), and run all of them on held-out or experiment seeds, never on training seeds.
- Run the key comparisons (AI 4 vs AI 3, AI 3 vs AI 1) as **paired experiments** (Section 9.5). Other match-ups may be independent games.
- **50-100 games per match-up**, with the starting player swapped in half of the games because the first player has an advantage.

### 9.3 Metrics

- Wins, draws and losses; win-score rate; average time per move; nodes explored; walls placed; average game length.
- **Effective walls:** a wall is *effective* when it raises the opponent's shortest path by more than it raises the agent's own (`(D_opp_after - D_opp) - (D_AI_after - D_AI) >= 1`). Report walls placed and the fraction that were effective. This replaces the vague "successful wall placement".
- Games ended by `turn_cap` and by `repetition` (reported separately from goal wins).
- Results at **depth 1, 2 and 3 plies**.
- Node comparison for Minimax vs Alpha-Beta on the **same fixed set of positions** (at least 50).
- Candidate-generator miss rate (Section 6.4).
- Save everything to CSV in `results/` and draw graphs (win-rate bars, nodes vs depth, time vs depth, GA fitness per generation).

### 9.4 Statistics: match the test to the experiment design

Score every game from the point of view of the agent named first: win = 1, draw = 0.5, loss = 0. Draws scored as 0.5 are not binary outcomes, so the right test depends on how the games are organized.

**For every match-up report:**

- Wins, draws and losses (separately), and the number of games.
- Win-score rate = `(wins + 0.5 * draws) / total_games`.
- The number of **decisive** games (wins + losses) and the draw count.
- Games ended by `turn_cap` or `repetition`, separately from goal wins.

**A. Paired experiments (the default for key claims such as H1 and H3).** A pair is two games with the same opening seed and swapped starting players (shared `pair_id`, Section 9.5). The two games of a pair are not independent, so the **pair** is the unit of analysis.

- Pair score of agent A: `(score of game 1 + score of game 2) / 2`, which is one of 0, 0.25, 0.5, 0.75, 1.
- Difference per pair: `d_i = pair score of A - 0.5` (positive means A did better).
- Test: **paired permutation (sign-flip) test** on the `d_i`. Under "no difference" each `d_i` is as likely to be `+d_i` as `-d_i`. Use the exact test for up to 20 pairs and at least 100,000 seeded random sign flips above that (Appendix A.9).
- Report: number of pairs; wins, draws, losses over all games; mean score (= win-score rate); the mean of `d_i` as the effect size; a **bootstrap 95% interval** (resample pairs); the p-value; and one sentence saying why the paired test matches the design.
- Do **not** run a binomial test on the individual games of a paired experiment.

**B. Independent experiments (games not matched into pairs, for example exploratory match-ups).**

- **Win rate among decisive games** = `wins / (wins + losses)`: use a 95% **Wilson interval** and show the number of decisive games next to it. Draws are excluded from this calculation, so report the draw count next to it.
- **Win-score rate with half-points for draws:** use a **bootstrap 95% interval** (resample the games), or report it descriptively. Do not present it as a standard binomial Wilson interval.
- For a key claim in an independent experiment, a binomial (sign) test on decisive games against 50% is allowed.

In both cases, if the interval includes no effect (0 for `d_i`, 50% for a rate), say the difference is not significant. Only H1-H3 are primary tests; everything else is exploratory (Section 9.9).

### 9.5 Paired comparisons (how to run them)

For important comparisons such as AI 4 vs AI 3 and AI 3 vs AI 1:

- Use the **same opening seeds** for both agents.
- **Swap the starting player** within each pair of games.
- Keep the same opponent and all other conditions.
- Store each game's result with a `pair_id` so the paired outcomes can be analyzed (Section 9.4, case A). Count pairs won, drawn and lost by each agent as a descriptive summary.
- Plan at least 25-50 pairs (50-100 games) for each key comparison.

Do not treat deliberately matched games as unrelated observations, and do not describe an independent binomial test as the analysis of paired outcomes.

### 9.6 Questions the report must answer

1. Does Alpha-Beta reduce nodes and time while giving the same minimax score (over the same candidate tree)?
2. How often does the candidate generator miss the best move?
3. Does the GA raise the win rate (a) on unseen seeds against the known benchmark AI 3 (default weights), and (b) against held-out opponent types (Random AI, HO-1, HO-2), using randomized openings?
4. How do depth (in plies) and wall usage affect results?
5. Does the GA beat an equal-budget random-search baseline (Section 8.6)?
6. What limits were observed?

### 9.7 Reproducibility record

Save in the README or in a metadata file next to the results:

- Python version, operating system, CPU model and core count, number of worker processes, exact dependency versions, git commit hash.
- Search depth (plies) and time limit (experiments use fixed depth with no time limit).
- Master seed and per-game seeds; `PYTHONHASHSEED` value (Section 20.1).
- Whether candidate or complete move generation was used, and the value of `K`.
- Whether openings were randomized.
- GA training, selection and held-out validation seed sets, and the GA run id.

### 9.8 Additional experiments

| Experiment | What to do | Tier |
|---|---|---|
| **Tactical positions** (the template's "different board situations") | 10-20 hand-made positions saved with the serializer (Section 20.6): win in one move, must-block, forced jump, avoid self-blocking walls, wall-legality traps. Each has an expected move or an acceptable set. AI 1-4 should pass them. | Should |
| **Round robin** | All five agents at fixed depth 2, 100 games per pair (50 per colour). Report a win-score matrix and an overall ranking. | Should |
| **Evaluation ablation** | AI 3 with one weight set to 0 at a time (and the full default) against AI 3 default. Shows what each term contributes. | Should |
| **Human playtest** | 3-5 classmates each play Easy, Medium and Hard once. Record result, perceived difficulty (1-5) and UI problems. Check that perceived difficulty increases. Report as anecdotal, not statistical; keep players anonymous. | Should |
| **Opening groups** | Run the main match-ups with randomized openings (primary). Repeat them with normal openings only if time allows, and report that as exploratory (Section 9.1). | Should (randomized), Could (normal, exploratory) |

### 9.9 Planned hypotheses

State the main hypotheses before running experiments (Section 19.3). Treat every other comparison as **exploratory** and say so. This includes all normal-opening results. This avoids presenting a lucky result among many match-ups as a finding.

---

## 10. System Architecture

```
User Interface (Pygame display, controls, menu, AI worker)
        |
Quoridor Game Engine (board, rules, legal moves, win detection)
        |
BFS Pathfinding (shortest path, wall validation)
        |
Minimax + Alpha-Beta (move generators, ordering, evaluation)
        |
Genetic Algorithm (offline training -> weights.json)
```

The GA runs in a separate training phase. The AI loads the optimized weights during normal play. Experiments run through the headless simulator, with no Pygame.

### 10.1 Explicit game-state definition

A complete search state contains at least:

```python
class GameState:
    p1_position
    p2_position
    walls              # set or bitmask of placed walls
    p1_walls_left
    p2_walls_left
    current_player
    game_status        # ongoing, p1_won, p2_won, draw
    ply_count
```

Design decision: `move_history` is stored by the game engine or UI, **not** inside the state used by search.

Rules:

- **Apply/undo restores every search-relevant field**, including `current_player`, `game_status`, wall counts and `ply_count`.
- The **state hash** includes every field that can affect legal moves or evaluation: both positions, the wall set, both wall counts, `current_player` and `game_status`. Include `ply_count` if the turn cap is checked inside search; otherwise document that it is excluded.
- A Zobrist-style hash (XOR of random keys, updated incrementally in apply/undo) is a good fast choice.
- Test that the hash changes when a search-relevant field changes and returns to its original value after apply then undo.

### 10.2 Keeping Pygame responsive during AI search

Do not run a long search directly inside the Pygame event loop, or the window will freeze.

- Run the search in a **background worker** and keep the event loop running.
- Show an **"AI thinking..."** indicator.
- **Block user actions** that would change the game state while the AI searches.
- Pass the worker a **stable snapshot (copy) of the state**. The worker must never mutate the live game state.
- Return the chosen move to the main loop, then **validate it against the current state** before applying it.
- Handle timeout, worker failure and game cancellation (for example the player pressing Back or closing the window) safely: fall back to the last completed iteration's move or any legal move.
- **Practical note:** Python threads share the GIL, so a heavy search in a `threading.Thread` can still make the UI stutter. Prefer a separate process (`multiprocessing.Process` with a queue) or keep the search short with the time limit from Section 6.6. Test responsiveness at the deepest setting you offer.

---

## 11. Folder Structure

```
QuoriGen_AI/
  game/
    board.py             # 9x9 board
    state.py             # GameState fields and state hash (Section 10.1)
    rules.py             # pawn moves, jumps, wall legality
    player.py            # player and pawn info
    game_engine.py       # turns, win/draw detection, turn cap, repetition, move history
    move.py              # Move and Wall classes, apply and undo
  algorithms/
    bfs.py               # shortest path, reachability (fixed neighbor order)
    search.py            # Minimax, use_alpha_beta flag, node counter, root_agent, iterative deepening
    evaluation.py        # evaluation function, weights, endgame shortcut (optional)
    move_generator.py    # generate_all_legal_moves, generate_candidate_moves, move ordering
    transposition.py     # optional, added only after search is correct
  agents/
    random_agent.py      # baseline
    bfs_agent.py         # AI 1
    minimax_agent.py     # AI 2 (use_alpha_beta=False)
    alphabeta_agent.py   # AI 3 (use_alpha_beta=True)
    ga_agent.py          # AI 4, loads weights.json
  genetic_algorithm/
    population.py, fitness.py, selection.py,
    crossover.py, mutation.py, train.py        # train.py supports --resume
    random_search.py     # equal-budget random-search baseline
  interface/
    display.py, controls.py, menu.py   # PvP, PvAI, difficulty, AI-vs-AI spectator mode
    ai_worker.py                       # background AI search, state snapshot
  experiments/
    simulate.py            # headless AI vs AI games
    compare.py             # win/draw/loss, time, nodes, statistics
    candidate_quality.py   # candidate vs complete generator (Section 6.4)
    round_robin.py         # all agents against each other
    ablation.py            # one evaluation term removed at a time
  tools/
    serialize.py           # state <-> text, used by tests and bug reports
    ascii_board.py         # print a state in the terminal
  data/
    tactical_positions.json
    benchmark_positions.json
  checkpoints/             # GA checkpoints
  results/                 # CSV logs, graphs, metadata
  docs/                    # traceability table, AI-assistance declaration, playtest notes
  weights.json             # best GA weights
  tests/
    test_rules.py, test_bfs.py, test_jump.py, test_wall_blocking.py,
    test_apply_undo.py, test_state_hash.py, test_serialization.py,
    test_move_generator.py, test_candidate_generator.py,
    test_evaluation.py, test_search_perspective.py, test_equivalence.py,
    test_timeout.py, test_repetition.py, test_endgame.py,
    test_tactical.py, test_fuzz.py, test_differential.py,
    test_ga.py, test_determinism.py, test_ai.py,
    test_transposition.py   # only if implemented
  main.py, config.py, requirements.txt, README.md
```

**Design decision:** `search.py` contains one search routine with a `use_alpha_beta` flag. This replaces the earlier separate `minimax.py` and `alpha_beta.py`, so AI 2 and AI 3 differ only by that flag and the comparison is fair. If your course wants a separate `alpha_beta.py`, keep it as a thin wrapper.

**Dependency flow:** `main.py` -> `interface/` -> `game/` -> `algorithms/` -> `genetic_algorithm/`. The `game/` package must not import Pygame, so it works headless.

---

## 12. Testing Plan

Write the rule tests **before** the AI.

| Test file | What it checks |
|---|---|
| `test_rules.py` | Pawn moves, edges, one action per turn, wall count, win detection, turn cap draw |
| `test_jump.py` | Straight jump, diagonal jump, edge behind opponent, both diagonals blocked |
| `test_wall_blocking.py` | Overlap, crossing, out of bounds, wall that blocks every path is rejected |
| `test_bfs.py` | Shortest path on empty board, with walls, unreachable goal |
| `test_apply_undo.py` | State (positions, walls, counts, current player, status, ply count) identical after apply then undo, over thousands of random moves |
| `test_state_hash.py` | Hash changes when any search-relevant field changes; returns to the original value after apply then undo; current player is part of the key |
| `test_move_generator.py` | **Complete generator** contains every legal pawn move and wall |
| `test_candidate_generator.py` | Every candidate move is legal; every legal pawn move is included; candidate walls are a subset of all legal walls; **quality benchmark** measures missed best moves against complete generation |
| `test_evaluation.py` | Sign rule, mirrored position gives the same score, terminal and draw scores, centrality direction (if used) |
| `test_search_perspective.py` | MAX/MIN follows `root_agent` and `current_player`; same agent as Player 1 and Player 2 behaves consistently |
| `test_equivalence.py` | AI 2 and AI 3 return the same minimax score on 200+ sampled positions over the same candidate tree |
| `test_timeout.py` | Returns a legal move from the last completed depth; never uses a partial iteration. **After a forced `SearchTimeout` at several depths and tree positions, the complete state (pawn positions, walls, wall counts, current player, game status, ply count, repetition counters, state hash) is identical to the state before the search** |
| `test_transposition.py` (if implemented) | Cached and uncached search return equivalent scores |
| `test_ai.py` | Every agent always returns a legal move; games finish within the turn cap; same seed gives the same game |
| UI responsiveness check | The window stays responsive while the AI searches (manual or scripted check) |
| `test_repetition.py` | Third occurrence of a state with the same player to move ends the game as a draw; counter resets after a wall |
| `test_endgame.py` (if implemented) | Shortcut agrees with full search on sampled endgames; disagreement rate recorded |
| `test_tactical.py` | Every agent finds the expected move in the hand-made tactical positions (win in one, must-block, forced jump) |
| `test_serialization.py` | State to text and back gives an identical state and hash |
| `test_fuzz.py` | Thousands of random-playout games never crash, never reach an illegal state and always end |
| `test_differential.py` | The fast BFS and wall-legality code agree with a slow, obviously correct version on random positions |
| `test_ga.py` | Crossover and mutation keep weights in range, `w1` stays 1, `w2 >= 0.1`, resume from checkpoint continues correctly. **`rank_key` never ranks a lower `win_points` above a higher one, even with the largest possible `path_adv` difference; the ID tie-break is deterministic; training, selection and held-out seed ranges are disjoint; held-out opponent types never appear in the training pool** |
| `test_determinism.py` | Same seed gives identical results twice, also across worker processes (timings excluded) |
| `test_stats.py` | Paired permutation test: all-positive differences give a small p-value, symmetric differences give a p-value near 1, the same seed gives the same p-value; pair scores are built correctly from `pair_id`; Wilson and bootstrap helpers match known values |

Run all tests with `python -m unittest discover tests`.

---

## 13. User Interface Requirements

- Draw the 9x9 board, both pawns, placed walls and wall counts.
- Mouse: click a highlighted cell to move; hover between cells to **preview a wall**, click to place; keyboard shortcut to toggle wall orientation.
- **Highlight legal moves** including jumps.
- **Illegal-move feedback** (for example a red wall preview and a short message "this wall blocks the path").
- **"AI thinking..."** indicator, with the per-move time limit; the window stays responsive and user input is blocked while the AI searches (Section 10.2).
- **Game-over screen** with the winner, turn count and a Play Again button.
- **Menu:** Player vs Player, Player vs AI, difficulty (Easy/Medium/Hard), who moves first.

---

## 14. Build Order, Schedule and Milestones

Total: **7 weeks** (6 weeks of work plus a **buffer week**, because GA training often slips).

| Step | Work | Files | Time | Done when |
|---|---|---|---|---|
| 1 | Board, players, full rules (jumps, walls, apply/undo), state hash, repetition rule, serializer and ASCII printer | `board.py`, `state.py`, `player.py`, `rules.py`, `move.py`, `game_engine.py`, `tools/` | Week 1 | Rule, jump, apply/undo, hash and serialization tests pass |
| 2 | BFS and wall-blocking check | `bfs.py` | Week 1-2 | BFS and blocking tests pass |
| 3 | Playable Pygame game (human vs human) | `display.py`, `controls.py`, `menu.py`, `main.py` | Week 2 | A full manual game can be played and finished |
| 4 | Random AI and BFS AI (AI 1) | `random_agent.py`, `bfs_agent.py` | Week 3 | Both finish games within the turn cap |
| 5 | Evaluation, both move generators, Minimax (AI 2), Alpha-Beta (AI 3), iterative deepening, AI worker in the GUI | `evaluation.py`, `move_generator.py`, `search.py`, `ai_worker.py` | Week 3-4 | Perspective, generator and equivalence tests pass; node counts logged; UI stays responsive |
| 6 | Headless simulator, speed measurement, tactical positions, success criteria fixed, GA training with checkpoints (AI 4), random-search baseline | `simulate.py`, GA files, `random_search.py` | Week 4-5 | `weights.json` produced; GA log and checkpoints saved; criteria and hypotheses written down before experiments |
| 7 | Experiments, round robin, ablation, playtest, statistics, graphs | `compare.py`, `round_robin.py`, `ablation.py`, `results/` | Week 6 | CSVs and graphs for every required match-up |
| 8 | Report, slides, demo script, backup video, final testing | Report, slides, `docs/` | Week 6-7 | Report and demo ready; traceability table complete |
| Buffer | Fix slips, rerun GA if needed | | Week 7 | |

**Main advice:** finish a fully playable game first. Add the AI only after the rules are tested. This avoids debugging rules and algorithms at the same time.

### 14.1 Implementation priority

Do not implement every optimization at once. Apply the corrections in this order:

1. Game state and search-player perspective (`root_agent`).
2. Four-feature evaluation function.
3. Complete vs candidate move generators.
4. Correct GA fitness and population/fitness association.
5. Turn-cap outcome and experiment statistics.
6. Iterative-deepening timeout.
7. Responsive Pygame AI worker.
8. Transposition table, only after the basic search is correct (optional stretch goal in Week 5).
9. Expanded tests and reproducibility records.

First finish and test the rules, BFS and the basic playable game. Then implement Minimax, Alpha-Beta and the GA, in that order.

---

## 15. Risks and Mitigation

| Risk | How to handle |
|---|---|
| Search is too slow | Candidate walls, move ordering, caching, lower depth, time limit |
| Illegal wall or jump bugs | Write rule tests first, finish a manual game before AI |
| Undo bugs corrupt the state | `test_apply_undo.py` with random move sequences |
| Games repeat or never end | Seeded randomness, random openings, 200-ply cap |
| GA takes too long | Depth 2, fewer games per individual, multiprocessing, run overnight |
| GA overfits or shows no improvement | Opponent pool, fresh seeds, held-out validation; report honestly |
| Sign errors between Player 1 and 2 | Agent-perspective evaluation and the mirrored-position test |
| Schedule slip | Buffer week, weekly milestones |
| Candidate walls miss the best move | Measure the miss rate (Section 6.4); widen the candidate rule if needed |
| Cached search gives wrong scores | Make the transposition table optional; validate against the uncached search |
| UI freezes during search | Background worker or process, state snapshot, time limit |
| GA fitness values mixed across generations | Keep fitness tied to its individual and seed set; use a fixed selection seed set at the end |
| Pawn oscillation until the turn cap | Threefold repetition rule; report repetition draws |
| Results differ between runs | Seeded RNG objects, total move ordering, fixed `PYTHONHASHSEED` (Section 20.1) |
| Multiprocessing fails on Windows or macOS | Spawn-safe pattern (Section 20.2) |
| GA run crashes late | Checkpoint every generation and `--resume` |
| GA ranking is noise | Same seeds in a generation, top-6 re-evaluation, more games at the end |
| Plan is too big for the schedule | Must / Should / Could tiers (Section 19) |
| Live demo fails | Saved positions, spectator mode, recorded backup video (Section 22) |

---

## 16. Report Outline

Numbered 1-9 with sub-sections `x.y`. Match the final numbering to your course template.

| No. | Section | Contents |
|---|---|---|
| 1 | Abstract | Quoridor, problem, algorithms, main results |
| 2 | Introduction | AI in games, Quoridor overview, problem definition, goals, scope |
| 3 | Theoretical Background | 3.1 BFS, 3.2 Minimax, 3.3 Alpha-Beta, 3.4 Genetic Algorithm |
| 4 | Methodology and Implementation | 4.1 Game environment, 4.2 Rule implementation, 4.3 AI development, 4.4 Evaluation function, 4.5 Tools (Python, Pygame) |
| 5 | Results and Analysis | 5.1 Experimental setup, 5.2 Performance evaluation, 5.3 Comparison of AI versions, 5.4 Discussion |
| 6 | Conclusion | Summary, how algorithms work together, objectives met |
| 7 | Future Work | Better search (transposition tables, killer-move and history heuristics, aspiration windows), Monte Carlo Tree Search as a comparison, phase-dependent weights, extra evaluation features, improved GA, online play, better GUI |
| 8 | References | AI textbook, research papers (BFS, Minimax, GA), Quoridor rules, **related Quoridor AI work you found and read** (cite it; do not copy code without checking its licence), Python and Pygame docs |
| 9 | Appendix | Source code, key snippets, screenshots, extra results, AI-assistance declaration (if your course requires it), reproducibility record |

**Results section checklist:** setup (seeds, games, hardware, reproducibility record), wins/draws/losses tables with the correct confidence intervals, turn-cap games reported separately, randomized openings (normal openings only if run, labeled exploratory), graphs, depth study in plies, Alpha-Beta node and time reduction with the qualified wording (Section 6.7), candidate-generator miss rate, GA fitness curve, before/after GA comparison on held-out seeds, limitations.

---

## 17. Project Management

- Use **git** from day one. Commit after each passing test group; tag each milestone.
- Pin the **exact versions you actually installed and tested** in `requirements.txt` (check with `pip freeze`); do not leave placeholders such as `pygame==2.x`.
- Keep the reproducibility record from Section 9.7 in the README or results metadata.
- Assign roles if working in a team: rules and engine, AI search, GA and experiments, UI, report.
- Keep a `README.md` with install steps, how to play, how to run tests, how to train the GA and how to rerun experiments.
- Hold a short weekly check against the milestone table.
- Keep an **AI-assistance declaration** in `docs/` and the report appendix if your course requires one (see Section 21). Make sure every team member can explain every algorithm.
- Optional engineering extras (Could tier): continuous integration that runs the tests, a linter and type hints, move history with a simple notation, save and load games, undo for human players, colorblind-safe colours.

---

## 18. Final Checklist

- [ ] All rules implemented: start rows, first mover, walls, crossing, jumps, blocked jumps, turn-cap draw, repetition draw
- [ ] `GameState` defined; apply/undo, state-hash and serialization tests pass
- [ ] Rule, jump, blocking, BFS, generator, evaluation and perspective tests pass; fuzz and differential tests pass
- [ ] Complete and candidate move generators both exist, the candidate rule follows Section 6.2, and the miss rate is measured
- [ ] Tactical positions pass for every agent
- [ ] Manual game playable in Pygame with previews and feedback; UI stays responsive during AI search
- [ ] Random AI and AI 1 clearly defined and working
- [ ] AI 2 and AI 3 return identical scores (equivalence test)
- [ ] Iterative-deepening timeout returns a legal move from the last completed depth, and every applied move is undone with `try/finally` (a test confirms the state is unchanged after a forced timeout)
- [ ] Randomized-opening experiments run (primary); the normal-opening group, if run, is labeled optional and exploratory
- [ ] Headless simulator works without Pygame; same seed gives the same results
- [ ] GA uses `w1 = 1` and three genes, lexicographic ranking (win points, then path advantage, then ID), the fitness stages of Section 8.6, opponent pool, repair rule, disjoint training/selection/held-out seed sets, checkpoints; log saved
- [ ] Training opponents, known benchmark opponents and held-out opponent types are listed separately; at least one non-trivial held-out type (HO-1 or HO-2) is evaluated on held-out seeds
- [ ] Random-search baseline run with the same budget
- [ ] `weights.json` loaded by AI 4
- [ ] Success criteria and hypotheses written down **before** the main experiments
- [ ] 50-100 games per match-up with swapped first player; paired seeds for key comparisons
- [ ] Wins, draws, losses reported; the statistical test matches the design: paired permutation test for paired comparisons, Wilson interval and binomial test (decisive games, draws reported separately) only for independent games; bootstrap interval for win-score rate
- [ ] Turn-cap and repetition games reported separately from goal wins; effective-wall fraction reported
- [ ] Round robin, ablation and playtest done (Should tier)
- [ ] CSV results, graphs and reproducibility metadata saved in `results/`
- [ ] Exact dependency versions pinned; run commands documented in the README
- [ ] Traceability table complete; report numbering checked against the course template
- [ ] AI-assistance declaration included if required
- [ ] Slides, demo script and backup video ready

---

## 19. Scope Tiers, Non-goals and Success Criteria

This plan is large. Use these tiers so you always know what to finish first and what to drop.

### 19.1 Must / Should / Could

| Tier | Items |
|---|---|
| **Must** (project fails without these) | Full rules with tests; BFS and wall-blocking check; playable Pygame game (PvP); Random AI and AI 1; evaluation (agent perspective, `root_agent` MAX/MIN); complete and candidate generators; AI 2 and AI 3 with the equivalence test; headless simulator with seeded determinism; GA with three genes and the exact fitness; match-ups of 50-100 games with swapped first player; wins/draws/losses and confidence intervals; turn-cap and repetition draws; report, README and run commands |
| **Should** (strong project) | Iterative-deepening timeout and the responsive AI worker; candidate-quality experiment; random-search baseline; training/selection/held-out seed sets; GA checkpoints; tactical positions; round robin; ablation; human playtest; bootstrap interval; paired seeds and the paired permutation test for H1 and H3; held-out opponent variants HO-1 and HO-2; success criteria and traceability table; recorded backup demo video |
| **Could** (only with spare time) | Transposition table; centrality feature; independent GA runs, sensitivity and depth transfer; normal-opening experiment group (optional, exploratory); endgame shortcut; Zobrist hashing; spectator-mode polish; MCTS comparison; CI, linting, type hints; save/load, undo, notation |

If time runs short, cut from the bottom of the Could tier upward. Never cut a Must item.

### 19.2 Non-goals

- Four-player Quoridor, online multiplayer, mobile version.
- Neural-network or reinforcement-learning agents.
- Tournament-strength play. The goal is to compare the four course algorithms honestly, not to build the strongest possible agent.
- Changing the official rules, apart from the two documented simulation rules (turn cap and repetition draw).

### 19.3 Success criteria and planned hypotheses

Write the team's final thresholds into `docs/` **before running the main experiments** (Week 5). Suggested starting values:

| Criterion | Suggested threshold |
|---|---|
| Rules and engine | All rule tests pass; 1,000 random-playout games finish with no illegal state |
| Baseline sanity | AI 1 beats Random with win-score rate of at least 90% |
| Alpha-Beta correctness | AI 2 and AI 3 give the same score on 100% of sampled positions |
| Alpha-Beta benefit | Report the node and time reduction at depth 3 (target: a clear reduction; state the actual value) |
| Speed | Under about 1 second per move at depth 2 with the default `K` |
| Strength ordering | AI 3 beats AI 1 with win-score rate above 50% |

**Planned (primary) hypotheses**

- **H1:** AI 4 (GA weights) has a win-score rate above 50% against AI 3 (default weights, a known benchmark) on the held-out seeds, with randomized openings. Test: paired permutation test (Section 9.4, case A).
- **H2:** AI 3 returns the same score as AI 2 while exploring fewer nodes.
- **H3:** AI 3 beats AI 1 (paired seeds, same test as H1).

Everything else (depth transfer, ablation, round robin, sensitivity, normal-opening results, and any claim about held-out opponent types) is **exploratory** and labelled that way. If H1 fails, report it honestly: the objective is to *compare* with and without the GA, so a negative result still meets the objective.

---

## 20. Engineering Notes

### 20.1 Reproducibility traps in Python

- Create one `random.Random(seed)` object per agent and per game. **Never use the global `random` module** in agents, the simulator or the GA.
- Do not rely on `set` or `dict` iteration order. Give moves a **total order** (score, type, row, column, orientation) and sort before searching.
- Set the environment variable `PYTHONHASHSEED=0` for experiment and training runs, and record it in the metadata.
- Derive each worker's seed from the master seed and the game or individual index (for example `master * 1_000_003 + index`). Never share one RNG across processes.
- Compare floating-point scores with a small tolerance (`abs(a - b) < 1e-9`) in the equivalence test.
- Time-limited play is **not** deterministic. Experiments use fixed depth and no time limit.
- `test_determinism.py` runs the same seeded experiment twice and compares every column except timings.

### 20.2 Multiprocessing that works on every operating system

Windows and macOS start workers with `spawn`, which re-imports your modules. Rules:

- Put all entry-point code under `if __name__ == "__main__":`.
- Use `multiprocessing.get_context("spawn")` explicitly so Linux behaves the same.
- Send only plain, picklable data to workers (weight lists, integer seeds, config values). **No lambdas**, no open files, no Pygame objects.
- Build agents and states **inside** the worker function.
- Use at most `cores - 1` workers. Do not import Pygame in worker modules.
- A spawn-safe example is in Appendix A.6.

### 20.3 Performance budget

- With a branching factor `b` (candidate walls capped by `K` plus pawn moves, about 20) the leaf counts without pruning are roughly `b^d`: about 400 at depth 2 and 8,000 at depth 3. Alpha-Beta with good ordering cuts this substantially.
- Each leaf needs the evaluation (two BFS runs on 81 cells) and each wall candidate needs legality checks. **Measure the real cost in Week 4** and update this budget. The figures above are estimates, not measurements.
- Target: about 1 second per move at depth 2 and a few seconds at depth 3. If you miss the target, lower `K`, lower the depth, add caching, or optimize BFS, in that order.
- **Benchmark positions:** sample 50 positions from self-play games (for example AI 1 vs Random) at plies 10, 30 and 60, with fixed seeds, and store them in `data/benchmark_positions.json`. Use the same set for the node comparison and the candidate-quality experiment.

### 20.4 Experiment resource plan

Total compute is `games x seconds per game / cores`. Fill in the table after measuring in Week 4. The example assumes **2 seconds per game at depth 2** (an assumption to replace with your measurement).

| Item | Games (example) | Hours at 2 s/game, 1 core |
|---|---|---|
| 9 match-ups x 100 games, randomized openings (double if the optional normal-opening group is run) | 900 (1,800) | about 0.5 (1.0) |
| Round robin (10 pairs x 100) | 1,000 | about 0.6 |
| One GA run (24 x 20 x 16, plus 6 x 32 refinement per generation, plus final selection) | about 13,600 | about 7.6 |
| Random-search baseline (same budget) | about 13,600 | about 7.6 |
| 3-5 extra GA runs (Could) | 41,000-68,000 | 23-38 |
| Depth-3 experiments | measure; can be 10x slower per game | measure |

Divide by the number of cores you use. Decide where results are stored (`results/`) and who runs which job.

### 20.5 Run commands

Document these in the README (the exact option names can differ in your code):

```
python main.py                                             # play the game
python -m unittest discover tests                          # all tests
python -m genetic_algorithm.train --seed 366 --run-id r1   # train (add --resume to continue)
python -m genetic_algorithm.random_search --seed 366       # baseline
python -m experiments.simulate --match ai4:ai3 --games 100 --openings randomized --depth 2
python -m experiments.round_robin --games 100 --depth 2
python -m experiments.candidate_quality
python -m experiments.compare --results results/           # tables, intervals, graphs
```

### 20.6 Debugging and testing tools

- **State serializer** (`tools/serialize.py`): state to compact text and back. Paste a bug position into a test or a chat message.
- **ASCII board printer** (`tools/ascii_board.py`): show pawns, walls and counts in the terminal.
- **Fuzz test:** thousands of random-playout games that must never crash or reach an illegal state.
- **Differential test:** compare the fast BFS and wall-legality code with a slow, obviously correct version on random positions.
- **Tactical positions** (Section 9.8) double as regression tests.

---

## 21. Course Alignment and Traceability

### 21.1 Objective traceability table

| Objective | Implemented by | Evidence (experiment or test) | Report section |
|---|---|---|---|
| 1. Board and rules | `game/`, rules | Rule, jump, blocking, apply/undo, fuzz tests | 4.1, 4.2 |
| 2. BFS | `bfs.py` | BFS and differential tests, wall-blocking tests | 3.1, 4.2 |
| 3. Minimax | `search.py`, AI 2 | Perspective test, depth study, tactical positions | 3.2, 5.2, 5.3 |
| 4. Alpha-Beta | `search.py` flag, AI 3 | Equivalence test, node and time comparison | 3.3, 5.3 |
| 5. Genetic Algorithm | `genetic_algorithm/`, AI 4 | GA log, held-out validation, random-search baseline | 3.4, 5.3, 5.4 |
| 6. Compare with and without optimization | `experiments/` | Match-ups, round robin, ablation, hypotheses H1-H3 | 5.3, 5.4 |

Keep a copy of this table in `docs/` and fill in the evidence column as you go.

### 21.2 Course template check

- I could not see `ProjectReportTemplate.pdf`. **Compare the section numbering and required headings in Section 16 with the template** and adjust Section 16 to match. The earlier outline used 4.x numbering inside a 4-part structure, which may be what your template expects.
- Check the required length, font, citation style and submission format against your course instructions.
- Check whether the course asks for a presentation, a demo, a peer evaluation or a code submission and follow its rules.

### 21.3 AI-assistance declaration

The early outlines for this project were produced with an AI assistant. Check your course's policy. If a declaration is required (or even if it is only advisable), write a short statement in `docs/` and the report appendix saying which parts (planning, outline, review) were AI-assisted. Make sure every team member can explain and defend all code and algorithms in their own words.

### 21.4 Related work and citations

Search for existing Quoridor AI work (for example minimax-based and Monte Carlo agents) and read it. Cite what you use, say how your approach differs, and do not copy code without checking its licence. I have not verified any specific references for you, so find and check them yourself.

---

## 22. Presentation and Demo Plan

**Slide outline (about 10-12 slides):** title and team; the problem (Quoridor, rules in one slide); system architecture; BFS and wall legality; evaluation function; Minimax and Alpha-Beta (with the node-reduction chart); the Genetic Algorithm (fitness, loop, curve); experiment design; results (win rates with intervals, round robin); limitations and honest findings; conclusion and Future Work; live demo.

**Demo script (about 3 minutes):**

1. Start a Player vs AI game on Medium; place a wall and show the illegal-wall feedback.
2. Show the "AI thinking..." indicator staying responsive.
3. Switch to AI vs AI spectator mode (AI 3 vs AI 4) with a node counter on screen.
4. Load a saved tactical position and show the AI finding the right move.

**Safety nets:** keep saved positions to load instantly, a spectator mode that needs no human input, and a **recorded backup video** of the demo in case the live demo fails.

**Likely questions to prepare:** why BFS ignores the opponent pawn; why Alpha-Beta gives the same result as Minimax; what the candidate generator loses; whether the GA overfits; why the turn cap and repetition rule exist; what you would do with more time.

---

## 23. Appendix A: Pseudo-code

### A.1 Minimax with optional Alpha-Beta

```python
def search(state, depth, alpha, beta, root_agent, use_ab, stats, deadline=None):
    stats.nodes += 1
    if deadline is not None and now() > deadline:
        raise SearchTimeout
    if state.is_terminal():
        return terminal_score(state, root_agent, depth)   # +/-(WIN_SCORE + depth) or 0 for a draw
    if depth == 0:
        return evaluate(state, root_agent)                # always root agent's perspective

    maximizing = (state.current_player == root_agent)
    moves = ordered_moves(state)         # same generator and ordering for AI 2 and AI 3
    if maximizing:
        best = -INF
        for m in moves:
            state.apply(m)
            try:
                score = search(state, depth-1, alpha, beta, root_agent, use_ab, stats, deadline)
            finally:
                state.undo(m)            # runs after success AND after SearchTimeout
            best = max(best, score)
            alpha = max(alpha, best)     # reached only if the recursive call returned normally
            if use_ab and alpha >= beta:
                break
        return best
    else:
        best = INF
        for m in moves:
            state.apply(m)
            try:
                score = search(state, depth-1, alpha, beta, root_agent, use_ab, stats, deadline)
            finally:
                state.undo(m)            # runs after success AND after SearchTimeout
            best = min(best, score)
            beta = min(beta, best)       # reached only if the recursive call returned normally
            if use_ab and alpha >= beta:
                break
        return best
```

Do not catch and suppress `SearchTimeout` inside `search`: after the `finally` block restores the state, the exception propagates to `choose_move` (Section 6.6). Apply the same `try/finally` pattern to every move applied in `search_root`. At the root, collect all moves with the best score and choose one with the seeded RNG. `depth` counts plies.

### A.2 Wall legality

```python
def wall_is_legal(state, wall):
    if state.walls_left(state.current) == 0: return False
    if out_of_bounds(wall) or overlaps(state, wall) or crosses(state, wall): return False
    state.apply(wall)
    ok = bfs_has_path(state, state.p1, goal_p1) and bfs_has_path(state, state.p2, goal_p2)
    state.undo(wall)
    return ok
```

### A.3 GA training loop (corrected)

```python
# Genes are [w2, w3, w4]; w1 is fixed at 1.0. repair() clamps to [0, 10] and enforces w2 >= 0.1.
# Every individual gets a stable integer ind_id when it is created.
# rank_key(result) = (win_points, path_adv, -ind_id)        # lexicographic, Section 8.2
start_gen, population, hall_of_fame = load_checkpoint_or_init(run_id)     # supports --resume

for gen in range(start_gen, GENERATIONS):
    train_seeds  = seeds_for_generation(run_seed, gen)             # same seeds for the whole generation
    refine_seeds = refine_seeds_for_generation(run_seed, gen)      # 32 extra games, disjoint from train_seeds

    # Stage 1: 16-game result for every individual (used for ranking and for parent selection)
    results = evaluate_population(population, opponent_pool, train_seeds, games=16)
    log_generation(gen, population, results, train_seeds)

    # Stage 3: refine ONLY the top 6, all under identical conditions (original 16 + 32 new games)
    top = top_indices(results, 6, key=rank_key)
    refined = {i: combine(results[i],
                          evaluate_individual(population[i], opponent_pool, refine_seeds, games=32))
               for i in top}                                       # 48 games each, stored separately
    elite_idx = sorted(top, key=lambda i: rank_key(refined[i]), reverse=True)[:2]
    hall_of_fame.append(population[elite_idx[0]].copy())           # tied to its own generation

    save_checkpoint(run_id, gen, population, results, refined, hall_of_fame, rng_state)
    if gen == GENERATIONS - 1 or no_improvement_for(5):
        break

    elites = [population[i].copy() for i in elite_idx]
    # Stage 2: tournament uses the 16-game rank_key of EVERY individual (refined values are not mixed in)
    children = create_children(population, results, key=rank_key, count=22)   # tournament, blend crossover, mutation, repair
    population = elites + children                                 # new individuals: result NOT yet known

# Stage 4: fair final choice. All candidates play the SAME fixed selection seeds, 48 games each.
candidates = unique(hall_of_fame + population)
sel_results = evaluate_population(candidates, opponent_pool, SELECTION_SEEDS, games=48)
best_i = max(range(len(candidates)), key=lambda i: rank_key(sel_results[i]))
best, best_result = candidates[best_i], sel_results[best_i]
save_weights("weights.json", best, best_result, SELECTION_SEEDS)

# Stage 5: held-out reports. Seeds never used for training or selection. Two separate tables.
report_benchmarks = evaluate_on_heldout(best, benchmark_opponents,     HELDOUT_SEEDS)   # AI 3 default, AI 1 (seen in training)
report_unseen     = evaluate_on_heldout(best, heldout_opponent_types,  HELDOUT_SEEDS)   # Random AI, HO-1, HO-2 (never seen)
```

The key rule: every result stays associated with the exact individual and evaluation conditions that produced it, and only results produced under the same conditions are compared (Section 8.6 lists the fitness value used at each stage). Adapt function names to your implementation.

### A.4 Wilson 95% confidence interval

```python
def wilson(wins, n, z=1.96):
    p = wins / n
    denom = 1 + z*z/n
    centre = (p + z*z/(2*n)) / denom
    half = z * ((p*(1-p)/n + z*z/(4*n*n)) ** 0.5) / denom
    return centre - half, centre + half
```

Use this for the win rate among **decisive** games: `wilson(wins, wins + losses)`.

### A.5 Bootstrap 95% interval for the win-score rate

```python
import random

def bootstrap_ci(scores, reps=10000, seed=366):
    # scores: one value per game: 1 (win), 0.5 (draw), 0 (loss)
    rng = random.Random(seed)
    n = len(scores)
    means = sorted(sum(rng.choice(scores) for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps)]
```

### A.6 Seeded, spawn-safe parallel evaluation

```python
import multiprocessing as mp
import random

def play_one(args):
    weights, opponent_name, seed, first_player = args      # plain, picklable data only
    rng = random.Random(seed)                               # per-game RNG, never the global one
    agent = make_agent("ai4", weights, rng)                 # build objects INSIDE the worker
    opponent = make_agent(opponent_name, None, rng)
    return run_game(agent, opponent, first_player, rng)     # returns a plain result record

def evaluate_individual_parallel(weights, opponents, seeds, workers):
    jobs = [(weights, opp, s, i % 2) for i, (opp, s) in enumerate(product(opponents, seeds))]
    ctx = mp.get_context("spawn")
    with ctx.Pool(workers) as pool:
        return pool.map(play_one, jobs)

if __name__ == "__main__":                                  # required for spawn on Windows and macOS
    main()
```

### A.7 Equal-budget random-search baseline

```python
rng = random.Random(search_seed)
candidates = [repair([rng.uniform(0, 10) for _ in range(3)]) for _ in range(GA_TOTAL_EVALUATIONS)]
results = evaluate_population(candidates, opponent_pool, SELECTION_SEEDS, games=48)   # same ranking rule, same opponents
best = max(range(len(candidates)), key=lambda i: rank_key(results[i]))
best = candidates[best]
report_benchmarks = evaluate_on_heldout(best, benchmark_opponents,    HELDOUT_SEEDS)   # compare with the GA result
report_unseen     = evaluate_on_heldout(best, heldout_opponent_types, HELDOUT_SEEDS)
```

### A.8 Endgame race shortcut (heuristic)

```python
def endgame_score(state, root_agent):
    if state.walls_left(P1) == 0 and state.walls_left(P2) == 0:
        d_mover = bfs_distance(state, state.current_player)
        d_other = bfs_distance(state, other(state.current_player))
        mover_wins = d_mover <= d_other            # ignores pawn blocking and jumps
        winner_is_root = (mover_wins == (state.current_player == root_agent))
        return WIN_SCORE if winner_is_root else -WIN_SCORE
    return None                                     # not an endgame: keep searching
```

### A.9 Paired permutation test (sign-flip)

```python
import itertools, random

def paired_permutation_test(d, n_perm=100_000, seed=366):
    # d[i] = (agent A's mean score in pair i) - 0.5   (positive means A did better)
    # H0: no difference, so each d[i] is as likely to be +d[i] as -d[i].
    n = len(d)
    observed = abs(sum(d))
    if n <= 20:                                         # exact test: all 2**n sign patterns
        hits = sum(1 for signs in itertools.product((1, -1), repeat=n)
                   if abs(sum(s * x for s, x in zip(signs, d))) >= observed - 1e-12)
        return hits / 2 ** n                            # two-sided p-value
    rng = random.Random(seed)                           # Monte Carlo test for larger n
    hits = sum(1 for _ in range(n_perm)
               if abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= observed - 1e-12)
    return (hits + 1) / (n_perm + 1)
```

Report the number of pairs, the mean of `d`, the bootstrap 95% interval over pairs, and the p-value (Section 9.4, case A).

---

## 24. Appendix B: Config and File Formats

### B.1 `config.py` defaults

```python
BOARD_SIZE = 9
WALLS_PER_PLAYER = 10
MAX_PLIES = 200                  # reaching the cap = draw, end_reason "turn_cap"
REPETITION_LIMIT = 3             # same state, same player to move -> draw, end_reason "repetition"
DEFAULT_DEPTH = 2                # depth is counted in plies
MAX_DEPTH = 3
HUMAN_MOVE_TIME_LIMIT = 2.0      # seconds, iterative deepening (not used in experiments)
RANDOM_OPENING_PLIES = 4         # randomized-opening group only
DEFAULT_WEIGHTS = [1.0, 1.0, 0.3, 0.3]     # w1..w4, w1 fixed at 1
GA_FIXED_W1 = 1.0
GA_MIN_W2 = 0.1
WIN_SCORE = 1_000_000
USE_CANDIDATE_MOVES = True
K_CANDIDATE_WALLS = 16
MASTER_SEED = 366
PYTHONHASHSEED = 0               # set in the environment for experiments
FITNESS_PATH_CLIP = 10            # ranking is lexicographic (Section 8.2): win_points, path_adv, -ind_id
GA_GAMES_PER_INDIVIDUAL = 16
GA_REFINE_TOP = 6
GA_REFINE_EXTRA_GAMES = 32        # 16 original + 32 new = 48 games for the refined top 6
GA_SELECTION_GAMES = 48
TRAIN_SEED_BASE = 10_000          # disjoint seed ranges; a test checks they do not overlap
SELECTION_SEED_BASE = 500_000
HELDOUT_SEED_BASE = 900_000
```

### B.2 `weights.json`

```json
{
  "weights": [1.0, 1.6, 0.4, 0.2],
  "fixed_w1": 1.0,
  "depth_plies": 2,
  "run_id": "r1",
  "selection_result": {"win_score_rate": 0.71, "path_adv": 0.12, "games": 48},
  "ranking_rule": "lexicographic: win_points, then mean(clip(D_opp - D_AI, -10, 10) / 10), then lower ind_id",
  "opponent_pool": ["ai1", "ai3_default"],
  "benchmark_opponents": ["ai1", "ai3_default"],
  "heldout_opponent_types": ["random", "ai1_aggressive", "ai3_path_only"],
  "training_seeds": "seeds_for_generation(run_seed, gen) from master seed 366",
  "selection_seeds": "SELECTION_SEEDS",
  "heldout_seeds": "HELDOUT_SEEDS"
}
```

### B.3 Results CSV columns

```
match_up, opponent_role, seed_set, game_id, pair_id, seed, opening_mode, move_generation, k_candidates, depth_plies,
first_player, winner, end_reason, plies, avg_time_per_move, nodes_total,
walls_placed_p1, walls_placed_p2, effective_walls_p1, effective_walls_p2,
end_distance_p1, end_distance_p2
```

- `opening_mode`: `randomized` or `normal`.
- `move_generation`: `candidate` or `complete`.
- `end_reason`: `goal`, `turn_cap` or `repetition`.
- `pair_id`: shared by the two games of a swapped-start pair with the same opening seed.
- `opponent_role`: `training`, `benchmark` or `heldout` (Section 7.7).
- `seed_set`: `training`, `selection`, `heldout` or `experiment`.

---

---

## 25. Revision Notes (v3 to v5)

### 25.1 v3 to v4

All changes from `QuoriGen_AI_v3_Fixes.md` were applied: the `w5` removal and centrality correction, root-agent MAX/MIN, two move generators, candidate-quality experiment, plies definition, iterative deepening, optional transposition table, exact GA fitness and corrected loop, draw/win/loss reporting with the right intervals, paired comparisons, two opening groups, qualified Alpha-Beta wording, turn-cap as a draw, responsive Pygame worker, `GameState` definition, expanded tests, and reproducibility records.

Three points where this document goes slightly beyond the addendum:

1. **Final GA selection.** The addendum's pseudo-code picked the final best individual using the validation seeds. That would let the validation seeds influence selection. v4 uses a separate fixed *selection* seed set for the final choice and keeps the *held-out* seeds only for reporting. This also solves the problem that fitness values from different generations (different seeds) are not directly comparable.
2. **Fitness constants.** The addendum asked for exact normalization ranges but did not give numbers. v4 suggested a path-advantage clip of +/-10 and a weight of 0.05. The weight is superseded: the corrected plan ranks lexicographically (Section 8.2), and only the clip range remains a default to fix before training and record.
3. **GIL note.** A background *thread* can still make the Pygame window stutter in Python. v4 recommends a separate process or a short time limit (Section 10.2).

---

### 25.2 v4 to v5

v5 adds the gaps found in the second review: random-search GA baseline, Python reproducibility rules, an exact candidate-generator specification, a repetition rule, a three-gene GA with a repair rule, noise control and checkpointing, success criteria and planned hypotheses, tactical positions, round robin, ablation, human playtest, endgame shortcut and limitations, effective-wall metric, performance budget, spawn-safe multiprocessing, resource plan, run commands, debugging tools, Must/Should/Could tiers, non-goals, traceability, template check, AI-assistance declaration, related-work note and a presentation plan.

Points to be aware of:

1. **Size.** v5 is larger than v4 on purpose, but the scope tiers (Section 19) say what to cut first. A team that finishes only the Must and Should tiers has a complete, strong project.
2. **Fixing `w1 = 1`** reduces the GA to three genes. This changes the v4 statement that the GA tunes four weights. The evaluation function still has four terms.
3. **Numbers are starting points.** `K = 16`, the 48-game re-evaluation, the repetition limit of 3, the suggested success thresholds and the time estimates are defaults to be adjusted after measuring in Week 4.
4. **Repetition and turn cap** are custom simulation rules, not official Quoridor rules. They are always reported separately.
5. **References are not verified.** I did not look up related Quoridor papers, so find and check them yourself.

### 25.3 v5 final corrections (addendum applied)

The six corrections of `QuoriGen_AI_v5_Final_Corrections_Addendum.md` were applied:

1. **Timeout safety.** `try/finally` around every applied move in the search; state-restore test (Sections 6.6, 12, A.1).
2. **GA ranking.** Lexicographic ranking replaces the weighted fitness; the incorrect "0.05 cannot outweigh one win" claim is removed and explained (Section 8.2).
3. **Statistics.** Paired permutation test for paired comparisons; Wilson and binomial tests only for independent games, with draws reported separately (Sections 9.4, 9.5, A.9).
4. **Opponent roles.** Training, benchmark and held-out opponent types are separate; HO-1 and HO-2 added; two held-out report tables (Sections 7.7, 8.3).
5. **Normal openings.** Option B: optional and exploratory everywhere (Sections 9.1, 9.8, 19).
6. **GA refinement.** One fitness value per stage, in prose and pseudocode (Sections 8.6, A.3).

Points to be aware of:

1. **Stage rule for refinement.** The addendum allowed either "reporting only" or "replace the fitness and use it in parent selection". This plan uses a middle rule: the 48-game result is used only to order the refined top 6 (elites and hall of fame), and parent selection keeps the 16-game value for every individual. Reason: a 48-game value and a 16-game value have different noise and must not be compared with each other. The refinement games are 32 new games, not a repeat of the same 16.
2. **Cost.** The refinement now adds 192 games per generation, so one GA run is about 13,600 games instead of the earlier estimates (Sections 8.4, 20.4). Re-measure in Week 4.
3. **Paired analysis moved up.** Because H1 and H3 use the paired test, paired seeds and the permutation test moved from Could to Should (Section 19.1).
4. **HO-1 and HO-2** are suggested designs and must be implemented as small variants of existing agents. Replace them if your team prefers other held-out strategies, but keep at least one non-trivial held-out type.
5. **Normal-opening choice.** Option B was chosen because randomized openings carry all hypotheses. To make normal openings required instead, move them to Should in Sections 9.8 and 19.1 and add them to the schedule.

---

*End of the QuoriGen AI Ultimate Final Plan (v5, corrections applied).*
