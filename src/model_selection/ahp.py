"""AHP: Analytic Hierarchy Process, used here to turn stakeholder pairwise
judgements ("quality matters 3x more than latency") into criterion weights.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# Saaty's random consistency index, indexed by matrix size.
RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}

# A consistency ratio above this means the judgements contradict each other
# too much and should be revisited with the stakeholder.
CR_THRESHOLD = 0.10


@dataclass(frozen=True)
class AhpResult:
    weights: np.ndarray
    lambda_max: float
    consistency_index: float
    consistency_ratio: float

    @property
    def is_consistent(self) -> bool:
        return self.consistency_ratio <= CR_THRESHOLD


def matrix_from_judgements(n: int, judgements: dict[tuple[int, int], float]) -> np.ndarray:
    """Build a reciprocal pairwise matrix from upper triangle judgements.

    judgements[(i, j)] = how many times more important criterion i is than j
    (Saaty scale 1/9..9). Missing pairs default to 1 (equal importance).
    """
    a = np.ones((n, n))
    for (i, j), value in judgements.items():
        if i == j:
            continue
        if value <= 0:
            raise ValueError("pairwise judgements must be positive")
        a[i, j] = value
        a[j, i] = 1.0 / value
    return a


def ahp_weights(pairwise: np.ndarray) -> AhpResult:
    """Derive weights from a reciprocal pairwise comparison matrix using the
    principal eigenvector, and report Saaty's consistency ratio."""
    a = np.asarray(pairwise, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        raise ValueError("pairwise matrix must be square")
    n = a.shape[0]
    if n > max(RANDOM_INDEX):
        raise ValueError(f"AHP supports up to {max(RANDOM_INDEX)} criteria")
    if np.any(a <= 0):
        raise ValueError("pairwise matrix entries must be positive")
    if not np.allclose(a * a.T, 1.0, atol=1e-6):
        raise ValueError("pairwise matrix must be reciprocal: a[i, j] * a[j, i] == 1")

    eigvals, eigvecs = np.linalg.eig(a)
    k = int(np.argmax(eigvals.real))
    lambda_max = float(eigvals[k].real)
    w = np.abs(eigvecs[:, k].real)
    w = w / w.sum()

    ci = (lambda_max - n) / (n - 1) if n > 2 else 0.0
    ri = RANDOM_INDEX[n]
    cr = ci / ri if ri > 0 else 0.0
    return AhpResult(weights=w, lambda_max=lambda_max, consistency_index=ci, consistency_ratio=max(cr, 0.0))
