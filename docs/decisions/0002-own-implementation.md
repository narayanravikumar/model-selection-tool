# ADR 0002: Implement the methods directly instead of using a library

**Status:** accepted

## Context
Libraries such as pymcdm provide TOPSIS and AHP. Clients in regulated industries need to understand and audit how a recommendation was produced.

## Decision
Implement TOPSIS, AHP and the sensitivity analysis in about 150 lines of NumPy, with each step commented, and test them against hand calculations and known properties (dominance, scale invariance, perfect consistency).

## Consequences
- Every number in the output can be explained step by step to a reviewer.
- No dependency risk beyond NumPy.
- We own correctness, so tests cover the core properties.

**Cost line:** about a day of extra build and test time, in exchange for full auditability.
