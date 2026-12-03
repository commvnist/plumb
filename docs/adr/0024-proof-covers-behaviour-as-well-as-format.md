---
status: proposed
date: 2026-12-03
decision-makers: commvnist
---

# 24. Proof of a change covers the behaviour it changes, not only its format

## Context and problem statement

ADR 21 proves a change to plumb's text by cited authority and before/after samples of real output, "for each format it touches" (its drivers and Confirmation). CONTRIBUTING asks for samples of "the real outputs it changes". Most changes are not formats: a skill that now sends every change to the reviewer, a dependency version that waits a week, an incident that mitigates before diagnosing. Read by format, such a change lands on authority alone, the option (2) ADR 21 rejected because "no one sees what the change does to an agent's actual output". The 2026-12-03 review of plumb's own repository (round 15) found the cycle's sample plan following the narrower reading.

## Decision drivers

- Every claim rests on a run a skeptic can repeat (the north star).
- ADR 21's reason for rejecting option 2 applies to behaviour as much as to format.
- Cost: sampling every behaviour on every model is paid on every change.

## Considered options

1. Keep ADR 21's wording: samples for each format a change touches.
2. Samples for each output a change alters, behaviour included, on a case that reaches it; a change no case reaches is listed as owed in `plumb/evals/owed.md` and under the pull request's Unchecked.

## Pros and cons of the options

### 1. Formats only

- Good, because a format is cheap to sample and to measure.
- Bad, because a behaviour change lands unseen, the gap ADR 21 was written to close.

### 2. Behaviour as well

- Good, because each change is either seen on a real output or named as unseen.
- Bad, because more cases run per change, and the owed list grows where no case reaches a behaviour.

## Decision outcome

Option 2. Option 1 contradicts ADR 21's own reason for choosing samples.

### Consequences

- Good: a pull request's proof says, per change, where it was seen and where it wasn't.
- Bad: the cost of proof rises with the number of behaviours changed.
- Supersedes ADR 21's Confirmation once accepted; the rest of ADR 21 stands.

### Confirmation

A pull request changing plumb's text links samples for each changed behaviour or format on a case that reaches it, and lists each change no case reaches in `plumb/evals/owed.md` and under Unchecked.

## More Information

Reopened if sampling behaviour costs more than the failures it catches, shown by a cycle whose behaviour samples found nothing the format samples missed.
