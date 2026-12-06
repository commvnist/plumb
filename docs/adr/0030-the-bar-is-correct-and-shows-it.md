---
status: accepted
decision-makers: commvnist
date: 2026-12-06
---

# 30. The bar is work that is correct and shows it

## Context and problem statement

[ADR 17](0017-the-north-star-is-the-bar.md) made one sentence the bar for every rule, step and format: "Plumb is plumb: work done with it is true to the line. It is correct; every claim rests on a run a skeptic can repeat; every choice names what it beat and why." It said that sentence opens the charter and plumb/README.md.

The charter rewritten for this release opens differently (`plumb/skills/plumb/SKILL.md`, its first paragraph):

> Work done with plumb is correct and shows it. Every claim rests on a run or read a skeptic can repeat. Every choice names the strongest alternative and why it lost. A principal engineer reviewing it finds nothing to correct; the operator reading it understands all of it and can overturn any of it. Where these pull apart: correct first, then clear, then small.

A change to any part of an accepted record is a new record that supersedes it (plumb-plan's records.md), so the opening in force needs one.

Sources for the decision, which was made in the rebuild before this record was written:
- The charter's opening paragraph at this release, quoted above.
- The rebuild's comparison review of 2026-12-06 ([docs/reviews/2026-12-06-rebuild/comparison.md](../reviews/2026-12-06-rebuild/comparison.md)), which judged each charter sentence by whether an operator understands it on first reading.

## Decision drivers

- ADR 17's drivers stand: the operator can check every claim and overturn every choice; practice meets the strongest published authority; one sentence an agent can apply to cases no rule lists.
- Every word of the bar is understood on first reading by an operator who has not read plumb.
- A claim may rest on a read as well as a run, since the charter's Evidence part counts both.
- The bar says which quality wins when two conflict.

## Considered options

1. Keep ADR 17's sentence, "Plumb is plumb: work done with it is true to the line. …".
2. The rewritten opening, quoted above.

## Pros and cons of the options

### 1. Keep ADR 17's sentence

- Good, because nothing that quotes it changes.
- Bad, because "plumb is plumb" and "true to the line" are wordplay a reader must decode before the sentence says anything.
- Bad, because "a run a skeptic can repeat" leaves out a read, which the charter accepts as evidence for what text says.
- Bad, because "what it beat" lets a choice name a weak alternative.

### 2. The rewritten opening

- Good, because each sentence states one checkable property in plain words.
- Good, because "the strongest alternative and why it lost" rules out naming a straw alternative.
- Good, because "correct first, then clear, then small" keeps ADR 17's order of priority as a sentence of its own.
- Bad, because a text that quotes ADR 17's sentence (plumb/README.md did) must be rewritten.

## Decision outcome

Option 2. It keeps every clause of ADR 17's bar and states each without wordplay, adds reads as evidence, and asks for the strongest alternative rather than any. It opens the charter, and plumb/README.md quotes its first sentence.

### Consequences

- Good: the README and the charter state one bar in the same words.
- Bad: a project that quoted ADR 17's sentence in its own instruction files quotes a bar no longer in force; the wording, not the standard, changed.

### Confirmation

The charter's first paragraph holds the bar, and plumb/README.md's first bold sentence quotes its first sentence. A review of any plumb change asks whether the work meets it.

## More information

commvnist's request of 2026-12-06 for the rebuild gave "full authority to rewrite, restructure, add, merge or delete anything, including the charter, skills, agents, hooks, evals, ADRs, formats and the repo layout ... record decisions as ADRs ... After an independent final review, merge and release." This record is accepted under that request, as [ADR 29](0029-thirteen-report-labels.md) is.

This record supersedes ADR 17 whole, restating its standard above. ADR 17's status reads `superseded by ADR 30`. It is reopened if operators misread the opening, or if a rule is found that the bar cannot judge.
