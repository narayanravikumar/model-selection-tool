from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from .engine import recommend
from .schemas import Problem, load_problem

ROOT = Path(__file__).resolve().parent
SAMPLE = Path(os.environ.get("SAMPLE_PROBLEM", "data/options.sample.yaml"))

app = FastAPI(title="Model Selection Decision Tool", version="0.1.0")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/sample", response_model=Problem)
def sample() -> Problem:
    return load_problem(SAMPLE)


@app.post("/rank")
def rank(problem: Problem) -> dict:
    try:
        return recommend(problem)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
