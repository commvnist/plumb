# Rebuild against first principles: reviews and samples

Proof, as CONTRIBUTING.md asks, for the rebuild released after 6.1.0: the charter, every skill, the agents, the
hooks, the eval tooling and the docs, judged again from first principles and changed where something else beat them.

## Authority

- commvnist's request of 2026-12-06: rewrite, restructure, add, merge or delete anything; judge each earlier decision
  again on its merits; prove changes by cited authority and before/after output of real runs on several models; run
  independent review rounds with a different lens each round; merge and release after an independent final review.
- [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md): proof is cited authority plus real
  output. [ADR 29](../../adr/0029-thirteen-report-labels.md) and [ADR 30](../../adr/0030-the-bar-is-correct-and-shows-it.md)
  record the two decisions this rebuild made against accepted records.
- [plumb/RATIONALE.md](../../../plumb/RATIONALE.md): each rule with the failure it prevents, its authority, its record
  and how to overturn it.

## How it was run

1. [ideal.md](ideal.md) sets out, without reading plumb, what an ideal lifecycle instruction set for agents holds.
   [comparison.md](comparison.md) is an independent comparison of plumb with it. [style.md](style.md) is the writing
   standard every rewrite followed.
2. Thirteen review rounds followed, each by reviewers who saw the current tree and never the author's reasoning, each
   with lenses not used the round before. Each round's fixes are in the `rN-fixes-*.md` files beside the reviews,
   with the runs behind each fix.
3. Scenario rounds ran the skills on real tasks in fixture repositories from `plumb/evals`, on Haiku 5.5 and Sonnet 5.5
   kept apart. Opus 5.5 judged each pair blind, with the pristine repository and the case's graders as ground truth.

| Round | Lenses | Material findings |
|---|---|---|
| 1 | principal engineer, operator, agent behaviour, security and SRE | 33 |
| 2 | test engineer, technical writer, principal engineer | 21 |
| 3 | principal engineer, agent and operator with scenario runs | 11 |
| 4 | principal engineer, security and SRE | 13 |
| 5 | principal engineer, security, test engineer and writer | 12 |
| 6 | principal engineer, security and SRE, operator on a real task | 19 |
| 7 | principal engineer, test engineer (mutation testing) | 9 |
| 8 | principal engineer, agent behaviour | 9 |
| 9 | principal engineer on skills no scenario had run, security and SRE, operator on a plan and a docs task | 17 |
| 10 | principal engineer, graded scenario runs | 3, plus 6 from the runs |
| 11 | principal engineer, security | 10 |
| 12 | principal engineer, technical writer | 10 |
| 13 | principal engineer, blind-judged scenario runs | 6 |

Every material finding was fixed, or declined with its reason in the round's fix file. No round found nothing
material, so the stop condition of two clean rounds in a row was not reached.

## Samples

| Round | Runs | Cases | Blind preference for the rebuild |
|---|---|---|---|
| 1 | 16 | [samples-r1/](samples-r1/) | 5 of 8 pairs |
| 2 | 10 | [samples-r2/](samples-r2/) | 2 of 4 pairs |
| 3 | 6, rebuild only | graded in [r3-agent-operator.md](r3-agent-operator.md) | — |
| 7 | 12 | [samples-r7/](samples-r7/), [verdict](samples-r7-verdict.md) | 2 of 6 pairs |
| 8 | 2, rebuild only | [samples-r8/](samples-r8/) | — |
| 10 | 6, rebuild only | [samples-r10/](samples-r10/), [verdict](samples-r10-verdict.md) | — |
| 13 | 12 | [samples-r13/](samples-r13/), [verdict](samples-r13-verdict.md) | 3 of 6 pairs |

Across the 24 blind pairs the rebuild was preferred in 12. One sample per arm and pair can't separate the arms: the
replies' quality is not shown to differ. Where a material error in a sample came from plumb's text, the text was
fixed and named in that round's fix file. Example: in round 7 a backfill's kill test was simulated in-process; after
plumb-operate's data-fix rule asked for a real kill, both round-8 Haiku runs killed the real process with SIGKILL.

## What is not shown

- No sample ran with hooks: the samplers read the skill files and did by hand what the hooks would do. The hooks are
  shown by their test suites, which run hermetic and fail on the hooks they replaced, and by `scripts/mutate_hooks.py`.
- Codex and Copilot were not run. macOS's bash 3.2, BWK awk and BSD sed were not run; the hooks were run under dash,
  bash 5, mawk and GNU tools.
- Several samplers called a tool they were told not to call; each call failed or did nothing, and none sent anything.
