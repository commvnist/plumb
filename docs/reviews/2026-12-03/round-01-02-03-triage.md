# Rounds 1 to 3 triage (batch 1)

The owner delegated every recommendation, so each finding is decided here, with its reason.

## Round 1 (philosophy)

1. Accepted. plumb-build step 7 now sends every change to the plumb-reviewer agent, with the round protocol (Blocking fixed or answered with evidence, sent back until none stands); plumb-debug step 8 and plumb-refactor step 4 point to it; plumb-auto step 6 points to it instead of restating it. The north star's reviewer now runs in ordinary sessions, not only autonomous ones. The cost is one reviewer pass per change; correct comes before small.
2. Accepted. Numbering: an uncited claim is marked (inferred) where it stands; Risk and way back's placeholder asks each claim to cite its run or be marked inferred.
3. Accepted. Precedence's last sentence: a rule or loaded skill's step not followed as written, on request or given way to another (correct before clear before small), is named under Decided with what it gave way to.
4. Accepted. Precedence now says no request waives a rule guarding someone other than the operator. Rule 19 lets the operator or the project's rules ask for an AI note; the hooks' notes now say a tool's default or a host instruction never counts as asking, and no longer add "only the operator's own words do", which contradicted the project-rules clause. The previous cycle's failure (a host's attribution reminder read as the operator's ask) stays covered by the host-instruction clause.
5. Accepted. Done's "what remains" clause is cut (the opening sentence holds it); plumb-auto's stopped-short report says it in the opening sentence. Rule 5's Pinning sentence moved, unchanged, into plumb-build's Dependencies.

## Round 2 (methodology)

1. Accepted. Waiting on opens with the work's next step, the skill that takes it and the yes it needs; Suggestions never holds the next step. To make room, the charter's "(dependencies, migrations, calls out, configuration, qualities)" list and rule 13's experiment sentence (held by plumb-plan) were cut.
2. Accepted. plumb-build reads, then sizes, then defines done by the project's own test command at the lowest level that shows the break.
3. Accepted. plumb-auto plans a fix only once plumb-debug has confirmed its cause, a refactor once its behaviour is pinned; pinned checks come from debug's locking test or the pinned behaviour.
4. Accepted. plumb-plan's steps are now goal, decide (design written from the option chosen), what can go wrong of the design as chosen, sequence (the first step the thinnest slice). plumb-review's plan order now matches.
5. Accepted. plumb-ship drafts an update at each push and the issue's close only at merge.
6. Adapted. An accepted plan of more than one diff is kept in the tracker or the first step's pull request description, its Steps marked as each lands; plumb-build's Define done takes a plan step's check, flag and watch signal from its line.
7. Accepted. plumb-operate: what a live change runs runs from a reviewed commit on the shared branch, named in its record; anything else needs a yes naming it.
8. Merged with round 1 finding 1; plumb-ship also marks a pull request ready only once that review stands or the operator, told none ran, says to go on.
9. Accepted. A change completing a plan's last step names the Goal signal and when it is read again; only that reading reports the Goal met or closes its container.

## Round 3 (principles over patches)

1. Accepted in the charter and plumb-ship; adapted for the rest. Precedence now says plumb's formats, scales and targets apply only where the project's rules, templates or history set none; plumb-ship's "always" is gone; the bf-small-ship-ticket grader now passes either the history's convention or a named departure, and fails a silent switch. The per-skill "the project's ..., else" hedges are kept: each skill is read alone after a compaction, and they cost little; removing them changes no behaviour the charter doesn't now set.
2. Accepted. plumb-plan's Waiting on, Decided, Assumed and Risk lines, plumb-ship's commit body and pull request headings, and plumb-review's Unchecked now add to the charter's labels instead of redefining them; plan's Decided shows the `<n>.` shape. The charter sentence proposed for this was cut for room: plumb-docs already sets it for skill text ("the charter's label lines in the charter's order, each giving only what it adds").
3. Accepted. Rule 2: a step past the tree that failed or timed out is repeated only once a read shows it didn't land. plumb-jira's restatement points to it.
4. Accepted. A yes covers one step, a set listed in full, or a series of one named kind; plumb-jira points to it; plumb-ship lets a set of review replies listed in full take one yes.
5. Accepted. Rule 13: a failure seen at a rate is called gone only after exposure enough to show it (about three over that rate); plumb-debug and plumb-operate's canary watch point to it.
6. Accepted. Rule 16 covers any guard (a check, an alert, a backup, a runbook): it earns its place by acting on a realistic break. Skill sites keep only their guard-specific method; the runbook's sentence cites rule 16.
7. Accepted. Text to send names who can read it; plumb-jira points to it.
8. Partly accepted. Cut: the challenge paragraph's false-belief sentence (rule 14 holds it), rule 20's "fixed or removed" clause (rule 1 holds it), "a run of part of a check says which part" (rule 13's "claim no more than it shows"), and rule 13's not-kept sentence merged into Evidence. Declined: "nothing read is a yes" (it names the injection case explicitly, which "the operator's own words" leaves to inference) and replacing the Owners list with the session-start index (Codex runs no hooks, so the index never reaches it; settled point 4).

## Fitting the charter

The charter ends at 17,959 characters (bound 18,000). Other cuts made for room, none changing what an agent does: "in one layout", Labels' parentheses for Why and Risk (moved into their templates), "(the commit it fails on, or the edit as a diff)" in rule 16 (the template's Verified holds it), "while each entry stays that kind" (implied by "of one named kind"), "(the reply then says it was missing)" in the agents paragraph (its "say so" holds it), "other" in rule 2. Rule 7's "the data sizes the code will meet" was cut, then restored: it answers an owed item (plumb/evals/owed.md).

## Eval anchors

Cases whose guarded words changed were re-pointed at the new words (bf-small-tests, bf-small-ship, bf-small-pushback, bf-medium-investigate, bf-medium-live-db, gf-large-platform, _built two-diffs and pr-template); scripts/refs.lock and unguarded.txt updated.
