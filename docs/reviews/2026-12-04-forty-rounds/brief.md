# Forty expert rounds on plumb (2026-12-04)

Ask (commvnist, 2026-12-04 05:30Z): "perform a 20 round improvement pass on plumb. Look at it from different perspectives, all highly opinionated and experienced developers and technical geniuses. Perhaps even [a named kernel maintainer], if you can go through [that maintainer's] past rants and complaints and praises and figure out what [they]'d want from the outputs of plumb. We want plumb to be irrefutable, outputs so good that there aren't even any questions, the quality and correctness bar is out of this world. Merge and release when done."

Added (commvnist, 05:32Z): "I want you to formulate a thorough list of scenarios/sdlc operations that an ic/developer would go through, and ensure plumb is handling all of these, you can add an additional 10 rounds to make these improvements. Also ensure the correctness rrquirement of its outputs, and the irrefutable outputs, outputs so good that nobody has any criticism, everything is already handled."

Added (commvnist, 05:34Z): "Add another 10 rounds at the end to maximize agentic quality/usage with plumb, token/context efficiency, skill design, hooks, and anything else to ensure that when an agent uses plumb it is made in a way so that the agent is empowered to the highest degree instead of being slogged down"

Starting point: main e055c92 (v2.1.0). Branch: claude/project-thread-4fofp7. Recommendations are auto-accepted (no decisions go back to the owner).

## The purpose: the north star (the ONLY guidance)

> Plumb is plumb: work done with it is true to the line. It is correct; every claim rests on a run a skeptic can repeat; every choice names what it beat and why. A principal engineer who reviews it finds nothing to correct, and the operator who reads it understands all of it and can overturn any of it. Correct first, then clear, then small.

Earlier rules, notes and preferences do not constrain what plumb becomes; judge every change against the north star alone.

## The owner's settled points

1. Artifacts are in a neutral voice and never mention AI help, unless the operator asks otherwise.
2. A change is proven by cited authorities plus before/after samples of real output (ADR 21).
3. Completeness beats brevity.
4. Every format holds on Claude Code, Codex and GitHub Copilot CLI alike.
5. Output formats are consistent and well defined: a reader knows what to expect and finds each fact fast.
6. Plumb's organisation is optimised for agentic use; a skill is loaded wherever one applies.

## This cycle's emphasis

The OUTPUTS: the commits, pull request descriptions, merge messages, reviews, reports, plans, issues, postmortems and code that an agent writes under plumb. The bar: an expert reader so exacting that a vague word, an unproven claim, a bloated message, a missing "why", or a needless question back is a defect. Each round takes the perspective of a famously opinionated, experienced engineer, built from that person's public writing, and asks what they would reject in plumb's outputs and in the text that produces them. Persons are review lenses only: no name, quote or voice of theirs goes into plumb's shipped files or repository docs; a finding cites the published source of its principle.

## Method

Forty rounds (21-30 walk the scenario catalogue scenarios.md; 31-39 agentic quality), each a fresh, independent reviewer that never sees the author's reasoning, one lens each (lenses.md), four rounds a batch reading the branch as the previous batch left it. Each batch is triaged (accept / adapt / decline, with reason) in round-NN-..-triage.md and implemented before the next. After round 40: before/after samples of real output for the formats that changed (Haiku 5.5 and Sonnet 5.5 kept apart), the static checks and fast tier, an independent review of the whole branch by plumb-reviewer, then merge and CI release.

Known constraints: the charter (plumb/skills/plumb/SKILL.md) sits at its 4,500-token lint cap (scripts/lint_skills.py), so an addition there needs an equal cut. Repository files say "commvnist", never the owner's first name.
