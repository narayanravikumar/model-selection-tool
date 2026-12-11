"""TOPSIS: Technique for Order of Preference by Similarity to Ideal Solution.

Ranks options by how close they are to an ideal option (best value on every
criterion) and how far they are from an anti ideal option (worst on every
criterion). Implemented directly in NumPy so every step can be explained.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class TopsisResult:
    scores: np.ndarray  # closeness coefficient per option, 0..1, higher is better
    ranking: np.ndarray  # option indices, best first
    ideal: np.ndarray
    anti_ideal: np.ndarray


def topsis(matrix: np.ndarray, weights: np.ndarray, benefit: np.ndarray) -> TopsisResult:
    """Score options with TOPSIS.

    matrix:  shape (options, criteria), raw values
    weights: shape (criteria,), non negative, normalised internally to sum to 1
    benefit: shape (criteria,), True where higher is better, False where lower is better
    """
    x = np.asarray(matrix, dtype=float)
    w = np.asarray(weights, dtype=float)
    b = np.asarray(benefit, dtype=bool)

    if x.ndim != 2:
        raise ValueError("matrix must be 2 dimensional (options x criteria)")
    m, n = x.shape
    if m < 2:
        raise ValueError("need at least two options to rank")
    if w.shape != (n,) or b.shape != (n,):
        raise ValueError("weights and benefit must have one entry per criterion")
    if np.any(w < 0) or w.sum() <= 0:
        raise ValueError("weights must be non negative and not all zero")
    if not np.all(np.isfinite(x)):
        raise ValueError("matrix contains missing or infinite values")

    w = w / w.sum()

    # 1. Vector normalisation so criteria on different scales are comparable.
    norms = np.linalg.norm(x, axis=0)
    norms[norms == 0] = 1.0
    r = x / norms

    # 2. Apply weights.
    v = r * w

    # 3. Ideal and anti ideal points, respecting criterion direction.
    ideal = np.where(b, v.max(axis=0), v.min(axis=0))
    anti = np.where(b, v.min(axis=0), v.max(axis=0))

    # 4. Euclidean distance to each.
    d_best = np.linalg.norm(v - ideal, axis=1)
    d_worst = np.linalg.norm(v - anti, axis=1)

    # 5. Closeness coefficient.
    denom = d_best + d_worst
    scores = np.divide(d_worst, denom, out=np.full(m, 0.5), where=denom > 0)

    ranking = np.argsort(-scores, kind="stable")
    return TopsisResult(scores=scores, ranking=ranking, ideal=ideal, anti_ideal=anti)
