# ADR 0001: TOPSIS for ranking, AHP for weights

**Status:** accepted

## Context
We need to rank a handful of options (usually 3 to 10) on 4 to 7 criteria with different units and directions (cost lower is better, quality higher is better). Stakeholders struggle to state numeric weights directly but can answer pairwise questions.

## Options considered
1. **Weighted sum.** Simple, but needs manual normalisation and lets a huge value on one criterion compensate for terrible values elsewhere without any signal.
2. **TOPSIS.** Normalises automatically, scores by distance to ideal and anti ideal points, and is easy to explain geometrically.
3. **Full AHP for everything.** Pairwise comparisons of every option on every criterion. Gives consistency checks, but the number of questions grows quickly (options squared times criteria).
4. **Pareto front only.** Shows non dominated options but gives no single recommendation, which a decision owner usually needs.

## Decision
Use **AHP only to derive criterion weights** (few questions: n(n-1)/2 for n criteria, with a consistency check), and **TOPSIS to rank options** from measured values.

## Consequences
- Weight elicitation takes one short workshop; inconsistency is caught by the consistency ratio.
- Option values come from measurements, not opinions.
- TOPSIS can suffer rank reversal when options are added or removed. Mitigated by re running the stability analysis on the final shortlist and documenting the shortlist.

**Cost line:** negligible compute (milliseconds); the main cost is one stakeholder workshop of about an hour.
