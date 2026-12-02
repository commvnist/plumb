# Twenty-round review of plumb, 2026-12-02

The proof [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md) asks for the changes this
review produced: each round's findings with the authority each one cites, and the triage that decided what
changed. Before/after samples of real output are in [samples/](samples/).

Each round held plumb to its north star (the opening of `plumb/skills/plumb/SKILL.md`) through one lens
([lenses.md](lenses.md)). A reviewer that saw none of the author's reasoning read the branch as it stood and
wrote `round-NN-review.md`. Each finding there gives where, the problem, the authority and a proposal. The
author then wrote `round-NN-triage.md`, which accepts, adapts or declines each finding and says why. The commit
that made each round's changes names the round in its body.

The owner's settled points, which the reviews cite by number:

1. Artifacts are in a neutral voice and never mention AI help, unless the operator asks otherwise.
2. A change is proven by cited authorities plus before/after samples of real output.
3. Completeness beats brevity.
4. Every format holds on Claude Code, Codex and Copilot CLI.
5. Output formats are consistent and well defined, so a reader knows what to expect and finds each fact fast.
6. Plumb's organisation is optimised for agentic use, and its skills are loaded wherever they apply.

The reviews quote the branch at the commit each names, so line numbers in them point at that commit, not at
`main`.
