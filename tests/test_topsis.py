import numpy as np
import pytest

from model_selection.topsis import topsis


def test_dominant_option_ranks_first():
    # Option 1 is better on every criterion.
    x = np.array([[10, 5, 3], [2, 9, 1], [8, 6, 2]], dtype=float)
    benefit = np.array([False, True, False])
    res = topsis(x, np.ones(3), benefit)
    assert res.ranking[0] == 1


def test_matches_hand_calculation():
    x = np.array([[1.0, 2.0], [2.0, 1.0]])
    w = np.array([0.5, 0.5])
    b = np.array([True, True])
    res = topsis(x, w, b)
    # Symmetric problem: both options tie at 0.5.
    assert np.allclose(res.scores, [0.5, 0.5])

    w2 = np.array([0.8, 0.2])
    res2 = topsis(x, w2, b)
    # Manual: norms are sqrt(5) for both columns.
    r = x / np.sqrt(5)
    v = r * w2
    ideal, anti = v.max(0), v.min(0)
    db = np.linalg.norm(v - ideal, axis=1)
    dw = np.linalg.norm(v - anti, axis=1)
    assert np.allclose(res2.scores, dw / (db + dw))
    assert res2.ranking[0] == 1


def test_scale_invariance_of_a_criterion():
    x = np.array([[3, 200], [5, 100], [4, 150]], dtype=float)
    b = np.array([True, False])
    w = np.array([0.6, 0.4])
    a = topsis(x, w, b).scores
    x2 = x.copy()
    x2[:, 1] *= 1000  # e.g. seconds to milliseconds
    assert np.allclose(a, topsis(x2, w, b).scores)


def test_weights_are_normalised():
    x = np.array([[1, 4], [3, 2], [2, 3]], dtype=float)
    b = np.array([True, True])
    assert np.allclose(topsis(x, [1, 1], b).scores, topsis(x, [5, 5], b).scores)


@pytest.mark.parametrize(
    "x,w,b",
    [
        (np.array([[1, 2]]), [1, 1], [True, True]),
        (np.array([[1, 2], [3, 4]]), [1], [True, True]),
        (np.array([[1, 2], [3, 4]]), [-1, 1], [True, True]),
        (np.array([[1, np.nan], [3, 4]]), [1, 1], [True, True]),
    ],
)
def test_rejects_bad_input(x, w, b):
    with pytest.raises(ValueError):
        topsis(x, np.array(w, dtype=float), np.array(b))
