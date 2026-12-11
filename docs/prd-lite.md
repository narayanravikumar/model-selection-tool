# PRD lite: model selection for a regulated client

## Situation
A UK bank wants an LLM for a complaint triage assistant. Engineering wants the most accurate model, finance wants the cheapest, compliance needs UK or EU data residency, and procurement worries about vendor lock in. Meetings go in circles because everyone argues from a different priority.

## Problem
There is no shared, explicit way to trade these priorities off, so the decision is made by whoever argues hardest, and it is reopened every time a new model is released.

## Users
- Decision owner (head of operations): needs a defensible recommendation.
- Stakeholders (engineering, finance, compliance, procurement): need their priority reflected.
- Forward deployed engineer: runs the workshop and owns the analysis.

## Goals
- Turn stakeholder judgements into explicit weights, and flag contradictory judgements.
- Rank options transparently, with every number traceable to an input.
- Show how robust the recommendation is, so a close call is presented as one.
- Re run in minutes when a new model or price appears.

## Non goals
- Measuring model quality. Quality scores come from the client's own golden set evaluation.
- Live price feeds. Prices are entered with a source and date.

## Success measures
- Stakeholders sign off on the weights in one workshop.
- The recommendation includes its win probability and flip points.
- A new option can be added and re ranked without code changes.

## Risks
- Garbage in: illustrative or stale numbers produce confident looking nonsense. Mitigation: every value carries a source and date in `notes`.
- False precision: small score differences presented as decisive. Mitigation: the stability report and verdict wording.
