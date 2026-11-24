# QuoriGen AI: Remediation Plan

**Based on:** `PROJECT_ISSUES.md`, `FINAL_CHECKLIST.md`, `H3_FAILURE_REPORT.md`, `RESULTS_SECTION_DRAFT.md`, `SUCCESS_CRITERIA.md`, `traceability.md`, `AI_ASSISTANCE_DECLARATION.md`.

## 0. What this plan is, and what it is not

I only have the seven documents, not your code or CSV files. So:

- I **could** audit the documents against each other and against the v5.1 plan, write corrected documents, and write one tested helper script (`tools/audit_results.py`).
- I **could not** run your experiments, read your source code, or confirm any number. Anything below marked *suspected* is an inference from the documents, to be checked with the script.
- Code for the missing pieces (PvAI menu, AI worker, round robin, ablation, tactical tests) depends on your function names. Upload `experiments/simulate.py`, `experiments/compare.py`, `agents/*.py`, `interface/*.py` and `main.py`, and I will write them to fit.

## 1. New findings (beyond your own PROJECT_ISSUES.md)

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| N1 | **Critical** | The results table in `RESULTS_SECTION_DRAFT.md` probably still contains seat tallies for the independent match-ups. | "AI 1 vs Random 25/0/25" and "AI 4 vs Random 25/0/25". With swapped starts, a seat tally of exactly 25/25 is what you get when one agent wins **every** game. A BFS agent against a 50/50 random agent should win nearly all games, so 50% is not credible as an agent result. Your own PROJECT_ISSUES #5 says the summary logic was fixed, but this table was not regenerated. Only the two paired rows (AI 4 vs AI 3, AI 3 vs AI 1) are confirmed corrected. |
| N2 | **High** | The success criterion "AI 1 beats Random at 90% or more" is missing from `SUCCESS_CRITERIA.md`, and the draft table contradicts it (50%). | Either the table is a seat tally (likely) or the agents have a real bug. Resolve this first. |
| N3 | **High** | GA result vs AI 1 is inconsistent with the GA selection result. | Final selection scored 0.9375 over 48 games against the training pool (AI 1 and AI 3 default). Phase 7 shows 90% vs AI 3 default and 52% vs AI 1. The average of those is about 71%, not 94%. Possible causes: seat tally (N1), selection-seed optimism (best of about 44 candidates), or overfitting to AI 3 default. |
| N4 | **High** | H4 cannot be evaluated: there is no AI 3 default vs held-out opponents comparison, and "HO-1/HO-2" are not defined. | H4 asks whether AI 4 is at least as good as AI 3 default against held-out types. You need both agents against the same held-out opponents under matched seeds and sides. |
| N5 | **Medium** | H1 may be flattering because the baseline is weak. | The GA weights `[1.0, 1.04, 1.80, 2.38]` put a much higher value on wall counts than the default `[1.0, 1.0, 0.3, 0.3]`. This suggests the default spends walls too freely, so beating it by 90% says "tuning fixed a poor default", not "the GA is strong". Do not over-claim H1. |
| N6 | **Medium** | The H3 effect size is defined differently from the plan. | Report says mean paired difference `-0.12`. With a 38% win-score rate, the plan's `d = s1 + s2 - 1` averages `-0.24`; `-0.12` is "mean score minus 0.5". Pick one definition and state it. |
| N7 | **Medium** | `p = 0.000030` and `p = 0.179028` look more precise than they are. | With 25 pairs the test uses Monte Carlo resampling (100,000 draws gives a smallest possible p of about 0.00001 and noise of about 0.001 near 0.18). Report "p < 0.0001" and "p about 0.18 (Monte Carlo)", or compute the exact test. |
| N8 | **Medium** | "Full unittest suite passing" overstates coverage. | 3 of the 61 tests are empty placeholders (PROJECT_ISSUES #2). |
| N9 | **Medium** | PvAI is a core objective, not an extra. | Section 1 of the plan: "a human can play against an AI". The demo script also needs it. It is currently not connected. Treat a minimal synchronous PvAI as **Must for the demo**; the background worker stays Should. |
| N10 | **Medium** | Alpha-Beta benefit has no evidence. | H2 "passes if ... explores no more nodes", but no node or time comparison appears in any document. |
| N11 | **Medium** | The speed criterion (about 1 s per move at depth 2) has no measurement. | No timing data anywhere. |
| N12 | **Medium** | The random-search baseline budget needs checking. | 480 candidates x 48 games = 23,040 games. Plan formula: `GA_TOTAL_GAMES // 48`. Confirm 23,040 equals the games your GA run actually used; if not, the baseline is not "equal budget". |
| N13 | **Low** | AI-assistance declaration is incomplete. | It names only the VS Code coding agent. The plan and reviews came from ChatGPT and Claude. |
| N14 | **Low** | Bleeding-edge environment. | Python 3.15.2, NumPy 2.5.5 and Matplotlib 3.11.2 are newer than anything I can verify. Your grader may not have them. Test once on a mainstream Python (3.11 or 3.12) and record both. |
| N15 | **Low** | H3 follow-up needs a stopping rule. | Rerunning until the result passes would be p-hacking. See step R10. |

## 2. Ordered steps

Effort: S = under 1 hour, M = 1-4 hours, L = a day or more.

### Phase A: make the existing results trustworthy (do first)

| Step | Action | How | Done when | Effort |
|---|---|---|---|---|
| **R1** | Put the project under Git | `git init`, commit everything, tag `phase7-results`. Record the commit hash in `results/metadata.json`. | PROJECT_ISSUES #18 closed | S |
| **R2** | Audit every results CSV | `python tools/audit_results.py results/*.csv`. It prints the schema, the seat tally and the agent-perspective tally, and flags the exact 25/25 pattern. | You know which table rows are real | S |
| **R3** | Regenerate every match-up row from the corrected summary code | Rerun `compare.py` on the existing CSVs. Replace the table in the report with the regenerated numbers. | No row in the report comes from a seat tally | S |
| **R4** | Settle the AI 1 vs Random result | If R2 shows AI 1 wins nearly all games, N1 was a seat tally and N2 passes. If AI 1 really scores about 50%, there is a real bug (suspects: wall rule, move legality, or win attribution). Debug with `tools/ascii_board.py` on a few games. | AI 1 vs Random is 90% or more, or the bug is fixed | S-M |
| **R5** | Reconcile the GA numbers (N3) | Recompute AI 4 vs AI 1 and AI 4 vs AI 3 on the **selection** seeds and on the **held-out** seeds, agent perspective. Expect the held-out numbers to be lower than 0.9375 (selection bias) and report both. | One consistent story for GA selection vs held-out | M |
| **R6** | Stop false test coverage | Replace the three empty test classes with `@unittest.skip("not implemented")`, or implement them (steps R12, R13). Re-run and report "X passed, 3 skipped". | Suite output honest | S |
| **R7** | Fix the effect-size and p-value reporting (N6, N7) | State `d = s1 + s2 - 1` per pair (range -1 to 1). Give the mean d, a bootstrap 95% interval over pairs, and the p-value with its method. | Report text consistent with the plan | S |

### Phase B: finish the Must items

| Step | Action | How | Done when | Effort |
|---|---|---|---|---|
| **R8** | Minimal PvAI | Menu option calls an agent (Medium = AI 3 depth 2, Hard = AI 4) **synchronously** with the 2 s iterative-deepening limit, shows an "AI thinking..." label before the call, and blocks input. | A full human vs AI game can be played and finished | M |
| **R9** | Measure Alpha-Beta benefit and speed (N10, N11) | On 50 benchmark positions (plies 10, 30, 60 from self-play, fixed seeds) run AI 2 and AI 3 at depths 1, 2, 3. Record nodes, seconds per move and whether scores are equal. | A table: nodes, nodes saved %, s/move, equal-score count | M |

### Phase C: H3, H4 and the GA story

| Step | Action | How | Done when | Effort |
|---|---|---|---|---|
| **R10** | H3 diagnosis, then replication | **Diagnose first** (no new games needed): from `ai3_ai1.csv` compare average walls placed, effective walls, walls left at the end, game length and end distances for AI 3 vs AI 1. Then run a **replication** of 50 new pairs with **new seeds**, labelled "H3-replication". Keep the original 25-pair result as the pre-planned test. Report both; do not replace one with the other and do not keep rerunning until it passes. | H3 section has the original result, the diagnosis and the labelled replication | M-L |
| **R11** | Evaluate H4 properly | Define HO-1 = Wall-Rusher, HO-2 = AI 3 Alt-Weights (or whatever you built) in the report. Run AI 4 and AI 3 default against each held-out opponent with the same seeds and sides. Paired comparison per opponent. | A table with AI 3 default and AI 4 side by side per held-out opponent | M-L |
| **R12** | Tactical position suite | See section 3. Implement `tests/test_tactical.py` with at least 8 positions from `tools/serialize.py`. | Every agent passes the ones it should; failures are documented | M |
| **R13** | Candidate-quality benchmark, properly | 50 positions (plies 10, 30, 60), search each at depth 2 with complete and candidate generators, compare best move **and score**, report the miss rate. | Section 6.4 satisfied | M |

### Phase D: Should items and report

| Step | Action | Done when | Effort |
|---|---|---|---|
| **R14** | Random-search baseline, equal budget (N12) | Same two-stage procedure as the GA (16-game screening, 48-game refinement of the top 6, selection on the selection seeds), same total games, evaluated on held-out seeds. Report GA vs random search honestly. | M (compute: L) |
| **R15** | Round robin | All five agents, 50 pairs per pairing at depth 2, win-score matrix. | M |
| **R16** | Ablation | AI 3 default with one weight set to 0 at a time vs full AI 3 default, paired. | M |
| **R17** | Human playtest | 3-5 players, Easy/Medium/Hard once each, notes in `docs/playtest.md`. Needs R8. | M |
| **R18** | Housekeeping | README: one set of commands; environment note and a second tested Python; replace the AI declaration; update traceability and checklist. Corrected versions are in `docs_updated/`. | S |
| **R19** | Slides, demo script, backup video | After R8 works. | M |

### Explicitly out of scope: say so in the report

Transposition table, endgame shortcut, normal-opening experiments (optional and exploratory), Zobrist hashing. They are already Could tier. List them as **not implemented** and do not describe them as done.

## 3. Concrete tactical positions for R12

Build each with `tools/serialize.py` and assert the agent's move:

1. **Win in one:** pawn one step from its goal row with a free cell ahead. Expected: that pawn move.
2. **Block a win threat:** opponent one step from its goal, our pawn far away, we have walls. Expected: a legal wall that raises the opponent's distance (not a pawn move).
3. **Straight jump:** pawns adjacent, free cell behind the opponent. Expected: the jump is in the legal move list.
4. **Diagonal jump:** pawns adjacent, wall directly behind the opponent. Expected: both diagonal moves legal, no straight jump.
5. **No jump through a wall:** wall between the adjacent pawns. Expected: no jump or diagonal move toward the opponent.
6. **Illegal full block:** a wall that would remove every path for one pawn. Expected: not in the legal moves.
7. **Do not self-block:** position where a wall helps the opponent's path less than it hurts ours. Expected: AI 1 and AI 3 do not choose it.
8. **No walls left:** agent with zero walls. Expected: only pawn moves.

## 4. How to read the H3 diagnosis (R10)

| What you see | Most likely meaning | Next step |
|---|---|---|
| AI 3 places many more walls than AI 1 and ends with few left | Default weights spend walls too freely | Test AI 3 with GA weights vs AI 1 (agent perspective, R5) |
| AI 3 and AI 1 use walls similarly, AI 3 loses races | Depth-2 horizon or weak evaluation | Depth 3 replication on a smaller sample |
| Many repetition or turn-cap games | Pawn oscillation | Add a small repetition penalty to the search, document it |
| No clear pattern | Sample noise | Report as inconclusive; larger replication only if time allows |

## 5. Suggested order if time is short

R1, R2, R3, R4 (one afternoon), then R6, R7, R8, R9, then R10, R11. After that, take R12 to R16 in order. R17 to R19 last. Never skip R2 to R4: if the results table is wrong, everything downstream is wrong.
