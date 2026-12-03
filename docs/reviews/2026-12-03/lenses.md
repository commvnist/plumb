# Round lenses

Perspective A: philosophy, methodology, principles, standards, formats

1. Philosophy: is every charter rule derived from the north star and needed by it; any rule that serves nothing in it, any part of the north star no rule makes real?
2. Methodology: the lifecycle across skills (plan, build, test, review, ship, operate, docs, explain, jira, auto): hand-offs, gaps, double ownership, order of steps.
3. Principles over patches: wording that is a case-specific patch or checklist where a principle would generalise; principles stated twice in different words.
4. Standards cited: is each outside standard (Conventional Commits, Keep a Changelog, SemVer, MADR, Conventional Comments, Diátaxis, Google eng-practices, OWASP, SLSA, DORA, ITIL) applied as its current version says, and is any standard a principal engineer expects missing?
5. Reply and report format: one layout, labels, Form, Numbering (open gap: numbering restarts per label), labelled bullets versus bold paragraphs (open gap), findability.
6. Artifact formats: pull request, commit, review, plan, decision record, issue, postmortem, runbook, changelog, report: consistency with each other and with the reply, and rendering on Claude Code, Codex and Copilot CLI.
7. Evidence and verification: is every claim forced onto a run a skeptic can repeat, and stopped at what the run shows?
8. Decisions and reversibility: Decided, Assumed, decision records, the operator's power to overturn anything.
9. Testing philosophy (plumb-test) and its use from every other skill.
10. Security, privacy and supply chain as principles across the charter, skills and hooks.
11. Reliability and operations philosophy (plumb-operate, plumb-debug): SRE practice, incidents, change management.
12. Language: plain words, neutral voice, one term per concept across all skills (a glossary check), sentences an operator and a small model both parse.
13. Human control and accountability: yes rules, plumb-auto, delegation, what the operator can always see and undo.
14. Quality attributes a principal engineer expects (performance, accessibility, observability, cost, maintainability, data lifecycle): covered, proportionate, not speculative.
15. Plumb's own repository held to plumb: README, CONTRIBUTING, ADRs, CI, release, the proof method (ADR 21), changelog.

Perspective B: agentic use

16. Token budget: what each skill, agent and hook costs to load; redundancy between the charter and skills; cuts that change no behaviour.
17. Context maximising: loading order, progressive disclosure (what could move to files loaded on demand), what survives compaction, what an agent keeps in view while working.
18. Routing: skill descriptions, triggers, the session-start index; missed and false loads; overlap between skills.
19. Hooks as context: what session-start and user-prompt inject, their per-turn cost and value, failure modes, every host.
20. Memory: rule 20, plumb-docs' Agent records, CLAUDE.md and AGENTS.md, plumb-auto's run state: what persists, staleness, conflicts, where an agent looks first.
21. Subagents: the three agents' descriptions, the briefs handed to them, what they return, cost of delegation, parallelism.
22. Tool-use efficiency: search before read, batching, reading long output, re-running only what failed, the cost of evidence rules in tokens.
23. Long-running and autonomous work: run state, compaction recovery, checkpoints, resumption.
24. Multi-host portability: Codex (scripts/build_codex.py, AGENTS.md), Copilot CLI: what each host loads, what breaks.
25. Small-model robustness: instruction clarity for Haiku 5.5-class models, nested clauses, ambiguity; the open numbering and bold-paragraph gaps.
26. Instruction design: structure, ordering, positive versus negative phrasing, the place of examples and templates, emphasis.
27. Output token efficiency: reply length against completeness, what each label costs, duplication between reply, commit and pull request.
28. Evals harness as agentic test infrastructure: coverage of agentic behaviours, cost, flakiness, how a change's samples are produced.
29. Agent-to-agent hand-offs: what agents return, how the session uses it, the reviewer's round protocol, briefs that lose the operator's words.
30. Whole-system red team: contradictions, regressions and overreach introduced by rounds 1-29; what still stops a principal engineer from signing off.
