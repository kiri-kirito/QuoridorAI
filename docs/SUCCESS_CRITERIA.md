# Success Criteria and Hypotheses

## H1: AI 4 vs AI 3

The corrected paired rerun is in `results/ai4_ai3.csv`:

- 45 wins and 5 losses for AI 4 across 50 games.
- Agent-perspective win-score rate: 90%.
- Paired permutation test: `p = 0.000030`.

H1 passes the suggested win-score threshold of more than 50%.

## H2: AI 2 vs AI 3

Minimax and Alpha-Beta equivalence is covered by `tests/test_equivalence.py` over 205 sampled positions.

H2 passes if the test suite confirms identical scores and Alpha-Beta explores no more nodes.

## H3: AI 3 vs AI 1

The corrected paired rerun is in `results/ai3_ai1.csv`:

- 19 wins and 31 losses for AI 3 across 50 games.
- Agent-perspective win-score rate: 38%.
- Paired permutation test: `p = 0.179028`.

H3 does not pass the suggested strength ordering threshold.

## Baseline Sanity: AI 1 vs Random

The corrected agent-perspective Phase 7 summary reports AI 1 at 100% against Random across 50 games, which passes the suggested 90% baseline-sanity threshold.

