# ADR 0003: Report stability, not just a ranking

**Status:** accepted

## Context
TOPSIS always produces a strict ranking, even when the top options differ by 0.01. Presenting that as a clear recommendation gives false precision.

## Decision
Every recommendation includes:
- **Win probability** from 2,000 Monte Carlo weight perturbations (Dirichlet centred on the stakeholder weights).
- **Flip points**: per criterion, the weight at which the winner changes.
- **A verdict** in plain English: clear winner (80% or more), likely winner (50% to 80%), or close call.

## Consequences
- Close calls are visible, so the client can decide on secondary factors deliberately.
- The concentration parameter (50) sets how far weights move; this is a judgement call and is documented.

**Cost line:** about 2,000 TOPSIS runs per request, well under a second.
