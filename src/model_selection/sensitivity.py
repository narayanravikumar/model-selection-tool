"""Sensitivity analysis: how stable is the ranking if stakeholder priorities
shift a little? A recommendation that flips under small weight changes should
be presented to a client as a close call, not a clear winner.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .topsis import topsis


@dataclass(frozen=True)
class StabilityReport:
    win_probability: np.ndarray  # share of perturbed runs in which each option ranks first
    mean_rank: np.ndarray  # average 1 based rank per option
    samples: int


@dataclass(frozen=True)
class FlipPoint:
    criterion: int
    weight: float  # weight on this criterion at which the top option changes
    new_winner: int


def weight_stability(
    matrix: np.ndarray,
    weights: np.ndarray,
    benefit: np.ndarray,
    samples: int = 2000,
    concentration: float = 50.0,
    seed: int = 7,
) -> StabilityReport:
    """Monte Carlo: draw weights from a Dirichlet centred on the stakeholder's
    weights. Higher concentration means smaller perturbations."""
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    m = np.asarray(matrix).shape[0]
    rng = np.random.default_rng(seed)
    alpha = np.maximum(w * concentration, 1e-3)

    wins = np.zeros(m)
    rank_sum = np.zeros(m)
    for _ in range(samples):
        ws = rng.dirichlet(alpha)
        res = topsis(matrix, ws, benefit)
        wins[res.ranking[0]] += 1
        ranks = np.empty(m)
        ranks[res.ranking] = np.arange(1, m + 1)
        rank_sum += ranks
    return StabilityReport(win_probability=wins / samples, mean_rank=rank_sum / samples, samples=samples)


def flip_points(matrix: np.ndarray, weights: np.ndarray, benefit: np.ndarray, steps: int = 101) -> list[FlipPoint]:
    """One at a time analysis: for each criterion, sweep its weight from 0 to 1
    (other weights keep their relative proportions) and record the first weight,
    moving away from the current value, at which the winner changes."""
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    base_winner = int(topsis(matrix, w, benefit).ranking[0])
    flips: list[FlipPoint] = []
    grid = np.linspace(0.0, 1.0, steps)

    for c in range(len(w)):
        others = np.delete(w, c)
        others_sum = others.sum()
        best: FlipPoint | None = None
        for t in grid:
            if others_sum > 0:
                rest = others / others_sum * (1 - t)
            else:
                rest = np.full(len(others), (1 - t) / max(len(others), 1))
            trial = np.insert(rest, c, t)
            if trial.sum() <= 0:
                continue
            winner = int(topsis(matrix, trial, benefit).ranking[0])
            if winner != base_winner:
                if best is None or abs(t - w[c]) < abs(best.weight - w[c]):
                    best = FlipPoint(criterion=c, weight=float(t), new_winner=winner)
        if best is not None:
            flips.append(best)
    return flips
