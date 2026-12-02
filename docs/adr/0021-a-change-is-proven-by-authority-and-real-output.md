---
status: proposed
date: 2026-12-02
decision-makers: commvnist
---

# 21. A change to plumb's text is proven by cited authority and before/after samples of real output

## Context and problem statement

ADRs 10, 12, 14, 15 and 16 made the eval suite the gate for every change to plumb's text: a clause lands only when a case shows it moves behaviour, and goes when its case passes as often without it. Under that gate, practice no short case could reproduce (a commit body git parses as trailers, a log line carrying a token, a review body that hides its blocking findings) was never raised to the published best, and text that a case happens to pass on main would be removed. ADR 17 made the north star the bar for every rule; this record settles how a change to plumb's text shows it meets that bar.

## Decision drivers

- Every claim rests on evidence a skeptic can check (the north star).
- Practice reaches the strongest published authority for each artifact, including failures no short eval session reproduces.
- What a change does to real output is seen before it merges, for each format it touches.
- Cost: a gate that runs dozens of sessions per wording is paid on every change.

## Considered options

1. The eval gate of ADRs 10 to 16: a wording lands only on cases that show it moves behaviour; a clause whose case passes without it goes.
2. Cited authority alone.
3. Cited authority plus before/after samples of the real outputs the change affects, with an eval case added where one can show the change.

## Pros and cons of the options

### 1. The eval gate

- Good, because a measured difference is the strongest evidence a wording changes behaviour.
- Bad, because a failure the sandbox can't produce in a short session can't be fixed at all, and a clause guarding rare harm is deleted when its case happens to pass on main.

### 2. Cited authority alone

- Good, because it is cheap and reaches any practice an authority sets.
- Bad, because no one sees what the change does to an agent's actual output, so a wording that reads well but misleads lands unseen.

### 3. Authority plus before/after samples

- Good, because each change names the authority that sets its bar and shows its effect on real output, main against the branch, for the formats it touches; evals still run where they can show the change.
- Bad, because a few samples show an effect, not its rate; a behaviour that holds 70% of the time can look settled.

## Decision outcome

Option 3, as commvnist settled on 2026-12-01. Option 1 blocks the practice the north star asks for whenever the sandbox can't reproduce a failure, and option 2 leaves the effect on real output unseen.

### Consequences

- Good: a change lands on its cited authority and on samples of the output it changes, kept with its pull request; no clause is removed only because a case passes without it.
- Bad: rates are no longer measured by default; a change whose effect is a rate (routing, a behaviour that is sometimes skipped) still needs an eval case to show it.
- ADRs 10, 12, 14, 15 and 16 are superseded once this record is accepted; the eval harness stays as a tool.

### Confirmation

A pull request changing plumb's text cites the authority for each change and links before/after samples of real output (main against the branch, each agent model apart) for each format it touches.
