# Project Issues Audit

## Confirmed High-Priority Issues

### 1. PvAI UI is not implemented

The menu labels PvAI as "(AI agents coming in Phase 4)" and `main.py` starts no AI player. `interface/ai_worker.py` remains a placeholder.

Risk: The Must/Should playable PvAI requirement is incomplete.

### 2. The test suite contains empty placeholder test classes

- `tests/test_tactical.py`
- `tests/test_endgame.py`
- `tests/test_transposition.py`

These files pass without implementing the required behavior, so they create false test coverage.

### 3. Round-robin and ablation experiments are placeholders

`experiments/round_robin.py` and `experiments/ablation.py` contain no implementation. This leaves the Should-tier report experiments incomplete.

### 4. The random-search baseline has only a smoke run

The 2-candidate smoke run passed, but no full equal-budget 480-candidate run was completed. The result cannot support a full GA-versus-random-search conclusion.

### 5. Phase 7 independent summaries now require named-agent perspective

The summary logic originally counted P1/P2 outcomes rather than the named first agent in independent match-ups. It was corrected and a regression test was added. Existing report text must use the corrected agent-perspective numbers.

### 6. H3 is a negative finding

The corrected paired result is:

- 19 AI 3 wins
- 31 AI 1 wins
- 38% AI 3 win-score rate
- paired permutation `p = 0.179028`

This fails the H3 threshold and must remain an honest negative result.

## Confirmed Medium-Priority Issues

### 7. Candidate-quality benchmark is not a full search benchmark

`experiments/candidate_quality.py` compares complete and candidate move sets on 10 sampled positions. It does not use the full minimax depth and representative early/middle/late tactical suite required by Section 6.4.

### 8. Candidate-quality data was too small

The 10-position run reported 0 misses, but 10 positions are insufficient to generalize the candidate-generator miss rate.

### 9. No tactical position suite

The tactical test file is empty. There are no hand-made win-in-one, must-block, forced-jump, or wall-trap regression positions.

### 10. No endgame shortcut implementation

The optional endgame shortcut is not implemented, but this is not a Must item. It is recorded here to avoid reporting it as complete.

### 11. No transposition table

The transposition module is an empty Could-tier placeholder. This is acceptable unless the report claims it was implemented.

### 12. Human playtest was not run

No 3-5 person playtest evidence is available. The report must label this as missing.

### 13. Normal-opening experiments were not run

The primary randomized-opening match-ups are complete, but normal-opening results are not available. The normal-opening group is optional and exploratory.

### 14. README quick-start contains mixed run commands

The README includes both `python` and verified `py -3.15` commands. It should consistently show the verified Python 3.15 command where Windows is used.

### 15. Dependency versions differ from the original pinned versions

The original NumPy 1.26.4 and Matplotlib 3.9.3 pins did not provide compatible wheels for Python 3.14 or 3.15 in this environment. The manifest was updated to NumPy 2.5.5 and Matplotlib 3.11.2. This is compatible with the verified Python 3.15 environment but does not match the old plan template's Python 3.10-3.x assumptions.

## Confirmed Low-Priority Issues

### 16. GA random-search output is not full-report integrated

The smoke baseline JSON is separate from the GA and Phase 7 report. It must be cited as smoke-only.

### 17. AI worker and transposition placeholders are correctly excluded from Must

They are not bugs if the final checklist labels them optional or incomplete. They should not be described as complete.

### 18. No Git repository

The workspace is not a Git repository, so exact commit hashes cannot be recorded for experiments.

## Items not found as defects

- Full unittest suite passes: 61 tests.
- Pygame imports and initializes with Python 3.15.2.
- Dependencies pass `pip check`.
- All applied moves use try/finally in the search engine.
- Phase 0-5 core rule, BFS, search, GA and smoke pipeline code passes tests.
- PvAI, tactical tests, round-robin runner, ablation runner, candidate-quality 50-position run, CSV audit tool and Git metadata have now been remediated.

