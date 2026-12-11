# Model Selection Decision Tool

Helps a business choose between LLM models or vendors when the decision involves more than accuracy. Stakeholders state their priorities across cost, quality, latency, data residency and vendor risk. The tool ranks the options with **TOPSIS**, derives weights from stakeholder judgements with **AHP**, and runs a **sensitivity analysis** that shows whether the recommendation is a clear winner or a close call.

This is the conversation every forward deployed engineer has with a client: "which model should we use?" The honest answer is usually "it depends on what you value", and this tool makes that dependency explicit.

> Sample data in `data/options.sample.yaml` is illustrative, not real benchmarks or prices. Replace it with measured numbers before using the output for a real decision.

## What it does

1. **Weights from a stakeholder workshop (AHP).** Instead of asking people to invent percentages, ask pairwise questions: "how much more important is quality than cost?" AHP turns those answers into weights and reports a consistency ratio. Above 0.10 means the answers contradict each other and should be revisited.
2. **Ranking (TOPSIS).** Each option is scored by its distance from an ideal option (best on every criterion) and from an anti ideal option (worst on every criterion).
3. **Stability (sensitivity analysis).**
   - Monte Carlo: perturb the weights thousands of times around the stakeholders' values and report how often each option wins.
   - Flip points: for each criterion, the weight at which the winner changes.

Example output on the sample data:

```
1. Mid tier model B (EU region)       score 0.787  wins 47% of perturbed runs
2. Small fast model C                 score 0.771  wins 28% of perturbed runs
3. Open weights model D (self hosted) score 0.753  wins 25% of perturbed runs
4. Frontier model A (US hosted API)   score 0.175  wins 0% of perturbed runs

Verdict: close call: the ranking depends on exact priorities
  If cost weight moves from 0.15 to 0.21, Small fast model C wins
```

That verdict is the point: the top three are close, so the client should hear "B, but C is nearly as good if cost matters a little more", not "B wins".

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Command line
python -m model_selection.cli data/options.sample.yaml

# Web app on http://localhost:8080
uvicorn model_selection.api:app --port 8080
```

Write your own problem as YAML (see the sample): criteria with a direction (`benefit: true` if higher is better), options with values, and either `weights` or `pairwise` judgements.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Web UI: sliders for priorities, live ranking, flip points |
| GET | `/sample` | Sample problem |
| POST | `/rank` | Rank a problem (same shape as the YAML, as JSON) |
| GET | `/health` | Health check |

## Deploy to Cloud Run

```bash
gcloud run deploy model-selection --source . --region europe-west2 --allow-unauthenticated
```

## Project layout

```
src/model_selection/
  topsis.py       TOPSIS, implemented in NumPy step by step
  ahp.py          AHP weights (principal eigenvector) and consistency ratio
  sensitivity.py  Monte Carlo weight stability and one at a time flip points
  engine.py       Turns a problem into a readable recommendation
  api.py, cli.py  Interfaces
docs/
  prd-lite.md     The problem as a client engagement
  decisions/      Architecture decision records
```

## Tests and quality

```bash
pytest && ruff check src tests && mypy src
```

CI runs all three on every push.

## Decisions

- [ADR 0001: TOPSIS for ranking, AHP for weights](docs/decisions/0001-topsis-and-ahp.md)
- [ADR 0002: Implement the methods directly instead of using a library](docs/decisions/0002-own-implementation.md)
- [ADR 0003: Report stability, not just a ranking](docs/decisions/0003-report-stability.md)

  
