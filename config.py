"""QuoriGen AI configuration constants (Appendix B.1 of PLAN.md)."""

# Board
BOARD_SIZE = 9
WALLS_PER_PLAYER = 10

# Game limits
MAX_PLIES = 200                  # reaching the cap = draw, end_reason "turn_cap"
REPETITION_LIMIT = 3             # same state, same player to move -> draw, end_reason "repetition"

# Search
DEFAULT_DEPTH = 2                # depth is counted in plies
MAX_DEPTH = 3
HUMAN_MOVE_TIME_LIMIT = 2.0      # seconds, iterative deepening (not used in experiments)

# Openings
RANDOM_OPENING_PLIES = 4         # randomized-opening group only

# Evaluation
DEFAULT_WEIGHTS = [1.0, 1.0, 0.3, 0.3]     # w1..w4, w1 fixed at 1
WIN_SCORE = 1_000_000

# Genetic Algorithm
GA_FIXED_W1 = 1.0
GA_MIN_W2 = 0.1
USE_CANDIDATE_MOVES = True
K_CANDIDATE_WALLS = 16

# Seeds and reproducibility
MASTER_SEED = 366
PYTHONHASHSEED = 0               # set in the environment for experiments

# GA fitness and ranking (lexicographic: win_points, path_adv, -ind_id)
FITNESS_PATH_CLIP = 10

# GA training parameters
GA_GAMES_PER_INDIVIDUAL = 16
GA_REFINE_TOP = 6
GA_REFINE_EXTRA_GAMES = 32       # 16 original + 32 new = 48 games for the refined top 6
GA_SELECTION_GAMES = 48

# Disjoint seed ranges (a test checks they do not overlap)
TRAIN_SEED_BASE = 10_000
SELECTION_SEED_BASE = 500_000
HELDOUT_SEED_BASE = 900_000
