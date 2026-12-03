# Rounds 7 to 9 triage (batch 3)

## Round 7 (evidence)

1. Accepted. Evidence: every run can be made again; a search, probe or break is a run, and one on a state other than the tree reported gives the edit or command that makes it, in full where nothing keeps it, with what else its result depends on; a result no given command remakes goes under Unchecked. Rule 13's absence clause and the Verified template now defer to it. A per-reply count of uncommanded Verified items is left to the samples reading rather than measure.py, since a command can be backticked or not.
2. Accepted. CONTRIBUTING: sample claims give k of n per model and arm; a change is called only beyond one arm's own variation; one sample never shows a wording fixed or failed. This cycle's samples run four times per model and arm on main and branch.
3. Accepted, widened by round 8 finding 4: plumb-build step 7 sends the report's drafted lines (Verified, Why, Decided, Assumed, Risk) as claims to repeat; the reviewer's description and plumb-review step 4 include the report.
4. Accepted. plumb-ship cites a run only for the tree the commit holds, else runs again on the commit alone; the reviewer judges a named state (a commit, or `git stash create` for uncommitted work), and later edits or claims are sent back or named unseen.
5. Accepted. A read states what the text says, never what the code does when run; Numbering's "(inferred) where it stands" is the single home.
6. Accepted. plumb-audit reletters auditors' runs, names each finding's agent and model, and repeats each Fix first finding's run.

## Round 8 (decisions and reversibility)

1. Accepted. Risk and way back: how it is undone at each point it will pass (merge, release, data written), what the undo discards, and past which point it can't be. README matches.
2. Accepted with one departure. ADR 22 (proposed) records plumb's public API, linked from CONTRIBUTING; the cycle's reviews and triage are committed under docs/reviews/2026-12-03/ with each batch from here on. The owner's standing instruction ("auto accept any recommendations") answers questions but, under plumb's own rule, cannot stand in for a record's acceptance; the record lands proposed and the final report asks the owner to accept it, which is the only item handed back.
3. Accepted. The charter: a choice expensive to reverse "is decided by plumb-plan, with its record"; plumb-build's Size it sends such a choice to plumb-plan.
4. Accepted with round 7 finding 3; plumb-review's record check covers the report's Decided and Assumed.
5. Accepted. Decided lists choices the request, the project's rules and plumb left open, with what rests on each; plumb-auto's run state lists commits per assumption and choice.
6. Accepted. A yes shows a step that can't be undone as one; plumb-operate's restatement cut.
7. Accepted. plumb-auto lists delegated answers under Decided.
8. Accepted. Rejecting a proposed record redoes what rests on it.
9. Accepted. Work finding an accepted record's assumption false proposes the superseding record.

Charter room: "(correct before clear before small)" (the opening paragraph states it), rule 1's ", citing the search" (rule 13 holds it), the agents paragraph's ", and say you did despite the setting" (the model is named anyway), rule 21's "(its security contact or private advisory)" (plumb-ship and plumb-jira define the channel) and rule 13's "in Verified's form" (Evidence holds it). Charter: 17,983 characters.

## Round 9 (testing)

1. Accepted. plumb-test loads with the charter in plumb-build, plumb-debug, plumb-refactor, plumb-auto and plumb-review; their steps say "to plumb-test". Cost about 1,000 words in those sessions; correct before small. The routing graders the review proposed are left to the samples, which record the skills loaded.
2. Accepted. A new test is reported only once seen failing on its own assertion for each break it guards; one not seen failing is unfinished, never an Unchecked line.
3. Accepted. Cases are chosen where the nearest plausible wrong versions differ; the break is such a version, never the code's removal.
4. Accepted. Any existing expected value changes only where the diff means the behaviour to change, listed under Decided with old and new value.
5. Accepted. A characterization test pinning a known bug says so by name or `TODO(<id>)`.
6. Accepted. plumb-refactor pins each kind of behaviour it moves; work done is pinned by plumb-test's bound on work.
7. Accepted. Repeats, partial writes and concurrency are made to happen in tests and asserted on their invariant.
8. Accepted. A test's instance is one it starts and removes; a shared one only where nothing else exists, named under Decided.
