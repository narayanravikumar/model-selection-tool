"""Glue: turns a Problem into a ranked recommendation a stakeholder can read."""

from __future__ import annotations

import numpy as np

from .ahp import ahp_weights, matrix_from_judgements
from .schemas import Problem
from .sensitivity import flip_points, weight_stability
from .topsis import topsis


def resolve_weights(problem: Problem) -> tuple[np.ndarray, dict | None]:
    n = len(problem.criteria)
    if problem.pairwise:
        res = ahp_weights(matrix_from_judgements(n, problem.judgements()))
        ahp = {
            "consistency_ratio": round(res.consistency_ratio, 4),
            "is_consistent": res.is_consistent,
            "lambda_max": round(res.lambda_max, 4),
        }
        return res.weights, ahp
    weights = problem.weights or {}
    w = np.array([float(weights.get(c.key, 0.0)) for c in problem.criteria])
    if w.sum() <= 0:
        raise ValueError("weights must not all be zero")
    return w / w.sum(), None


def recommend(problem: Problem, samples: int = 2000) -> dict:
    x, b = problem.matrix(), problem.benefit()
    w, ahp = resolve_weights(problem)
    res = topsis(x, w, b)
    stab = weight_stability(x, w, b, samples=samples)
    flips = flip_points(x, w, b)

    ranked = [
        {
            "rank": r + 1,
            "name": problem.options[i].name,
            "score": round(float(res.scores[i]), 4),
            "win_probability": round(float(stab.win_probability[i]), 3),
            "mean_rank": round(float(stab.mean_rank[i]), 2),
            "notes": problem.options[i].notes,
        }
        for r, i in enumerate(res.ranking)
    ]
    winner = ranked[0]
    verdict = (
        "clear winner"
        if winner["win_probability"] >= 0.8
        else "likely winner, but check the close alternatives"
        if winner["win_probability"] >= 0.5
        else "close call: the ranking depends on exact priorities"
    )
    return {
        "title": problem.title,
        "weights": {c.key: round(float(w[i]), 4) for i, c in enumerate(problem.criteria)},
        "ahp": ahp,
        "ranking": ranked,
        "verdict": verdict,
        "flip_points": [
            {
                "criterion": problem.criteria[f.criterion].key,
                "current_weight": round(float(w[f.criterion]), 3),
                "flips_at_weight": round(f.weight, 3),
                "new_winner": problem.options[f.new_winner].name,
            }
            for f in flips
        ],
    }
