#pragma once 
#include "types.h"
#include "phase.h"
#include <algorithm>

struct EvalContext;
struct Trace;
class PawnTable;

inline int tapered(EvaluationResult score, int game_phase) {
	game_phase = std::clamp(game_phase, 0, MAX_GAME_PHASE);
	return (score.mg_score * game_phase + score.eg_score * (24 - game_phase)) / 24;
}

template <bool isTracing>
void eval_mobility(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_rook_activity(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_minor_pieces(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_bishop_pair(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_bad_bishop(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_trapped_minor(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_fianchetto_bishop(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_outpost(EvaluationResult& score, const EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_pawns(EvaluationResult& score, EvalContext& ctx, PawnTable* pawn_table, Trace* trace);

template <bool isTracing>
void eval_cacheable_pawns(EvaluationResult& score, EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_iso_passed(EvaluationResult& score, EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_dynamic_pawns(EvaluationResult& score, EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_backward(EvaluationResult& score, EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_double_pawns(EvaluationResult& score, EvalContext& ctx, Trace* trace);

template <bool isTracing>
void eval_king_safety(EvaluationResult& score, const EvalContext& ctx, Trace* trace);


