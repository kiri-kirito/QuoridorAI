# H3 Failure Report: AI 3 vs AI 1

## 1. Hypothesis

H3 predicted that AI 3 (Minimax with Alpha-Beta, default weights, depth 2) would beat AI 1 (BFS strategy) with a win-score rate above 50%.

The primary test was a paired permutation test using 25 pairs. Each pair used the same opening seed and one game with each starting player.

## 2. Corrected Experimental Result

The corrected paired CSV is `results/ai3_ai1.csv`.

| Measure | Agent-perspective result |
|---|---:|
| AI 3 wins | 19 |
| Draws | 0 |
| AI 3 losses | 31 |
| Games | 50 |
| Win-score rate | 38% |
| Mean paired-score difference | -0.12 |
| Paired permutation p-value | 0.179028 |

AI 3 therefore did not exceed the planned 50% success threshold.

The paired permutation test did not reject the null hypothesis of no difference. This means the experiment does not demonstrate that AI 3 is stronger than AI 1. It does not prove that AI 3 is weaker on every setting or that an implementation bug exists.

## 3. Required Interpretation

H3 failed in this 50-game paired randomized-opening experiment.

The result must be reported honestly as:

> AI 3 did not beat AI 1 beyond the 50% threshold in the corrected paired experiment. AI 3 scored 38%, with 19 wins, 31 losses, and no draws across 50 games; the paired permutation test was not significant (`p = 0.179028`).

The earlier P1/P2-only raw table was not used as the primary conclusion because the game score must be measured from the named agent's perspective.

## 4. Possible Causes

These are hypotheses, not proven explanations:

1. **Depth-2 search may be too shallow.**
   A two-ply search may not see the longer-term consequence of walls or route changes.

2. **Candidate-wall generation may exclude the effective move.**
   AI 3 searches only the candidate-move tree. The 10-position candidate-quality sample found no misses, but that sample is too small to rule out missed tactics in this match-up.

3. **AI 1's wall strategy may be difficult to exploit.**
   AI 1 places an effective wall when the opponent is strictly closer and the wall gain is at least 1. This creates a strong baseline defense for a rule-based wall strategy.

4. **Default evaluation weights may not suit AI 1.**
   AI 3 used default weights `[1.0, 1.0, 0.3, 0.3]`. GA-tuned weights were not used in this H3 test.

5. **The depth-2 candidate search may overreact to immediate path changes.**
   Wall placement can improve or worsen routes beyond the horizon, producing a horizon-effect risk noted in the project plan.

6. **Small sample and game noise.**
   Only 25 pairs were used. Pawn oscillations, opening variation, and tactical randomness can produce a high result variance.

7. **First-player effects were not removed completely by swapping.**
   The starting player was swapped within each pair, but only 25 pairs were available. The paired test is the correct analysis, but a larger experiment could change the result.

8. **Training, selection or implementation effects in AI 3.**
   The H3 test used AI 3, not AI 4. Alpha-Beta correctness was covered separately, so an equivalence failure is not indicated by this experiment. However, move ordering or shallow evaluation quality remains a possible strength limitation.

## 5. Evidence Against or In Favor of These Causes

No strong evidence currently proves one cause. Available evidence:

- The AI 2/AI 3 equivalence test is intended to verify that pruning does not change scores over the candidate tree.
- Candidate quality showed 0 misses across 10 hand-sampled positions, but this does not cover all tactical situations.
- The experiment used randomized openings, depth 2, and the candidate generator.
- AI 3 used the default weights rather than GA weights.
- The paired permutation test was significant for AI 4 vs AI 3 but not for AI 3 vs AI 1.

## 6. Actions to Investigate

1. Increase H3 to 50 pairs (100 games) rather than 25 pairs.
2. Rerun H3 at depth 3 and depth 1 for a depth study.
3. Add tactical AI 1 positions and compare selected moves.
4. Measure AI 3 node counts, move quality, effective-wall use, and cap/repetition outcomes.
5. Compare AI 3 against AI 1 with complete move generation on selected benchmark positions.
6. Rerun paired H3 with a larger held-out seed set.
7. Report AI 3 vs AI 1 as negative or inconclusive if the expanded result remains below 50%.

## 7. Final Conclusion

H3 is a failed experiment in the available Phase 7 paired data. It is not evidence that the software is broken. The honest conclusion is that depth-2 Alpha-Beta with default weights did not outperform BFS AI 1 in this small test.

## 8. If H3 Remains Failed

If the expanded experiment still gives AI 3 a win-score rate at or below 50%, H3 remains a negative finding rather than a project failure.

The final report should:

1. State the measured win-score rate, wins, draws, losses, paired effect size, permutation p-value, and confidence interval.
2. Report H3 as failed or not supported.
3. Not describe a 38% result or another below-50% result as a significant strength advantage.
4. Explain that the result may reflect shallow depth-2 search, candidate-move limitations, default weights, small sample size, or the strength of AI 1.
5. Keep H3 separate from H1 and H2; one hypothesis failing does not invalidate successful GA or Alpha-Beta evidence.

It does not invalidate the Must-tier implementation:

- BFS and the game rules remain valid.
- AI 2 and AI 3 can still satisfy the equivalence requirement.
- Alpha-Beta can still demonstrate node reduction over the same candidate tree.
- The GA comparison with AI 3 can remain successful under H1.
- The course objective is to compare algorithms honestly, not to guarantee that every planned hypothesis passes.

The result would provide useful evidence that Alpha-Beta pruning with the current depth-2 setup and default weights did not improve measured play against AI 1. It should lead to investigation through deeper search, complete-move tactical checks, more pairs, and candidate-generator measurement rather than changing the result after seeing it.

