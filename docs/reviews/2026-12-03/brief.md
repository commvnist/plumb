# Thirty principal-engineer rounds on plumb (2026-12-03)

Ask (commvnist, 2026-12-03 05:24Z): "Run a 30 round audit again on the plumb, this is from two perspectives
- philosophy, methodology, principles, standards, and formats (non exhaustive list, if you can think of more items in that list, go for it)
- agentic usage enhancements, token efficiency, context maximizing, memory, etc.
Auto accept any recommendations, don't send me decisions. Merge and release at the end."

Starting point: main 92335f0 (v1.0.0). Branch: claude/project-thread-crf3za.

## The purpose: the north star (the ONLY guidance)

> Plumb is plumb: work done with it is true to the line. It is correct; every claim rests on a run a skeptic can repeat; every choice names what it beat and why. A principal engineer who reviews it finds nothing to correct, and the operator who reads it understands all of it and can overturn any of it. Correct first, then clear, then small.

Earlier rules, notes and preferences do not constrain what plumb becomes; judge every change against the north star alone. Past choices stand only where they meet it on merit.

## The owner's settled points

1. Artifacts are in a neutral voice and never mention AI help, unless the operator asks otherwise.
2. A change is proven by cited authorities plus before/after samples of real output (ADR 21).
3. Completeness beats brevity.
4. Every format holds on Claude Code, Codex and GitHub Copilot CLI alike.
5. Output formats are consistent and well defined: a reader knows what to expect and finds each fact fast, in the same place every time.
6. Plumb's organisation is optimised for agentic use; a skill is loaded and used wherever one applies.

## Open gaps carried from the twenty-round cycle

- Numbering restarts on each labelled line (Decided 1, 2, then Assumed 1) against Numbering's one sequence: Haiku 5.5 in 7 of 8 report and commit replies at 5ee2d90.
- Explanations (and sometimes reviews) set labels as bold paragraphs instead of `- **Label:**` bullets.
- Copilot CLI's hook payload is unrecorded.

## Method

Thirty rounds, each one fresh, independent principal-engineer reviewer (an agent that never sees the author's reasoning) under one lens from lenses.md: rounds 1-15 philosophy, methodology, principles, standards and formats; rounds 16-30 agentic use (token efficiency, context, memory, routing, portability). Rounds run in batches of up to three with distinct lenses, reading the branch as the previous batch left it; each batch is triaged (accept / adapt / decline, with reason) in round-NN-triage.md and implemented before the next batch. The owner delegated every recommendation: findings are decided here, with the reason recorded, and no decision goes back to him.

After round 30: before/after samples of real output for the formats that changed (Haiku 5.5 and Sonnet 5.5 kept apart), the fast eval tier, an independent review of the whole branch, then merge and CI release.

Repository files say "commvnist", never the owner's first name.
