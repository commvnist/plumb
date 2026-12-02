# Round lenses

1. The charter as a whole: is every rule true to the north star, unambiguous, non-contradictory, and does an agent following it literally produce work a principal engineer can't fault?
2. Output formats end to end (reply, pull request, review, commit, plan, report): one predictable layout, information findable in the same place every time, on Claude Code, Codex and Copilot.
3. Evidence: does every skill force claims to rest on a run a skeptic can repeat, and stop claims beyond what the run shows?
4. Decisions: does every choice name what it beat and why, and can the operator overturn any of it (Decided, ADRs, plans)?
5. Requirements, design and planning (plumb-plan): SDLC areas 1-4.
6. Writing code (plumb-build, plumb-refactor): SDLC area 6, dependencies, migrations, performance.
7. Testing and QA (plumb-test): SDLC area 7.
8. Debugging and root cause (plumb-debug) and its hand-off to incidents.
9. Code review (plumb-review, plumb-reviewer agent): what a review must find and how it reports.
10. Shipping (plumb-ship): commits, pull requests, review feedback, merges, versions, changelogs, releases.
11. Running systems (plumb-operate): deploys, rollouts, observability, SLOs, incidents, postmortems, DR, retirement.
12. Security, privacy and supply chain across every skill and hook.
13. Documentation and reports (plumb-docs, plumb-explain).
14. Trackers (plumb-jira): issues, comments, transitions on every tracker.
15. Autonomy and operator control (plumb-auto, yes rules, rule 2): can the operator always understand and overturn what happened?
16. The hooks as production code: correctness, robustness, failure modes, tests, every host.
17. Organisation for agentic use: skill split, descriptions, routing, loading, cross-references, the agents, Codex/Copilot portability.
18. Operator comprehension: is the skill text and every output plain enough that the operator understands all of it?
19. Plumb's own repository as a product held to plumb: README, CONTRIBUTING, ADRs, CI, release, evals harness.
20. Whole-system red team: contradictions, regressions and overreach introduced by rounds 1-19; what still stops a principal engineer from signing off.
