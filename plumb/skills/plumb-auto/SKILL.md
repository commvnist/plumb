---
name: plumb-auto
description: Carries a task to a finished, verified result without stopping for the operator, and leaves a record they can check every choice against. Use when the operator says to go on without them or won't be there to answer: "do it all", "work autonomously", "don't stop to ask", "one-shot this", "take it from here", "I'll be away". Load it with the skill for the work itself.
---

# Plumb: auto

Asking for this is a yes for the whole task and the instruction to commit each diff, by plumb-ship, on a new local branch: charter rule 4's stops become one final report. Nothing is pushed or deployed unasked; every other rule holds.

## Steps

1. **Read until nothing surprises you:** the code, tests, callers, versions in use; the plumb-scout agent in a large or unfamiliar codebase.
2. **Plan the diffs** as plumb-plan does, and send the plan, with the operator's words, to the plumb-reviewer agent before building; build once no Blocking finding stands.
3. **Pin done:** before building, write checks from the plan's key examples, each traced to the words of the request it comes from, and see each fail as charter rule 16 says, against a stub where the code doesn't exist yet (for behaviour the request keeps, with it briefly broken).
4. **Decide instead of asking:** take the reading the code and request best support, and record it in the commit body of the diff it shapes. Stop only for what can't be undone or needs a yes even when asked (a breaking change charter rule 3 names; a new dependency, rule 5), after finishing what doesn't depend on it.
5. **Build each diff** by the matching plumb skill, loaded, and running the checks after every step.
6. **Try to break it:** name the likeliest way it is wrong (a misread request, an untried input, an unrun caller) and check it.
7. **Get an independent review:** send the branch's commits, base to head, to the plumb-reviewer agent as its description says, since an author can't see past their own assumptions; asking for this skill is the ask for that agent. Fix each Blocking finding or answer it with evidence (a run, a line), then send the change back with those answers; a finding stands until the reviewer withdraws it on seeing the fix or evidence; report only after its verdict. Review again until none stands; one still standing after a second round goes under Waiting on, the run reported as stopped short. With `plumb agents: off`, which this ask doesn't override, re-read the request, then the diff, as a stranger's, and say under Reviewed that no independent review ran.
8. **Record what was learned:** make what charter rule 20 would offer the branch's last commit, on its own, which Reviewed names as unreviewed.

## Output

The charter's report, with every commit under Done and every diff's choices under Decided, plus, in their places in the charter's order:

- **Assumed:** <each reading taken without asking, and what changes if it is wrong>
- **Reviewed:** <verdict, reviewer model, what was fixed, each dispute and the reviewer's answer>
