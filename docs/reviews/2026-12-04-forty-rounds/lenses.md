# Round lenses

Each lens is a perspective built from one engineer's public writing. The persona is for the reviewer only; the review file names the lens by its title, never the person, and cites the published source of each principle.

1. Kernel maintainer on commits and history (LKML, Documentation/process/submitting-patches.rst): commit and merge messages that explain why, one logical change per commit, bisectable history, no rewriting of shared history, no noise trailers or useless links, pull request text a maintainer can paste into a merge.
2. Kernel maintainer on code, review and regressions (the kernel's process documentation and its maintainer's LKML posts): good taste (special cases removed by better structure), no regressions ("we do not break userspace"), test before you send, review that says exactly what is wrong, no crash-on-error where recovery is possible, no speculative abstraction. Applied to the code plumb writes and to how plumb treats its own users (versioning, breaking changes).
3. Simplicity and clarity (Rob Pike: Go proverbs, "Notes on Programming in C", "Simplicity is Complicated"): clear over clever, data dominates, few concepts; is every plumb output and rule as simple as it can be and no simpler?
4. Complexity and module design (John Ousterhout, A Philosophy of Software Design): deep modules, information hiding, comments that say what the code can't, tactical vs strategic programming; applied to the code plumb produces and to plumb's own split of charter, skills, agents and hooks.
5. Tests and small safe steps (Kent Beck: TDD by Example, Tidy First?, "make it work, make it right, make it fast"; test desiderata): plumb-test, plumb-refactor, plumb-build step order, what each test proves.
6. Refactoring and continuous integration (Martin Fowler: Refactoring 2nd ed., "Continuous Integration", "Is High Quality Software Worth the Cost?", Branch patterns): small commits on trunk, refactor separate from behaviour change, CI as truth.
7. Observability and production ownership (Charity Majors: Observability Engineering, "test in production", deploy-on-Friday essays): plumb-operate, plumb-debug, what "verified" means for a running system.
8. SRE practice (Google SRE book and workbook: postmortems, SLOs, error budgets, change management, toil): plumb-operate's runbooks, postmortems, incident updates, rollbacks.
9. Security minimalism (D. J. Bernstein, "Some thoughts on security after ten years of qmail 1.0"; Bruce Schneier on security as a process): least trusted code, eliminating bug classes, the charter's security rules and hooks, and the security of the code plumb writes.
10. Correctness and proof (Edsger Dijkstra EWDs, Tony Hoare's Turing lecture "The Emperor's Old Clothes", Leslie Lamport on specifications): "testing shows the presence, not the absence of bugs"; is plumb's evidence rule honest about what a run proves; are specs written before code; are invariants stated?
11. Design and decisions (Michael Nygard: Release It!, "Documenting Architecture Decisions"): stability patterns, ADRs, plumb-plan's records, failure modes named.
12. Specs and bug reports (Joel Spolsky: "Painless Functional Specifications", "Painless Bug Tracking", "Things You Should Never Do"; Simon Tatham, "How to Report Bugs Effectively"): plumb-jira's issues, plumb-plan's specs, repro steps, expected vs actual.
13. Code review culture (Google eng-practices "The Standard of Code Review" and "How to write code review comments"; Conventional Comments; Michael Lynch "How to Do Code Reviews Like a Human"): plumb-review's verdicts and findings, tone, actionability, nits.
14. LLM-agent security and practice (Simon Willison: prompt injection, "the lethal trifecta", "Here's how I use LLMs to help me write code", agent coding notes): untrusted text, exfiltration, tool use, what an operator must be able to check.
15. Context engineering for agents (Anthropic "Effective context engineering for AI agents", "Building effective agents", Claude Code best practices; Andrej Karpathy on context engineering): how plumb's text loads, what it costs, what a small model gets wrong.
16. Measurement and evidence skepticism (Dan Luu: "Postmortem lessons", "Normalization of deviance", "Why don't schools teach debugging?", "Files are hard"): do plumb's samples and evals actually show what they claim; normalisation of deviance in plumb's own process.
17. Documentation (Daniele Procida, Diátaxis; Julia Evans on explaining clearly; Google developer documentation style guide): plumb-docs, plumb-explain, plumb's own READMEs, whether an operator understands all of it.
18. Release engineering and versioning (Tom Preston-Werner, SemVer; Keep a Changelog; Hyrum's law (Hyrum Wright); SLSA): plumb-ship's releases, changelogs, tags, and plumb's own release process.
19. Pragmatic craft (Andrew Hunt & David Thomas, The Pragmatic Programmer 20th ed.; Fred Brooks, The Mythical Man-Month and "No Silver Bullet"): DRY, orthogonality, tracer bullets, broken windows, conceptual integrity across all of plumb.
20. Operator's first hour (a senior engineer new to plumb, reading only what it prints): is every reply, report and artifact understood on first read with no question back; is anything asked that the agent could have decided or found itself?

Scenario rounds (added by the owner at 05:32Z: "formulate a thorough list of scenarios/sdlc operations that an ic/developer would go through, and ensure plumb is handling all of these"). scenarios.md in this folder lists them, grouped; each round takes its group, walks each scenario through plumb's text as an agent would (which skill loads, which steps run, what output results) and reports every scenario plumb mishandles, leaves undefined, or answers with an output an expert would criticise.

21. Scenarios group A (scenarios.md).
22. Scenarios group B.
23. Scenarios group C.
24. Scenarios group D.
25. Scenarios group E.
26. Scenarios group F.
27. Scenarios group G.
28. Scenarios group H.
29. Scenarios group I (cross-cutting: interruptions, hand-offs, multi-day work, several repositories, hosts other than Claude Code).
30. Scenarios between the groups: scenarios that cross two skills or fall between groups A-I, and each scenario's output read end to end as the operator would receive it.

Agentic rounds (added by the owner at 05:34Z: "Add another 10 rounds at the end to maximize agentic quality/usage with plumb, token/context efficiency, skill design, hooks, and anything else to ensure that when an agent uses plumb it is made in a way so that the agent is empowered to the highest degree instead of being slogged down").

31. Token budget (Anthropic "Effective context engineering for AI agents"; prompt-caching docs): what each session pays to load the charter, skills, agents and hooks; redundancy; cuts that change no behaviour; caching-friendly ordering.
32. Context and progressive disclosure (Anthropic Agent Skills docs and "Equipping agents for the real world with Agent Skills"): what belongs in SKILL.md vs files loaded on demand, what survives compaction, what an agent must keep in view while working.
33. Routing and skill design (Agent Skills best practices; OpenAI Codex AGENTS.md docs; GitHub Copilot custom instructions): descriptions, triggers, overlap, missed and false loads, skill boundaries.
34. Hooks (Claude Code hooks reference; Codex hooks; Copilot CLI hooks): what each hook injects or blocks, per-turn cost, latency, false positives that stall an agent, failure modes on each host.
35. Subagents and hand-offs (Anthropic "How we built our multi-agent research system"; Claude Code subagents docs): when to delegate, briefs, what returns, cost, parallelism, the reviewer protocol.
36. Tool-use efficiency (Anthropic "Writing effective tools for agents"; Claude Code best practices): search before read, batching, long output, re-running only what failed, what the evidence rules cost in calls and tokens.
37. Small-model robustness and instruction design (Anthropic prompt engineering docs; OpenAI GPT prompting guides): nested clauses, ambiguity, emphasis, positive vs negative phrasing, examples and templates, for Haiku-class models.
38. Long-running and autonomous work, memory (Claude Code memory docs; Anthropic "Effective harnesses for long-running agents"): run state, compaction recovery, checkpoints, resumption, rule 20's records, staleness.
39. Friction audit: every place plumb slows an agent or the operator without buying correctness (stops, questions, ceremony, repeated runs, over-long reports, reloads); what an agent empowered to the highest degree would do instead, with the correctness bar held.
40. Whole-system red team: the harshest of every lens at once, reading the branch as rounds 1-39 left it: contradictions, regressions and overreach those rounds introduced; what still stops an expert from signing off on plumb's outputs.
