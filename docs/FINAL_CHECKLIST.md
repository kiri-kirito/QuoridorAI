# QuoriGen AI Final Checklist

## Completed

- [x] Full game-state, rules, walls, jumps, apply/undo, repetition and turn-cap implementation
- [x] BFS and wall-blocking implementation
- [x] PvP Pygame play
- [x] Random AI and BFS AI
- [x] Minimax and Alpha-Beta implementation
- [x] Complete and candidate move generators
- [x] GA package, checkpoint/resume, held-out opponents and `weights.json`
- [x] Randomized-opening Phase 7 match-up CSVs
- [x] Corrected paired AI 4 vs AI 3 and AI 3 vs AI 1 experiments
- [x] Statistics helpers and tests
- [x] Candidate-quality benchmark
- [x] Python 3.15.2 dependency setup
- [x] Full unittest suite passing
- [x] Minimal PvAI mode connected to Random, AI 3, and AI 4 agents
- [x] PvAI AI-thinking label and 2-second AI move limit
- [x] Tactical-position tests
- [x] Round-robin runner
- [x] Ablation runner
- [x] 50-position candidate-quality benchmark
- [x] Phase 7 CSV audit tool
- [x] Git repository and remediation commit
- [x] H4 held-out comparison runner
- [x] Normal-opening experiment option
- [x] Human playtest protocol
- [x] Demo script and presentation outline

## Missing or Incomplete

- [ ] Random-search baseline full 480-candidate run
- [ ] Human playtest data (protocol is prepared)
- [ ] Normal-opening exploratory experiments
- [ ] Transposition table
- [ ] Backup demo video
- [ ] Course-template report formatting

## Main Risks

- Full experiment cost is high.
- The available 50-game match-up samples are small.
- The PvAI UI is not yet connected to the headless agents.
- GA and random-search results can be noisy.
- H3 failed: the corrected paired run gave AI 3 19 wins and 31 losses against AI 1, a 38% win-score rate. This is below the planned >50% threshold, and the paired permutation test was not significant (`p = 0.179028`). H3 is therefore not supported; report it as a negative result.
- Full H3 failure evidence and possible causes are documented in `docs/H3_FAILURE_REPORT.md`. The report separates confirmed observations from unproven hypotheses.
- The complete audit is recorded in `docs/PROJECT_ISSUES.md`.
