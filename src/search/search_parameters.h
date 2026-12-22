#pragma once

inline constexpr int MATE_SCORE = 32000;
inline constexpr int MAX_PLY = 128;
inline constexpr int MATE_THRESHOLD = MATE_SCORE - MAX_PLY;

// Pawn-cache entries per worker: 2^PAWN_TABLE_SIZE_LOG2.
inline constexpr int PAWN_TABLE_MIN_SIZE_LOG2 = 2;
inline constexpr int PAWN_TABLE_MAX_SIZE_LOG2 = 20;
inline int PAWN_TABLE_SIZE_LOG2 = 12;

// For Pruning and search 
inline int FUTILITY_MARGIN_D1 = 231;
inline int FUTILITY_IMPROVING_BONUS = 0;
inline int FUTILITY_MARGIN_D2 = 481;
inline int MAX_QUIET_PLY = 7;

// --- NEU: Late Move Reduction (LMR) ---
inline int LMR_MIN_DEPTH = 2;
inline int LMR_FIRST_REDUCED_MOVE = 5;
inline int LMR_REDUCTION_AMOUNT = 2;

// --- NEU: Null Move Pruning (NMP) ---
inline int NMP_MIN_DEPTH = 5;
inline int NMP_REDUCTION = 2;
inline int NMP_DEPTH_DIVISOR = 6;
inline int NMP_EVAL_DIVISOR = 200;
inline int NMP_MAX_EVAL_REDUCTION = 2;

// --- NEU: Move Ordering ---
inline int TT_STAGE = 7;
inline int PROMO_STAGE = 6;
inline int MVV_LVA_STAGE = 5;
inline int KILLER_STAGE = 4;
inline int COUNTERMOVE_STAGE = 3; 
inline int QUIET_STAGE = 2;
inline int LOSING_CAPTURE_STAGE = 1; 
 
inline int CAPTURE_SCORE_TIEBREAK_DIVISOR = 14;

// --- NEU: History Heuristic ---
inline int HISTORY_BONUS_MULTIPLIER = 8;  // bonus = depth * depth * multiplier

// --- NEU: Aspiration Window ---
inline int ASPIRATION_WINDOW_INITIAL = 42;
inline double ASPIRATION_WINDOW_MULTIPLIER = 2.6458;

// --- NEU: Time Management ---
inline int MOVE_OVERHEAD_MS = 50;
inline double MOVES_TO_GO = 37;
inline double MOVES_TO_GO_MG = 23;
inline double MOVES_TO_GO_EG = 35;
inline int MOVE_COUNT_THRESHOLD = 20;
inline double MIN_MOVES_TO_GO = 10;
inline double MAX_MOVES_TO_GO = 70;
inline double INC_USAGE_FACTOR = 0.9146;   
inline double MOVE_COUNT_WEIGHT = 0.1;
inline double REFERENCE_TIME = 300000.0; // 5 minutes
inline double MAX_MULTIPLIER_FAST = 1.4907;
inline double MAX_MULTIPLIER_SLOW = 2.5;
constexpr int RECENT_BEST_MOVE_WINDOW = 6;
inline double TIME_CHANGES_COUNT_BIG = 0.1;
inline double TIME_CHANGES_COUNT_MEDIUM = 0.0404 ;
inline double TIME_CHANGES_COUNT_SMALL = 0.0017;
inline int    DELTA_BEST_SCORE = 270;
inline double VOLATILITY_DIV = 202.38;
inline double EXTRA_BEST_BASE = 0.0731;
inline double EXTRA_BEST_FLIP = 0.0015;
inline double EXTRA_BEST_WEIGHT = 1.0081;
inline double MAX_MOVE_COUNT_REDUCTION = 8.0;




inline double TIME_MARGIN = 0.4083;
inline double LOG_BASE = 0.299;
inline double LOG_DIV = 3.837;
// Quiet LMR base, split by whether the static eval is improving.
// Both start at the old Q_LOG_BASE, so the defaults change nothing.
inline double Q_LOG_BASE_IMPROVING = 1.296;
inline double Q_LOG_BASE_NOT_IMPROVING = 1.296;
inline double Q_LOG_DIV = 3.2079;

// --- NEU: Root Move Perturbation (Multi-Threading) ---
inline int ROOT_PERTURBATION_MIN_HELPERS = 2; 
inline int ROOT_PERTURBATION_MIN_BAND_SIZE = 6;
inline int ROOT_PERTURBATION_MAX_BAND_SIZE = 16;

inline int REVERSE_FUTILITY_MAX_DEPTH = 7;
inline int REVERSE_FUTILITY_MARGIN = 138;
inline int RFP_IMPROVING_BONUS = 0;

inline int PAWN_PUSH_SCORE1 = 52;
inline int PAWN_PUSH_SCORE2 = 20;
inline int PAWN_PUSH_SCORE3 = 40;
inline int PAWN_PUSH_SCORE4 = 156;
inline int PAWN_PUSH_SCORE5 = 10;
inline int PAWN_PUSH_SCORE6 = 65;
