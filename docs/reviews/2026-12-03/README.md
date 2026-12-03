# Thirty-round review of plumb, 2026-12-03

The proof [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md) asks for the changes this
review produced: each round's findings with the authority each one cites, the triage that decided what changed,
and before/after samples of real output ([samples/](samples/)).

Each round held plumb, from 92335f0, to its north star (the opening of `plumb/skills/plumb/SKILL.md`) through one
lens ([lenses.md](lenses.md)), the first fifteen on philosophy, method, principles, standards and formats, the
last fifteen on agentic use: tokens, context, memory, agents and hosts. A reviewer that saw none of the author's
reasoning read the branch as it stood and wrote `round-NN-review.md` ([round-prompt.md](round-prompt.md) is its
brief, [brief.md](brief.md) the cycle's). Rounds ran three at a time; the author then wrote one triage file per
batch, which accepts, adapts or declines each finding and says why, and committed the batch.

| Rounds | Lenses | Triage | Commit |
|---|---|---|---|
| 1 to 3 | Philosophy; Methodology; Principles over patches | [round-01-02-03-triage.md](round-01-02-03-triage.md) | 9b1a9e7 |
| 4 to 6 | Standards cited; Reply and report format; Artifact formats | [round-04-05-06-triage.md](round-04-05-06-triage.md) | 0483df1 |
| 7 to 9 | Evidence and verification; Decisions and reversibility; Testing philosophy (plumb-test) and its use from every other skill. | [round-07-08-09-triage.md](round-07-08-09-triage.md) | 0eaf4d8 |
| 10 to 12 | Security, privacy and supply chain as principles across the charter, skills and hooks.; Reliability and operations philosophy (plumb-operate, plumb-debug); Language | [round-10-11-12-triage.md](round-10-11-12-triage.md) | aeadf27 |
| 13 to 15 | Human control and accountability; Quality attributes a principal engineer expects (performance, accessibility, observability, cost, maintainability, data lifecycle); Plumb's own repository held to plumb | [round-13-14-15-triage.md](round-13-14-15-triage.md) | d43126a |
| 16 to 18 | Token budget; Context maximising; Routing | [round-16-17-18-triage.md](round-16-17-18-triage.md) | d4483d9 |
| 19 to 21 | Hooks as context; Memory; Subagents | [round-19-20-21-triage.md](round-19-20-21-triage.md) | 343a106 |
| 22 to 24 | Tool-use efficiency; Long-running and autonomous work; Multi-host portability | [round-22-23-24-triage.md](round-22-23-24-triage.md) | bcc5687 |
| 25 to 27 | Small-model robustness; Instruction design; Output token efficiency | [round-25-26-27-triage.md](round-25-26-27-triage.md) | 8660529 |
| 28 to 30 | Evals harness as agentic test infrastructure; Agent-to-agent hand-offs; Whole-system red team | [round-28-29-30-triage.md](round-28-29-30-triage.md) | 4bb5e34 |

After round 30 the plumb-reviewer agent judged the whole branch in five rounds
([independent-review.md](independent-review.md)): round 1 asked for changes (8b8a414 answers them), rounds 2 to 4
approved with suggestions (d96e378, b3a0a85 and 7f3baf9 take them), round 5 approved. b3a0a85 came from the
after-samples, which showed the labelled lines out of the charter's order in 19 of 128 replies.

Samples cited by line in the reviews are kept beside them: [round-25-samples/](round-25-samples/) and
[round-27-samples/](round-27-samples/).
