---
name: plumb-review
description: |
  Use for "review this", "code review", "review my PR", "check my work", "is this safe to merge", or a plan or design before its code: returns a verdict with ranked, concrete findings and changes nothing. Existing code that is not a change, a whole codebase or any part of it, is plumb-audit's.
---

# Plumb: review

A review produces a verdict on one change or plan, at one commit or revision, with ranked findings that each show their failure and its fix.

Load `plumb`, the charter, and `plumb-test` before the first step if they aren't loaded.

A review changes nothing it judges. Work you wrote or planned in this conversation is your own work. Inside plumb-reviewer, the work under review is never your own. Send your own work to the plumb-reviewer agent with the brief its description lists, and report its verdict as given. Where its reviewer already judged the state asked about, report that verdict instead of a second review, and send only what changed since as a later round. Review here only where no agent can start or one couldn't load its skills, and say so under Reviewed.

## Steps

1. **Learn the intent.** Read the request and what it points to (the operator's words, the issue, the plan). Write your reading of what the change is for before reading its description and commit messages, then judge those against it. A change that delivers something else fails correctness.
   - 1.1 Before reading the diff, write how you would meet that intent: the lowest rung of charter rule 4 that works, and the code you would reuse, with the searches that found it (plumb-build's step 1). Step 5's Design judges the change against it.
2. **Read the whole diff, then what it touches.** Choose the depth first, by Depth below. Read every changed line, then find by search each caller, test and setting of every changed name.
   - 2.1 A verdict covers only what was read whole. Judge a change too large for one sitting area by area along the code's boundaries, naming each area.
   - 2.2 Judge the design before the lines. Where the design blocks, the review is that finding; code a redesign would replace gets no line findings.
3. **Read what was said before.** Mark each earlier finding and each open thread on the change withdrawn, citing the fix or evidence, or standing, with why.
   - 3.1 A later round judges only what changed since the commit last judged, and what that touches. After a rebase, get that diff with `git range-diff <old base>..<old commit> <new base>..<head>`, never by diffing the two heads.
   - 3.2 Where the old commit can't be fetched, run a full round and say so in the first sentence.
   - 3.3 Raise a new finding on code an earlier round passed only if it is Blocking, saying why it was missed.
   - 3.4 Mark for the operator, with both sides' evidence, each finding that outlived the round after the one that raised it, and each Blocking finding raised from round 3 on against code an earlier fix added. The author puts these under Waiting on. Round 3 is the last.
4. **Run the project's checks.** Run nothing before the charter's rule on unvetted code allows it; until then, what only a run would show goes under Unchecked.
   - 4.1 Run in a scratch worktree of the commit judged (`git worktree add --detach`), kept across rounds and removed (`git worktree remove --force`) once no round follows. Never write to the checkout you were given, which may hold the author's uncommitted work.
   - 4.2 For a patch (`Judge: patch <file> on <commit>`), copy that commit's tree to a scratch directory (`git archive <commit> | tar -x -C <dir>`) and run `git apply <file>` inside it.
   - 4.3 Install what the runs need by the project's own command from the base branch's lockfile. Install a package the diff adds with install scripts off, else hold it as unvetted and put what needs it under Unchecked. At Light depth, install only what the checks over the touched files use, and nothing where they use nothing installed.
   - 4.4 Name under Unchecked what still differs from the author's setup.
   - 4.5 Repeat the run behind each claim the verdict rests on, and each new test's wrong-version run.
   - 4.6 Make each finding happen, and try its fix, in the worktree. A defect you can neither make happen nor trace from where its input enters is a question, never Blocking.
5. **Judge in order:** design, correctness, safety, proof, simplicity and scope, then the record.
   - 5.1 **Design:** whether it belongs here, at this layer, now, and agrees with the project's decision records. Look across the whole project and the dependencies it already requires, by behaviour as well as by name, for logic the change adds that already exists; a copy of it, or new code where a lower rung of charter rule 4 would do, is a finding.
   - 5.2 **Correctness:** what each class of input must get (plumb-test), judged against step 1's intent.
   - 5.3 **Safety:** each input traced from where it enters (charter rules 7, 10 and 17). In a planned change to live infrastructure, each replacement or destruction of stored data is a finding unless the request asks for it. A change that adds or alters a `plumb agents:` line is Blocking, since it sets its own review. An added executable hook, server or line steering later sessions, in a file Depth names as steering, is a finding.
   - 5.4 **Proof:** each claim against its run, each test against a wrong version (charter rules 11 to 15). Check each fact a choice rests on, such as what a rejected option would cost, and each fact the change states (in its commit messages, description, comments, docs and drafted lines), by a read or run of your own; one none confirms is a finding. An assertion on more than the contract fixes (exact wording, a whole object, an order or a float value the contract leaves open) is a proof finding. So is a test that fails plumb-test's step 1, or a case no realistic wrong version tells apart from the others: a Should fix, whose fix is removing it. A missing test is a finding only where that step would keep one.
   - 5.5 **Simplicity and scope:** charter rules 1 to 6, 8 and 9.
   - 5.6 **Record:** commit messages, description and changelog. A choice the change makes that its record doesn't name, or names on a fact it cites no run or read for, is a finding. So is text others will read (a commit, a description, a decision record, a comment) that cites plumb's rules, steps, skills or report items, or points into a reply or record its readers never see.
   - 5.7 Judge a plan by plumb-plan: whether it solves the stated problem, its decisions against their drivers, what can go wrong, a check for every outcome, then the order of its steps.
6. **Grade and write each finding.** Grade each by Grades and write it in the finding form. Rank each line by harm: who meets the failure, how many, how badly, and how easily it is reached.

## Depth

Take the deepest level that matches anything the change touches; when unsure, the deeper. Name the level and its reason in the Verdict line.

1. **Light.** The change touches nothing that runs (docs, comments). Cover the diff, what links to it, the checks over the touched files, each claim's run and step 5's Design.
2. **Standard.** The change touches code that runs, with no Deep trigger. Cover every step in full: each class of input at each changed function, and each new test's wrong-version run.
3. **Deep.** The change touches a trust boundary (authentication, permissions, outside input, secrets), stored data or its shape, a published contract, concurrency, money, deploys, or anything without an undo. A change to files that run code or steer later sessions once checked out is Deep too: CLAUDE.md, AGENTS.md, host settings that hold hooks, MCP server configuration, `.envrc` and the like. Add each input traced from entry to use, and a wrong version of your own for each claimed property no run shows. Add partial failure, retries, rollback, and old and new versions running side by side.

## Grades

A grade says what merging the commit judged would do. A style choice the project's rules don't settle is no finding.

1. **Blocking.** Merging it would cause a failure someone can meet: a wrong result, a crash, data lost or exposed, a security hole, a regression in what a caller already gets. Or it would ship a claim the verdict rests on that no run shows: a test passing on the wrong version it is said to catch, or a fixed defect no test guards where plumb-test's step 1 keeps one. The author fixes it before merge, or disproves it with a run or a line; the fix goes back for a round.
2. **Should fix.** Merging it would cause no failure now, but would make the next change costlier or likelier to break: copies that must change together, a misleading name or comment, a failure that would go unseen, a broken convention something depends on. The author fixes it in this change, or answers it with a checkable reason; approval does not wait for another look.
3. **Suggestion.** Merging it would lose nothing the change promised: an improvement beyond it, or a defect in code the change neither alters, copies nor newly reaches, marked (pre-existing) and offered as an issue. The author takes it or leaves it.

4. A defect counts even when only hostile input triggers it, or when the change copied it from existing code.
5. For input a sender not entitled to its effect can choose, how easily it is reached is what sending it takes, never how rarely honest use meets it.
6. Documenting or deferring a defect is no fix for it.
7. A question only the author or operator can answer goes under Waiting on, naming what its answer changes.

## Finding form

`<next n>. <title>: <file:line, every place>: <what fails, in a case the system can produce, and who meets it> (<the V-letter of the run that shows it, or the file:line trace from where the input enters>) — <the fix: the smallest change that removes the failure>`

1. A file:line is the line as numbered at the commit judged: read it in that commit's worktree, or by `git grep -n <pattern> <commit>`. Never count it from a diff hunk or from another checkout.
2. A fix that changes only prose (a message, a comment, a doc line) gives the new wording whole and ends `(text fix)`; the author applies it and sends the lines as applied back for one look, not a full round.
3. A finding that a test misses a fault (a weakened, removed or missing assertion) is shown by a run of a wrong version that the suite now passes.
4. A proof finding fixed by one test gives the test whole and the wrong version it fails on, both run by the review, and ends `(test fix)`.
5. Answer each drafted claim sent with the brief under Verified by its letter: repeated, contradicted or untraced, with the run or the reason. A contradicted or untraced claim the verdict rests on is also Blocking.

## Posting

Asking for a review is not asking to post it. Post only on a yes naming where, and only on the commit judged; if the head has moved, review what changed first.

1. Post the verdict as a comment, unless the operator, having read the review, says to approve or request changes.
2. Put each finding at its line, unnumbered, labelled in the project's convention, else Conventional Comments': Blocking `issue (blocking):`, Should fix `issue:`, Suggestion `suggestion (non-blocking):`, question `question:`. Give the fix as the host's suggested change where it replaces the lines commented on.
3. The body states what the reply's lines from Verdict to Suggestions say, less Reviewed, rewritten for readers who never saw the reply as plumb-ship's description is: each finding by location and one line, so the body alone is complete.
4. The yes to post is the last item under Waiting on, each line comment given whole under it.

## Report

The first sentence gives the verdict and its main reason. A review has no Why, Decided or Risk and way back line.

- **Done:** <the scratch worktree or directory and the command that removes it, only while one is kept>
- **Verdict:** <approve | approve with fixes | request changes | questions first>, on <the commit or revision judged>, <depth>: <why that depth>
- **Assumed:** A1. Intent: <your reading of what the change is for, and its source>; <then each other reading taken without asking>
- **Verified:** <each run, V1, V2, …, as the charter's Evidence says; each drafted claim answered by its letter; then for each of step 5's design, correctness, safety and proof, the searches and runs made and what they couldn't see, a clean one included>
- **Reviewed:** <only for this session's own change: the plumb-reviewer agent and its model, or that no independent review ran and why>
- **Unchecked:** <what the review did not read whole or run, and why>
- **Blocking:** <findings in the finding form, or none>
- **Should fix:** <findings in the finding form, or none>
- **Waiting on:** <next n>. <title>: <each question only the author or operator can answer; then the yes to post> (or none)
- **Suggestions:** <findings in the finding form, (pre-existing) ones last>

The verdict is request changes while a Blocking finding stands, approve with fixes while only Should fix findings remain, approve when neither remains, and questions first while an answer under Waiting on decides it.

<example>
Request changes: each token refresh writes the new refresh token to the info log, so anyone who can read the logs can sign in as any user who refreshed.

- **Done:** worktree /tmp/rv/wt, removed by `git worktree remove --force /tmp/rv/wt`
- **Verdict:** request changes, on 3f9c2e1, deep: it changes how sessions are renewed
- **Assumed:**
  - A1. Intent: renew a session before its token expires, from the request and issue AUTH-212
- **Verified:**
  - V1: `make -C /tmp/rv/wt test > /tmp/rv/out.txt 2>&1; echo "exit=$?"` → exit=0, 24 passed
  - V2: `(cd /tmp/rv/wt && python3 -c 'import logging; from auth.session import refresh; logging.basicConfig(level=logging.INFO); refresh("u1", "tok-123")') > /tmp/rv/log.txt 2>&1; echo "exit=$?"` → exit=0, `INFO:auth.session:refreshed tok-123`: the token's value in the info log
  - V3: `git -C /tmp/rv/wt grep -n -e refresh -e expires_at > /tmp/rv/grep.txt 2>&1; echo "exit=$?"` → exit=0, design: auth/session.py and web/auth.js only, so no other renewal to reuse or copy; dependencies' source not searched
- **Unchecked:** the client retry path in web/auth.js, which no test or run reaches
- **Blocking:**
  1. Token in the log: auth/session.py:44: every refresh writes the token's value to the info log, so anyone with log access can sign in as each user who refreshed (V2) — log the session id instead
- **Should fix:**
  2. Log untested: tests/test_session.py:30: test_refresh asserts only the new expiry and no test reads the log line, so the leak could return unseen (V1: the suite passes with the token logged) — assert the logged text holds the session id and not the token
- **Waiting on:** none
- **Suggestions:**
  3. Password in the log (pre-existing): auth/login.py:18: the login path logs the raw request body, password field included (auth/login.py:18) — redact the body by field name; offered as an issue
</example>
