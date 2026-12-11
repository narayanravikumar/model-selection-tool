from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from model_selection.api import app
from model_selection.engine import recommend
from model_selection.schemas import load_problem
from model_selection.sensitivity import flip_points, weight_stability

SAMPLE = Path(__file__).resolve().parents[1] / "data" / "options.sample.yaml"


def test_sample_runs_end_to_end():
    out = recommend(load_problem(SAMPLE), samples=300)
    assert len(out["ranking"]) == 4
    assert abs(sum(out["weights"].values()) - 1) < 1e-3
    assert out["ahp"] is not None
    probs = [r["win_probability"] for r in out["ranking"]]
    assert abs(sum(probs) - 1) < 1e-2


def test_clear_winner_is_stable():
    x = np.array([[1, 9], [5, 5], [9, 1]], dtype=float)
    b = np.array([True, True])
    rep = weight_stability(x, np.array([0.9, 0.1]), b, samples=300)
    assert rep.win_probability[2] > 0.9


def test_flip_point_found():
    x = np.array([[1, 9], [9, 1]], dtype=float)
    b = np.array([True, True])
    flips = flip_points(x, np.array([0.7, 0.3]), b)
    assert flips and all(f.new_winner == 0 for f in flips)


def test_api():
    c = TestClient(app)
    assert c.get("/health").json() == {"status": "ok"}
    sample = c.get("/sample").json()
    r = c.post("/rank", json=sample)
    assert r.status_code == 200
    assert r.json()["ranking"][0]["rank"] == 1
    bad = dict(sample, options=sample["options"][:1])
    assert c.post("/rank", json=bad).status_code == 422
