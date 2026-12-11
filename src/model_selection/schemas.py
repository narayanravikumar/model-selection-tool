from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml
from pydantic import BaseModel, Field, model_validator


class Criterion(BaseModel):
    key: str
    label: str
    benefit: bool = Field(description="True if higher is better")
    unit: str = ""


class Option(BaseModel):
    name: str
    values: dict[str, float]
    notes: str = ""


class Problem(BaseModel):
    title: str = "Model selection"
    criteria: list[Criterion]
    options: list[Option]
    weights: dict[str, float] | None = None
    # Pairwise judgements as {"quality>cost": 3}: quality is 3x as important as cost.
    pairwise: dict[str, float] | None = None

    @model_validator(mode="after")
    def check(self) -> Problem:
        keys = [c.key for c in self.criteria]
        if len(set(keys)) != len(keys):
            raise ValueError("criterion keys must be unique")
        if len(self.options) < 2:
            raise ValueError("need at least two options")
        for o in self.options:
            missing = set(keys) - set(o.values)
            if missing:
                raise ValueError(f"option '{o.name}' is missing values for {sorted(missing)}")
        if self.weights is None and self.pairwise is None:
            self.weights = {k: 1.0 for k in keys}
        return self

    def matrix(self) -> np.ndarray:
        return np.array([[o.values[c.key] for c in self.criteria] for o in self.options], dtype=float)

    def benefit(self) -> np.ndarray:
        return np.array([c.benefit for c in self.criteria])

    def judgements(self) -> dict[tuple[int, int], float]:
        idx = {c.key: i for i, c in enumerate(self.criteria)}
        out: dict[tuple[int, int], float] = {}
        for pair, value in (self.pairwise or {}).items():
            if ">" not in pair:
                raise ValueError(f"pairwise key '{pair}' must look like 'a>b'")
            a, b = (s.strip() for s in pair.split(">", 1))
            if a not in idx or b not in idx:
                raise ValueError(f"unknown criterion in '{pair}'")
            out[(idx[a], idx[b])] = float(value)
        return out


def load_problem(path: str | Path) -> Problem:
    with open(path, encoding="utf-8") as f:
        return Problem.model_validate(yaml.safe_load(f))
