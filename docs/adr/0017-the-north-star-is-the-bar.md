---
status: superseded by ADR 30
date: 2026-12-01
decision-makers: commvnist
---

# 17. The north star is the bar for every rule, step and format

## Context and problem statement

The charter opened with "The reviewer must vouch for every line", a bar narrower than what plumb is meant to deliver, and earlier changes were judged by whether evals could prove them, so practice no eval covered was never raised to the published best. What single standard should every rule, step and format answer to?

## Decision drivers

- The operator can check every claim and overturn every choice.
- Practice meets the strongest published authority for each artifact.
- One sentence an agent can apply to cases no rule lists.

## Considered options

1. "The reviewer must vouch for every line" (the prior opening).
2. "Work done with plumb is true by construction … every choice is the best one available" (first wording).
3. "Plumb is plumb: work done with it is true to the line. It is correct; every claim rests on a run a skeptic can repeat; every choice names what it beat and why. A principal engineer who reviews it finds nothing to correct, and the operator who reads it understands all of it and can overturn any of it."

## Pros and cons of the options

### 1. "The reviewer must vouch for every line"

- Good, because it is short and puts the reviewer's trust first.
- Bad, because it says nothing of the operator's understanding or veto, nor of what evidence a claim needs.

### 2. "True by construction … the best one available"

- Good, because it sets the highest ambition.
- Bad, because neither "by construction" nor "best available" can be checked by anyone, which fails the driver that every claim be checkable, and it omits the operator's veto.

### 3. "True to the line … can overturn any of it"

- Good, because each clause is checkable (a repeatable run, a named alternative, a reviewer's finding, the operator's understanding) and it includes the veto.
- Bad, because it is longer than option 1 and loads in every session.

## Decision outcome

Option 3, chosen by commvnist on 2026-12-01. It opens the charter and plumb/README.md. Option 1 is narrower (it names only the reviewer); option 2 claims what nobody can check ("by construction", "the best available") and leaves out the operator's power to overturn a choice.

### Consequences

- Good: every rule can be tested against one sentence; the operator's veto is part of the standard.
- Bad: the bar is higher than any eval case can fully grade, so some changes land on cited authority and samples of real output rather than measured pass rates.

### Confirmation

A review of any plumb change asks whether the work meets option 3's sentence.
