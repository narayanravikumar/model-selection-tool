import numpy as np
import pytest

from model_selection.ahp import ahp_weights, matrix_from_judgements


def test_perfectly_consistent_matrix_recovers_weights():
    true_w = np.array([0.5, 0.3, 0.2])
    a = true_w[:, None] / true_w[None, :]
    res = ahp_weights(a)
    assert np.allclose(res.weights, true_w, atol=1e-6)
    assert res.consistency_ratio == pytest.approx(0.0, abs=1e-6)
    assert res.is_consistent


def test_inconsistent_judgements_are_flagged():
    # a > b, b > c, but c strongly > a: a cycle.
    a = matrix_from_judgements(3, {(0, 1): 5, (1, 2): 5, (0, 2): 1 / 9})
    res = ahp_weights(a)
    assert not res.is_consistent


def test_matrix_from_judgements_is_reciprocal():
    a = matrix_from_judgements(3, {(0, 1): 3, (1, 2): 2})
    assert np.allclose(a * a.T, 1.0)
    assert a[0, 2] == 1.0


def test_rejects_non_reciprocal():
    with pytest.raises(ValueError):
        ahp_weights(np.array([[1, 3], [3, 1]], dtype=float))
