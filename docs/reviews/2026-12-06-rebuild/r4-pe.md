# r4: principal-engineer review of plumb HEAD a648100

I read the charter, every skill and each file beside one, the three agents and their Codex copies, every hook, both READMEs, RATIONALE and CONTRIBUTING. Only after drafting these findings did I read r3-pe and r3-agent-operator, and I dropped anything HEAD has already fixed. Four findings are material. F4 is what remains of r3's M2 and M5: the earlier fix moved the contradiction rather than removing it.

## Material

**F1. The flake-run count can't be carried out, and audit runs the whole suite that many times.**
- Where: plumb-test/SKILL.md:52 sets the target as "the suite's flake budget divided by its test count", then says to run N = 3/target times. plumb-audit/SKILL.md:32 reruns "the suite shuffled N times, N set as plumb-test's step 7 says".
- Failure: take a 2,000-test suite with a 2% budget. The target is 1e-5, so N = 300,000 runs of one test. Under audit, that becomes 300,000 runs of the whole suite. An agent either burns hours or quietly cuts N, so the 95% bound it reports is false. The rule covers almost any integration test, since it applies wherever "time, order or shared state" can matter.
- Fix: cap N at a run budget the agent names under Decided (for example, what fits in the host's command limit). Report the bound those runs actually reach ("zero failures in N runs: rate below 3/N at 95%"), and put the gap to the target under Unchecked. In audit, shuffle the suite a bounded number of times and say that this finds order dependence, not rate.
- Authority: Hanley & Lippman-Hand 1983, rule of three (the bound is 3/N for whatever N was run); charter rule 12 ("claim no more than it shows").

**F2. The debug example claims every case on a partial run, which rule 12 forbids.**
- Where: plumb-debug/SKILL.md:81 says "every valid date parses as before", and :85 says "valid dates parse as before (V3)". V3 (:88) is the 41-test suite.
- Failure: this is the template agents copy. It teaches them to write "no regression" on a run that can't show it. A principal engineer refutes it with any valid date the suite doesn't hold. The README example gets this right: it marks its claim "(argued; V1 runs four such prices)".
- Fix: at :81 and :85, write "(argued: the change at importer/dates.py:17 alters only the day > last branch; V3 runs N valid dates)", or narrow the claim to the cases run and put the rest under Unchecked.
- Authority: charter rule 12 (plumb/SKILL.md:44).

**F3. The hotfix and release-line steps disclose an embargoed vulnerability.**
- Where: plumb-ship/releases.md:25 ("lands on the default branch first") and :35 ("Land the fix on the default branch, with its usual review"). An incident reaches these steps directly from plumb-operate/runbooks.md:10 ("by the Hotfix part"). Only releases.md:43 keeps a security fix in the private channel, and neither of the other two steps points to it.
- Failure: take an exploited vulnerability in a public repository. Incident mitigation sends the agent to Hotfix, and the agent opens a public pull request with the fix. That discloses the vulnerability before the advisory and before the reporter's date, and it can't be undone. The steps conflict with charter rule 17, and an agent tends to follow the specific procedure over the general rule.
- Fix: at the head of Release lines and of Hotfix, add: "For a vulnerability not yet disclosed, every step runs in the private channel as Security releases says; the default branch takes the fix at disclosure."
- Authority: CERT Guide to CVD (embargo); GitHub's temporary private forks for advisories; charter rule 17.

**F4. Reading a live store is free in the skills but needs a yes in the charter.**
- Where: plumb/SKILL.md:20 limits Free to "read-only commands on the local checkout and machine". :21 puts "a shared environment, service or data" under Needs a yes. Against that, plumb-operate/SKILL.md:19 and plumb-debug/SKILL.md:43 make a bounded read on a live store free, and the debug example's V8 (:94) queries staging with no yes. RATIONALE's Free row justifies the list by "nothing listed leaves your machine".
- Failure: one bounded count against production is asked for under the charter and run without asking under operate or debug. Which happens depends on load order. This is the permission that decides whether an agent touches production unasked.
- Fix: settle it in one home. Either add to Free (:20) "a bounded read-only query on a replica or by its plan alone, with access the operator already gave", and update the RATIONALE row; or make operate and debug ask.
- Authority: OWASP LLM06 Excessive Agency; CONTRIBUTING "Say it once".

## Minor

- **F5. There is no safe command to remove the review commit.** plumb-build/review.md:56 says to remove "its commit", but review-state.sh:38 makes an unreferenced object. The only removal is `git prune` or `gc --prune=now`, which also deletes the operator's other unreachable objects, such as a dropped stash. Fix: "the commit has no ref and git's own gc removes it; remove the claims file and worktree".
- **F6. "Open a PR" yields a draft that never becomes ready.** plumb-ship/SKILL.md:43 opens a draft and marks it ready "once checks pass". Step 7 (:45) reads the checks "once, without waiting", so the draft stays a draft, and on GitHub reviewers aren't requested for drafts. Fix: name the draft state under Done, and put "mark ready" under Waiting on whenever the checks were still running.
- **F7. access.md and RATIONALE disagree on the ASVS chapters.** access.md:13 lists V6, V7, V9 and V11. RATIONALE's access.md row cites V8 (Authorization) as well, and V8 is the chapter that governs the file's own "Access checks". Fix: add V8 at :13.
- **F8. A subagent loads plumb only for code.** hooks/subagent-start.sh:14 tells an agent to load plumb only when its brief is to "write, change, test or judge code". An agent handed a runbook, a decision record or a tracker write loads none, although the charter (:10) says such work names its skills. Fix: "software engineering work (code, docs, plans, operations, tracker writes)".

## Sound

- The bisect, lock and alert-burn arithmetic.
- Review grades.
- The hook guards against reading text the work wrote.
- Rule-number references, which check_refs keeps (AGENTS.md now cites rule 16).
