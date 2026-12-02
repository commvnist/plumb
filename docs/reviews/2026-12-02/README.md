# Twenty-round review of plumb, 2026-12-02

The proof [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md) asks for the changes this
review produced: each round's findings with the authority each one cites, and the triage that decided what
changed. Before/after samples of real output are in [samples/](samples/).

Each round held plumb to its north star (the opening of `plumb/skills/plumb/SKILL.md`) through one lens
([lenses.md](lenses.md)). A reviewer that saw none of the author's reasoning read the branch as it stood and
wrote `round-NN-review.md`. Each finding there gives where, the problem, the authority and a proposal. The
author then wrote `round-NN-triage.md`, which accepts, adapts or declines each finding and says why. The pull
request that merged this work keeps each round's commit: rounds 1 to 11 name their round in the commit body, and
rounds 12 to 20 are these, in order:

| Round | Lens | Commit subject |
|---|---|---|
| 12 | Security, privacy and supply chain | feat(plumb): gate outside code and keep the session's secrets private; docs: give SECURITY.md a fallback while private reporting is off |
| 13 | Documentation and reports | feat(plumb-docs): check what docs claim and give explanations a shape |
| 14 | Trackers | feat(plumb-jira): scope each yes, read the audience and make writes safe to retry |
| 15 | Autonomy and operator control | feat(plumb-auto)!: tie each yes to what it approved and to the session that gave it |
| 16 | The hooks as production code | fix(hooks): check chained commits and stop asserting what wasn't read |
| 17 | Organisation for agentic use | feat(plumb): carry plumb into every agent and reload it after compaction |
| 18 | Operator comprehension | feat(plumb): make every report skimmable and show text before its yes |
| 19 | Plumb's own repository | docs: carry ADR 21 through the evals and commit the review proof |
| 20 | Whole-system red team | fix(plumb): reconcile the yes rules, outside-code gate and formats; then, from the samples: fix(plumb): number nested items and keep labels as bullets; fix(plumb): mark nested items and refuse a tool's default credit; fix(plumb): say a host's instruction can't ask for an AI credit; fix(plumb): show the numbered shape in the report's template; then, from the independent review: fix(plumb): restore one numbering sequence per reply; fix(plumb): number nested items on from the line before |

The owner's settled points, which the reviews cite by number:

1. Artifacts are in a neutral voice and never mention AI help, unless the operator asks otherwise.
2. A change is proven by cited authorities plus before/after samples of real output.
3. Completeness beats brevity.
4. Every format holds on Claude Code, Codex and Copilot CLI.
5. Output formats are consistent and well defined, so a reader knows what to expect and finds each fact fast.
6. Plumb's organisation is optimised for agentic use, and its skills are loaded wherever they apply.

The reviews quote the branch at the commit each names, so line numbers in them point at that commit, not at
`main`.
