---
status: proposed
date: 2026-12-01
decision-makers: commvnist
---

# 20. Operating a running system and writing docs each have their own skill

## Context and problem statement

Deploys were one sentence of plumb-ship and restoring service one paragraph of plumb-debug; incidents, runbooks, rotations, postmortems, retirement, documentation and data-built reports matched no skill's description, so those requests reached the agent without plumb.

## Decision drivers

- A request for the work loads the skill written for it (skill descriptions route; Anthropic's skill authoring guidance).
- Each skill holds one phase, so its description stays precise.
- Nothing already in plumb-ship or plumb-debug is lost.

## Considered options

1. Widen plumb-ship and plumb-debug to cover operations and docs.
2. Add plumb-operate (changing, watching, restoring and retiring a running system) and plumb-docs (docs and reports built from data).

## Decision outcome

Option 2. Option 1 would give plumb-ship over a dozen jobs and route an outage to a skill whose steps open with reproducing a bug.

### Consequences

- Good: every SDLC stage the agent takes part in has a route.
- Bad: two more skills to load; their boundaries with ship, debug and audit are stated in their descriptions.

### Confirmation

Routing probes operate-rollout, operate-outage, operate-postmortem and operate-rotate in plumb/evals/_fast/routing.py.
