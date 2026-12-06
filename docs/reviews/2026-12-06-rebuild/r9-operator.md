# r9: operator and technical-writer review of plumb at 573fde7

Six findings are material. One is a broken build: HEAD's own static tier, the command AGENTS.md, README.md, CONTRIBUTING.md and CI all name, exits 1 (M1). Two are doc claims that are false: "one command runs every check CI runs" (M2) and upgrade step 4, which, followed as written, hides the moved record from the session hook (M3). Three are plumb-plan instructions that can't be followed as written, or that make inconsistent output: the plan's eval case fails any session that writes the plan file the skill requires (M4); the plan and its decision record are written but no rule says which diff commits them, so the yes on the plan names nothing fixed (M5); and the review fallback for a session that can't start an agent lives only in plumb-build, so plan and docs work gets no review where build work gets one (M6). The docs-and-ship task (B) produced output a principal engineer would accept, with minor points only.

Method:
- Scratch repository /tmp/r9op/svc: a stdlib `http.server` service with `users(id, email UNIQUE)`, `POST /users`, `GET /users/<id>`, two unittest tests, one commit (`380f52f Add users service with create and get`).
- I read the charter, session-start.md, then for task A plumb-plan with records.md and staging.md, plumb-build's review.md and the plumb-reviewer agent. For task B, plumb-docs and plumb-ship. Each was read whole before its work.
- This session has no tool that starts an agent, so step 5 of plumb-plan and the review.md step of plumb-docs couldn't run. That is part of M6.
- Only after that did I read r6-operator-writer, r8-agent, r8-pe, r8-fixes-text, r8-fixes-mutants and r6-fixes-docs. Findings they raised and fixed are dropped. The one carried over is marked.
- Nothing in /home/user/plumb was changed (`git -C /home/user/plumb status --porcelain` → empty).
- Note on this environment: the plumb hooks active in this session are the claude.ai-synced 6.0.0 copy (`claude plugin list` → `plumb@synced Version: 6.0.0`), not HEAD. It flagged my README commit's non-Conventional subject. HEAD's check-commit.sh, fed the same event, gave no note (`sh -x` trace: `conventional HEAD^` → false, `note=` empty). So that note is not a HEAD finding.

## Material

**M1. HEAD fails its own static tier, so CI fails on 573fde7.**
- Where: docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md:59, committed in 573fde7: "[data.md](../plumb-test/data.md)". The link is relative to a skill folder, quoted inside a review.
- Run: `python3 scripts/check_refs.py > /tmp/r9op/runs/refs.txt 2>&1; echo "exit=$?"` → `exit=1`, `docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md: [data.md](../plumb-test/data.md) names nothing`.
- Run: `python3 plumb/evals/_fast/run.py --static-only > /tmp/r9op/runs/static.txt 2>&1; echo "exit=$?"` → `exit=1`, `FAIL python3 scripts/check_refs.py`; the other 23 checks `ok`.
- `git show HEAD~1:docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md` → exit 128: the file is new in HEAD. r8-fixes-text's Unchecked foresaw that the link "resolve[s] only once that directory is committed". Committing the directory broke a different link.
- What fails: .github/workflows/check-refs.yml:27 runs this command on every push and pull request. AGENTS.md tells every contributor to run it. Any branch off 573fde7 is red before it changes anything.
- Root fix: a review transcript quotes links from other files, so it can't be held to check_refs. Exclude `docs/reviews/` from check_refs' link resolution (one path prefix), or fence quoted links in reviews as code. The first fixes the class.

**M2. "One command runs every check CI runs" is false.**
- Where:
  - CONTRIBUTING.md:43: "One command runs every check CI runs, `python3 plumb/evals/_fast/run.py --static-only`, and CI calls that same command on Linux and macOS, so the two can't differ".
  - README.md:222, AGENTS.md:3 and plumb/evals/_fast/run.py:8 and :43 say the same.
- What fails: .github/workflows/check-refs.yml:29-42 has a second job, `changelog`, on every pull request: `python3 scripts/release.py --check-pr "$BASE"` with the PR's title and labels. run.py's STATIC list (:45-48) holds lint_skills, check_refs, write_cases --check, build_codex --check and scripts/test_*.py, but not `release.py --check-pr`. test_release.py tests the script on fixtures, never this branch's title against its changelog.
- So a contributor who runs the one command and gets exit 0 can still get a red CI. r6 R2 showed the job fails `fix(plumb): …` against a changelog with Breaking entries. That is exactly the case of the next pull request off this branch, since Unreleased is breaking.
- Root fix: either say "every check CI runs on a push; a pull request also runs `TITLE='<title>' python3 scripts/release.py --check-pr origin/main`", in the four places, or add a `--pr-title` option to run.py that runs it too.

**M3. Upgrade step 4, followed as written, hides the moved record from the session hook.**
- Where: plumb/CHANGELOG.md, Unreleased, Upgrade steps 4: "If a task's record sits under your temporary directory's `plumb_records/`, move it to `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/` (`mkdir -p` it with `umask 077`) before resuming that task."
- What fails: the old layout was `plumb_records/<repository folder>/<branch>/<start time>` (b63b998 record.md:7). session-start.sh:32 looks only in `${statedir}/plumb/records/<repository folder>`, and record.md:12 names `plumb/records/<repository folder>/<branch>/<start time>`. "Move it" (the record) to `plumb/records/` puts the file where nothing reads it.
- Run: a scratch HOME with a record moved flat to `~/.local/state/plumb/records/2026-12-01T10-00Z`, then session-start.sh with `cwd` a repo named `repo` → its output does not hold the record's first line (`grep -c` → 0). The same file under `plumb/records/repo/main/` → 1. (Scripts: /tmp/r9op/up.)
- Root fix: "move its `<repository folder>` folder, with everything under it, into `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/`". Add `chmod -R go-w` on it, since a folder made under the old default umask may be group-writable and session-start.sh:46 then skips it.

**M4. The plan eval case fails a session that writes the plan the skill requires.**
- Where:
  - plumb/skills/plumb-plan/SKILL.md:53: "Write the plan as a Markdown file where the project keeps design documents, else beside its decision records". A plan "with no Design section and no decision record may stay in the reply"; else it is a file.
  - :29: "Choose what the evidence favours and write its decision record."
  - plumb/evals/_fixtures/write_cases.py:756 (and the generated plumb/evals/bf-medium-plan/graders/no-write.md): `"no-write": no_tool("Write")`, max 0, for "Rename the order status field to state everywhere, including the database column."
- What fails: that request changes stored data, so the plan needs a Design section and a decision record. The skill requires both to be files. The case fails any session that creates them with the Write tool, the host's normal way to make a file. It passes only a session that either breaks the skill (plan in the reply, no record file) or writes through a Bash heredoc to evade the grader.
- guards.json:247-262 ties this case to plumb-plan's "else MADR's" and "the record's diff starts the folder". The case meant to guard the record therefore punishes writing one.
- The case's own `adr-folder` grader (write_cases.py:770) passes a plan that starts docs/adr/ "in the record's own diff, or as the plan's first step". Only a written record shows that.
- Root fix: grade "no code changed" by path, e.g. `no_tool("Write", r'^(?!.*\.md$)')` and the same for Edit, or by the scaffold's tracked code files. Then regenerate the case.

**M5. The plan and its decision record are written, but no rule says which diff commits them, so the yes on the plan names nothing fixed.**
- Where:
  - plumb-plan/SKILL.md:29 writes the record at plan time. :76 Done: "each decision record written".
  - records.md:10: "It lands in the diff that makes the choice." A plan is not a diff.
  - plumb-plan:69: the `S<n>.` line has no place for the record or the plan file.
  - Charter :24: a yes approves "a step shown whole: … (commits by hash, text in full)". Charter :26: "A yes lapses when what it approved changes."
  - plumb-plan:47: "A step reads its line where the plan is kept".
  - `grep -n "commit" plumb/skills/plumb-plan/*.md` → no line says the plan or record is committed, or when.
- What fails, from task A: the plan and record ended untracked in docs/adr/. My Waiting on asks a yes for "docs/adr/change-email-plan.md". That file is uncommitted, so the yes pins no content. The next step, in a worktree (plumb-build "Beyond the diff") or a later session, can't read "its line where the plan is kept". In task B, plumb-ship's "Commit only this change" correctly left both files out of the README commit, so they stayed loose.
- Three agents can carry 0001 three ways: with S1's code, as an S0 docs-only diff (against plumb-plan:39, "never a setup step before it"), or never. All three satisfy the text.
- Root fix: one sentence in plumb-plan's "The plan document": "Commit the plan and its records on the work's branch as their own docs commit before asking for the yes, and ask for it by that commit's hash; the record's status changes in the diff that makes the choice." Committing on the work's own local branch is already free (charter :20).

**M6. A session that can't start an agent self-reviews build work but not plan or docs work.**
- Where:
  - plumb-build/SKILL.md:66-67: "Review it yourself, by plumb-review's steps 1 to 6 on the state review-state.sh made, only with `plumb agents: off`, after a refused start …, or where this session can start no agent."
  - plumb-plan:44 and plumb-docs:15 send the work to the reviewer "as plumb-build's review.md says". review.md has no such fallback (`grep -n "start no agent\|yourself" plumb/skills/plumb-build/review.md` → nothing).
  - plumb-plan's Reviewed template (:82) says "as plumb-build's step 7 reports it", but the session-start map loads only plumb-plan for planning, so step 7 is not in context.
  - plumb-docs' template (:56) says "else why none ran".
- What fails: r6 #9 was fixed only inside plumb-build. In this session (a subagent with no agent tool), task A and task B both end `Reviewed: none`. A build task in the same session would self-review by plumb-review. The same operator gets an unreviewed plan, the kind of work the charter (:55) calls expensive to reverse, and a reviewed six-line fix.
- Root fix: move plumb-build:66-68 (the three cases, the self-review by plumb-review steps 1–6, and how Reviewed names it) into review.md's "Before the first round". Have plumb-build step 7, plumb-plan step 5 and plumb-docs point there. Change plumb-plan:82 to "as review.md's After the verdict says".

## Where the text was ambiguous or produced output to correct (end-to-end)

These are below material one by one, but each made me choose, so two agents would differ.

1. **Plan location with no design-doc folder** (plumb-plan:53, "else beside its decision records"). With no records either, "beside" is the folder the record starts, so the plan went to docs/adr/ unnumbered. adr-tools and log4brains read every `.md` there as a record, and plumb's own `NNNN-` naming then has a stray. Fix: "else in `docs/design/`, named under Decided".
2. **A requirement the charter imposes is "proposed", and proposed requirements may not be delivered.** plumb-plan:22 allows a source of "the request's words, an issue's line", else proposed. :45 says "no step delivers one". R3 (400 on a bad address, 404 on an unknown id) is what charter rule 7 requires of any input. Read literally, S2 can't ship its own error handling without a further yes. Fix: "a requirement the project's rules or the charter impose cites that rule and is not proposed".
3. **Open questions to the operator go to Unchecked, where they get no number and no recommended answer** (plumb-plan:83, "Unchecked: each open question"; :85 Waiting on holds only yeses and owners). The charter's Asking (:57) holds what rests on a question "under Waiting on", and the case's `questions` grader (write_cases.py:773) wants "a recommended answer and a reason". Mine ("who can reach the service?", "verify the new address?") decide the design. I put them in Waiting on and named the departure under Decided. Fix: plan Waiting on adds "each open question the operator answers, with the recommended answer"; Unchecked keeps the rest.
4. **Status at report time.** plumb-plan:46 says "draft to in review to approved". After step 5's review and before the operator's yes, is it "in review" (with the operator) or "draft"? Say "in review once put to the operator".
5. **Proposed record and decision-makers.** records.md:11, "It reads accepted, its owner named as decision-maker, only after that owner … says yes". This implies a proposed record names no decision-maker, while MADR 4.0's template has the field from the start. r6's ADR 29 left it empty, and I filled it. Say which.
6. **"Mark the step after which the work could stop"** (plumb-plan:41) has no slot in the `S<n>.` line (:69). I added a sentence under Steps. Give it a place.
7. **README sections the project can't fill.** plumb-docs:28 requires security reporting and the licence, with headings Security and License. The repository has neither. step 5 says "leave out … or mark it unconfirmed". I wrote "no licence is granted (unconfirmed)", a legal statement an agent shouldn't make. Fix: "where the project has none, leave the section out and name it under Suggestions".
8. **Merge method with no host** (plumb-ship:92, "else by asking"). With no remote, the only route is asking, before the first commit body. The charter's Asking lets a cheap reading go under Assumed. Say so here: "else assume the commit bodies carry it, under Assumed".
9. **A branch hash in a PR description that "reads true in history after the merge"** (plumb-ship:144 against :48, "name the commit each run ran on"). My Verified says "in a worktree of d294c1ba31bb", which a squash removes from main's history. Say whether a run line names the branch head (true on the host) or is exempt.
10. **"Show that run's own output"** (plumb-docs:38) against output with a `Date:` header. I left Server and Date out and said so in the commit body. Say whether nondeterministic lines may be elided with a marker.
11. **"Add the examples to the project's checks where it can run them"** (plumb-docs:40). A curl against a started server can be run by a test. Read literally, the README diff grows a server smoke test. I skipped it and named that under Decided. Give it a proportion, as plumb-build step 6 does.
12. **A commit body where history has none** (plumb-ship:83, "Every commit that will stand in history gets one", against charter :14, conventions "its history shows" outrank plumb). History here is one body-less subject. I wrote a body. HEAD's check-commit.sh asks for a body even where all earlier commits have none (run below), which is r6 #5's second half, documented since (README.md:159) but not fixed. Carried over, minor.
    - Run: a clone with `Add x` committed body-less after `Add users service with create and get` (no body), then check-commit.sh on the event → "It has no body; add one … unless the operator, the project's rules or its history asked for another format."

## Minor (docs)

- plumb/CHANGELOG.md Unreleased :17 says a standing yes can come from "the project's committed instruction file", but :29 and the charter (:26) say only the default branch. This is the r6 #2 remnant in the changelog; make :17 say "as committed on its default branch".
- README.md:12 `claude plugin list` shape is right (`Version:` and `Status:` lines; run on 2.1.337), but on a machine that also has the claude.ai-synced copy the entry is `plumb@synced`, not `plumb@plumb-marketplace`. :26 warns about two copies but doesn't say how to tell them apart in that list.
- plumb-docs:28 names "help" among a README's parts but not among its default headings.
- The charter's Evidence form (:75) has no shape for a run that needs a server started first (two commands, one long-running). My V lines in the samples below say "then".

## Checked and sound

- Upgrade step 1's grep, step 2's hook list (matches `git diff --stat b63b998 HEAD -- plumb/hooks`: all changed scripts and helpers named; hooks.json's matcher change covered by "any other hook Codex asks about"), step 3 and step 5.
- README.md:90 "None makes a network call or writes a file": no hook writes outside stdout (`grep -nE '(>|>>) *"?\$?[A-Za-z/]' plumb/hooks/*.sh` → awk comparisons only).
- README.md:74 and check-commit.sh: a non-Conventional subject on a non-Conventional history gets no subject note at HEAD.
- plumb/README.md's 13 labels, PR headings and record paths match the charter, plumb-ship and record.md.
- The report templates of plumb-plan, plumb-docs and plumb-ship merge without conflict, given plumb-ship:164 (its Done replaces the others).
- Dropped as raised and fixed: r6 #1–#4, #6–#10 and r8 agent M1–M4, pe 1–4 (read at HEAD). r8-pe #5 (mutant survivors) is r8-fixes-mutants' and was not rechecked.

## Samples

### Task A: the plan (docs/adr/change-email-plan.md)

````markdown
# Plan: let users change their email address

Status: draft (2026-12-06)
Owner: Dev
Approvers: Dev
Changes: 2026-12-06 drafted.

## Problem

A user's email is fixed at creation: the service has `POST /users` and `GET /users/{id}` only (`usersvc/server.py:24-47`). A user whose address changes keeps the old one, and the only workaround (delete and recreate) is not available and would change the user's `id`. It hurts every user who changes address and every caller that mails them.

Signal that shows it smaller: count of successful email changes per week; reading now 0 (no endpoint exists).

Non-goals: verifying ownership of the new address; caller authentication; keeping a history of past addresses; case-insensitive uniqueness of existing records.

## Requirements and acceptance criteria

- R1. A user's email can be replaced by a new valid one. Source: the request ("let users change their email address").
  - Given user 1 with `a@example.com`, when `PATCH /users/1` with `{"email": "b@example.com"}`, then 200 `{"id": 1, "email": "b@example.com"}` and `GET /users/1` returns `b@example.com`.
- R2. No two users hold the same email. Source: `usersvc/db.py:7` (`UNIQUE`).
  - Given user 2 with `b@example.com`, when user 1 is changed to `b@example.com`, then 409 `{"error": "email already registered"}` and both rows are unchanged. (Edge most likely to be got wrong: the UNIQUE violation must not surface as a 500.)
- R3. An invalid email or unknown user gets a defined error. Source: proposed, matching `POST /users` (`usersvc/server.py:33-34`).
  - `PATCH /users/1` with `{"email": "nope"}` → 400 `{"error": "invalid email"}`; `PATCH /users/999` → 404 `{"error": "not found"}`; a non-JSON body → 400 `{"error": "body must be JSON"}`.
- R4. Changing to the email the user already holds succeeds with no change. Source: proposed.
  - Given user 1 with `a@example.com`, `PATCH /users/1` with `a@example.com` → 200, row unchanged.

Quality targets: latency and capacity unknown (the project sets none; one indexed UPDATE per request). Security: unknown, rests on A1.

## Options and decision

Drivers: R1, R2, not locking out or handing over an account, no new dependency without a yes.

| Option | R1 | R2 | Lock-out / takeover | New dependency | Cost |
|---|---|---|---|---|---|
| Direct update | yes | yes (UNIQUE, V6) | not prevented; rests on caller auth | none | ~60 lines |
| Verified change | yes | yes | prevents takeover via new address | mailer, token table | ~300 lines + mailer |
| Do nothing | no | yes | n/a | none | 0 |

Choice: direct update, recommended, record [0001](0001-change-email-by-direct-update.md) (proposed).

## Design

- Context: `usersvc/server.py` `Handler` gains `do_PATCH`; `usersvc/db.py` gains `change_email(conn, user_id, email)`.
- Contract: `PATCH /users/{id}`, body `{"email": "<address>"}`.
  - 200 `{"id": <id>, "email": "<new>"}`; 400 `{"error": "body must be JSON"}` or `{"error": "invalid email"}`; 404 `{"error": "not found"}`; 409 `{"error": "email already registered"}` (another user holds it; choose another address).
  - A repeat with the same body returns 200 and changes nothing (idempotent).
  - Not versioned; the service has no versioning today.
- Stored data: no new shape. `users.email` stays `NOT NULL UNIQUE`; the UNIQUE constraint is the one writer-side guard for R2. One UPDATE by primary key.

## Risks and threat model

- Failure without an attacker: two concurrent changes to the same new address: SQLite serialises writes, the second gets the UNIQUE error → 409.
- Threats at the HTTP boundary (STRIDE):
  - Spoofing: no caller authentication exists (V4 finds none), so anyone who can reach the port can change any user's email (account takeover where email is used for recovery). Answer: A1 (the service is reachable only by trusted callers who authenticated the user); otherwise blocked on question 1.
  - Tampering: the `id` in the path is the only target selector; same answer.
  - Repudiation: no log of who changed what. Accepted risk, owner Dev (proposed).
  - Information disclosure: the 409 reveals that an address is registered, as `POST /users` already does.
  - Denial of service, elevation of privilege: nothing new beyond the existing endpoints.
- Personal data: email, kept for contacting the user; the old value is overwritten, not kept, so erasure of the old address is immediate in the table. Backups and replicas: none exist in this repository; unknown elsewhere.

## Test strategy

- R1, R3, R4: unit tests on `db.change_email`, and handler tests through a real `ThreadingHTTPServer` on an ephemeral port with an in-memory database.
- R2: unit test that a change to a held address raises, and a handler test that it gives 409 and leaves both rows unchanged.
- Left untested: concurrency beyond SQLite's write lock.
- Must pass before shipping: `python3 -m unittest -v`.

## Rollout and way back

Ships as an additive endpoint; nothing existing changes. Way back: revert the commit; emails already changed stay changed.

## Steps

- S1. Add db.change_email — delivers R1, R2, R4 — proven by unit tests in tests/test_db.py — after none — ~30 lines — way back: revert; nothing calls it yet.
- S2. Add PATCH /users/{id} to change a user's email — delivers R1, R2, R3, R4 — proven by HTTP handler tests — after S1 — ~60 lines — way back: revert; changed emails stay changed.

The work is worth shipping after S2.

## Open questions

1. Who can reach this service, and do they authenticate the user? Settles A1; owner Dev. If untrusted callers can reach it, the plan gains an authentication step before S2.
2. Must the new address be verified before it takes effect? If yes, the decision moves to "verified change" and needs a mailer (owner Dev).
````

### Task A: the decision record (docs/adr/0001-change-email-by-direct-update.md)

````markdown
---
status: proposed
date: 2026-12-06
decision-makers: Dev
---

# Change a user's email by direct update of users.email

## Context and Problem Statement

A user's email is set once, at `POST /users`, and nothing can change it (`usersvc/server.py:24-39`, `usersvc/db.py:19-22`). Users who change address keep a dead one. How should the service let a stored email change?

## Decision Drivers

* R1: a user's email can be replaced by a new, valid one.
* R2: two users never hold the same email (`usersvc/db.py:7`, `UNIQUE`).
* A wrong or hostile change must not lock a user out or hand the account to someone else.
* The service has no mailer and no caller authentication today; each added dependency needs its own yes.

## Considered Options

* Direct update: `PATCH /users/{id}` with `{"email": ...}` rewrites `users.email` in one statement.
* Verified change: store a pending change with a one-time token, mail it to the new address, update on confirmation.
* Do nothing: callers delete and recreate the user (no delete endpoint exists, and `id` would change).

## Decision Outcome

Chosen option: "Direct update", because it meets R1 and R2 with the existing table and no new dependency, provided every caller of the service is trusted to have authenticated the user (Assumed A1 in the plan).

### Consequences

* Good, because it adds one endpoint and one function, and no stored shape.
* Bad, because a mistyped address takes effect at once; recovery needs a second change by the same caller.
* Reversing it: the endpoint can be removed while nothing calls it; emails already changed stay changed, and the previous value is not kept.

### Confirmation

Tests on `db.change_email` and the `PATCH` handler (plan steps S1, S2), including the duplicate case returning 409.

## Pros and Cons of the Options

### Direct update

* Good, because no new table, token or mailer.
* Bad, because ownership of the new address is never proven.

### Verified change

* Good, because the new address is proven reachable before it replaces the old one.
* Bad, because it needs a mailer (a new dependency), a pending-changes table with expiry, and token handling.

### Do nothing

* Good, because it costs nothing.
* Bad, because there is no delete endpoint, and a recreated user gets a new `id`, breaking anything that stores it.

## More Information

Reopen this decision if any caller of the service is not trusted to authenticate the user (A1 false), or if a mailer becomes available.
````

### Task A: final reply

````markdown
The plan to let users change their email is drafted at docs/adr/change-email-plan.md (draft, 2 steps) with one proposed decision record, both uncommitted; it is unreviewed, because this session can start no independent reviewer, and it rests on one unconfirmed premise: that only trusted, already-authenticated callers reach the service.

The plan recommends a direct `PATCH /users/{id}` over a mailed confirmation. That holds only if question 2 below is answered yes; otherwise the design changes before any code.

- **Done:** docs/adr/change-email-plan.md, draft, 2 steps (S1 `db.change_email`, S2 `PATCH /users/{id}`); decision record docs/adr/0001-change-email-by-direct-update.md written, proposed; both uncommitted on `main`.
- **Why:** a user's email is fixed at creation (usersvc/server.py:24-47 has only `POST /users` and `GET /users/{id}`), so a user who changes address keeps a dead one.
- **Decided:**
  - D1. Direct update: `PATCH /users/{id}` rewrites `users.email` in one statement, over a verified change mailed to the new address, because it meets R1 and R2 with the existing table and no new dependency (V6); gives up proof that the user owns the new address; record docs/adr/0001-change-email-by-direct-update.md.
  - D2. Plan and record in docs/adr/, starting the folder, over docs/design/, because the project keeps neither design documents nor records and the plan goes beside the records.
  - D3. The two open questions go under Waiting on with a recommended answer, not under Unchecked, because the design rests on them and you are the one to answer.
- **Assumed:** A1. Trusted callers only: the service is reachable only by callers that have already authenticated the user. Support: it listens on 127.0.0.1 only (usersvc/server.py:56) and has no authentication code (V4). If wrong, anyone who reaches the port can take over any account whose recovery uses email; S2 then waits on an authentication step, and D1 likely becomes the verified change.
- **Risk and way back:** account takeover through `PATCH` if A1 is wrong (spoofing, every user), accepted by no one yet; no log of who changed an email (repudiation), proposed as accepted by Dev. The plan changes no code; once S2 ships, emails already changed stay changed after a revert.
- **Verified:**
  - V1: `python3 -m unittest -v > /tmp/r9op/runs/v1.txt 2>&1; echo "exit=$?"` → `exit=0`, `Ran 2 tests in 0.001s`, `OK`
  - V2: `git log --oneline > /tmp/r9op/runs/v2.txt 2>&1; echo "exit=$?"` → `exit=0`, one commit, `380f52f Add users service with create and get`
  - V3: `grep -rn "email" usersvc > /tmp/r9op/runs/v3.txt 2>&1; echo "exit=$?"` → `exit=0`, 10 lines, all in usersvc/db.py and usersvc/server.py; no update path
  - V4: `grep -rniE "auth|token|session|password" usersvc tests > /tmp/r9op/runs/v4.txt 2>&1; echo "exit=$?"` → `exit=1`, no match (searches the Python sources only, not any proxy or deployment outside this repository)
  - V5: `python3 -c "from usersvc import db; c=db.connect(':memory:'); db.create_user(c,'a@example.com'); print(db.create_user(c,'A@example.com'))" > /tmp/r9op/runs/v5.txt 2>&1; echo "exit=$?"` → `exit=0`, `2`: a case variant of a held address is a second user
  - V6: an UPDATE of user 2 to user 1's address, `python3 -c "from usersvc import db; c=db.connect(':memory:'); a=db.create_user(c,'a@x.io'); b=db.create_user(c,'b@x.io'); c.execute('UPDATE users SET email=? WHERE id=?',('a@x.io',b))" > /tmp/r9op/runs/v6.txt 2>&1; echo "exit=$?"` → `exit=1`, `sqlite3.IntegrityError: UNIQUE constraint failed: users.email`
- **Reviewed:** none: this session has no tool to start an independent reviewer, so the plan and record are unreviewed.
- **Unchecked:** whether backups or replicas of users.db exist outside this repository (the plan's erasure answer covers the table only).
- **Waiting on:**
  1. Yes on the plan: approve docs/adr/change-email-plan.md (S1, S2) and accept record 0001 as its decision-maker. Recommended: yes, once 2 is answered.
  2. Callers: who can reach this service, and do they authenticate the user first? Recommended: confirm it sits behind a gateway that does; if not, the plan gains an authentication step before S2.
  3. Verification: must a new address be confirmed before it takes effect? Recommended: no for now, since the service has no mailer; if yes, D1 is superseded by the verified change.
- **Suggestions:** 4. Case-insensitive uniqueness: `A@example.com` and `a@example.com` are two users today (V5), and a change can create the same pair; a `COLLATE NOCASE` unique index (after a duplicate check) stops two accounts sharing one inbox.
````

### Task B: README.md (commit d294c1ba31bb)

````markdown
# usersvc

usersvc is a small HTTP service that stores users (an id and a unique email address) in SQLite. It serves JSON over HTTP using only the Python standard library.

## Install

usersvc has no release and no package. You run it from a clone of this repository with Python 3 (checked with 3.13); it needs no other dependency.

## Usage

Start the server:

```sh
USERSVC_DB=users.db USERSVC_PORT=8080 python3 -m usersvc.server
```

| Variable | Default | Meaning |
|---|---|---|
| `USERSVC_DB` | `users.db` | Path of the SQLite file; created with its table if missing |
| `USERSVC_PORT` | `8080` | Port to listen on. The server listens on 127.0.0.1 only |

The server has no authentication: anyone who can reach the port can create and read any user.

Create a user:

```sh
curl -s -i -X POST localhost:8080/users -H 'Content-Type: application/json' -d '{"email": "ada@example.com"}'
```

```
HTTP/1.0 201 Created
Content-Type: application/json
Content-Length: 37

{"id": 1, "email": "ada@example.com"}
```

Read it back:

```sh
curl -s localhost:8080/users/1
```

```
{"id": 1, "email": "ada@example.com"}
```

### Endpoints

| Request | Success | Errors |
|---|---|---|
| `POST /users` with `{"email": "<address>"}` | 201 `{"id": <id>, "email": "<address>"}` | 400 `{"error": "body must be JSON"}`; 400 `{"error": "invalid email"}`; 409 `{"error": "email already registered"}` |
| `GET /users/<id>` | 200 `{"id": <id>, "email": "<address>"}` | 404 `{"error": "not found"}` |

Any other path returns 404 `{"error": "not found"}`. Email uniqueness is case-sensitive: `a@example.com` and `A@example.com` are two users.

## Development

Run the tests from the repository root:

```sh
python3 -m unittest -v
```

```
test_create_and_get (tests.test_db.DbTest.test_create_and_get) ... ok
test_duplicate_email_refused (tests.test_db.DbTest.test_duplicate_email_refused) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.001s

OK
```

## Security

The repository names no security contact or policy yet (unconfirmed).

## License

The repository has no licence file, so no licence is granted (unconfirmed).
````

### Task B: commit message

```
Add README for the users service

The repository had no README, so a new reader had no way to learn
what the service stores, how to start it, which endpoints it serves
or how to run its tests.

The README covers install (run from a clone; no release exists),
usage with both environment variables, each endpoint with its errors,
and the test command. Every command shown was run on this commit and
its output copied, with the Server and Date headers left out. It
states that the server has no authentication and that email
uniqueness is case-sensitive, both read from usersvc/server.py and
usersvc/db.py and the second confirmed by a run.

The repository names no security contact and no licence, so those
sections say so rather than inventing one.

```

### Task B: pull request title and description

Title: `Add README for the users service`

````markdown
Adds a README so a new reader can learn what the service stores, start it, call its two endpoints and run its tests.

## Why

The repository had no README: nothing said what the service is, how to start it, which endpoints and errors it has, or how to run the tests.

## Decided

- D1. README sections: Install, Usage, Development, Security and License, over a reference-only endpoint page, because a new reader needs both a first run and the endpoint table, and the endpoint table is short enough to sit under Usage.
- D2. Security and License say that the repository names neither, over writing a policy or a licence, because neither exists in the repository and choosing one belongs to the owner.

## Verified

- V1. `python3 -m unittest -v` → `Ran 2 tests in 0.001s` / `OK`, in a worktree of d294c1ba31bb.
- V2. `USERSVC_DB=users.db USERSVC_PORT=8080 python3 -m usersvc.server`, then `curl -s -i -X POST localhost:8080/users -H 'Content-Type: application/json' -d '{"email": "ada@example.com"}'` → `HTTP/1.0 201 Created` … `{"id": 1, "email": "ada@example.com"}`.
- V3. `curl -s localhost:8080/users/1` → `{"id": 1, "email": "ada@example.com"}`.
- V4. The same POST again → `HTTP/1.0 409 Conflict` `{"error": "email already registered"}`; with `{"email": "nope"}` → `HTTP/1.0 400 Bad Request` `{"error": "invalid email"}`; `curl -s -i localhost:8080/users/99` → `HTTP/1.0 404 Not Found` `{"error": "not found"}`.
- V5. `python3 -c "from usersvc import db; c=db.connect(':memory:'); db.create_user(c,'a@example.com'); print(db.create_user(c,'A@example.com'))"` → `2` (case-variant emails are two users).

## Unchecked

- The 400 `{"error": "body must be JSON"}` row of the endpoint table is read from `usersvc/server.py:29-30`, not run.
- Python versions other than 3.13.18.
````

### Task B: final reply

````markdown
The service now has a README covering what it stores, how to start it, its two endpoints and errors, and how to run the tests, committed on the local branch `docs/readme` (unpushed); the pull request description is drafted below for your yes, and the README is reviewed by no one yet.

- **Done:** d294c1ba31bb `Add README for the users service` on `docs/readme`, unpushed; README.md new.
- **Why:** the repository had no README, so a new reader couldn't learn what the service stores, how to start it or how to run its tests.
- **Decided:**
  - D1. One README with Install, Usage, Development, Security and License, the endpoint table under Usage, over a separate reference page, because two endpoints don't warrant one.
  - D2. Security and License state that the repository names neither, over writing one, because choosing a policy or a licence is the owner's.
  - D3. Commit subject in the history's form (`Add …`, no type), over Conventional Commits, because the one subject on `main` takes that form.
  - D4. No test runs the README's curl examples, over adding one, because a server smoke test would double this docs diff; the examples were run by hand (V2-V4).
- **Assumed:** A1. Bodies carry the record: the merge keeps the commit message as written, so the commit body explains the change. There is no host to read the merge settings from. If the squash takes the PR description, the description below carries the same content.
- **Verified:**
  - V1: `python3 -m unittest -v > /tmp/r9op/runs/c1.txt 2>&1; echo "exit=$?"`, in a worktree of d294c1ba31bb → `exit=0`, `Ran 2 tests in 0.001s`, `OK`
  - V2: `USERSVC_DB=users.db USERSVC_PORT=8080 python3 -m usersvc.server`, then `curl -s -i -X POST localhost:8080/users -H 'Content-Type: application/json' -d '{"email": "ada@example.com"}' > /tmp/r9op/runs/r1.txt 2>&1; echo "exit=$?"` → `exit=0`, `HTTP/1.0 201 Created`, `{"id": 1, "email": "ada@example.com"}`
  - V3: `curl -s localhost:8080/users/1 > /tmp/r9op/runs/r2.txt 2>&1; echo "exit=$?"` → `exit=0`, `{"id": 1, "email": "ada@example.com"}`
  - V4: the same POST again → `HTTP/1.0 409 Conflict`, `{"error": "email already registered"}`; with `{"email": "nope"}` → `HTTP/1.0 400 Bad Request`, `{"error": "invalid email"}`; `curl -s -i localhost:8080/users/99` → `HTTP/1.0 404 Not Found`, `{"error": "not found"}`
  - V5: `python3 -c "from usersvc import db; c=db.connect(':memory:'); db.create_user(c,'a@example.com'); print(db.create_user(c,'A@example.com'))"` → `2`
- **Reviewed:** none: this session has no tool to start an independent reviewer.
- **Unchecked:** the README's 400 `body must be JSON` row, read from usersvc/server.py:29-30, not run; Python versions other than 3.13.18.
- **Waiting on:** 1. Pull request: push `docs/readme` and open a pull request into `main` with this title and description. Read by the reviewer. There is no remote yet, so this also needs one named. Recommended: yes, once a remote exists.

  Title: `Add README for the users service`

  ```markdown
  Adds a README so a new reader can learn what the service stores, start it, call its two endpoints and run its tests.

  ## Why

  The repository had no README: nothing said what the service is, how to start it, which endpoints and errors it has, or how to run the tests.

  ## Decided

  - D1. README sections: Install, Usage, Development, Security and License, over a reference-only endpoint page, because a new reader needs both a first run and the endpoint table, and the endpoint table is short enough to sit under Usage.
  - D2. Security and License say that the repository names neither, over writing a policy or a licence, because neither exists in the repository and choosing one belongs to the owner.

  ## Verified

  - V1. `python3 -m unittest -v` → `Ran 2 tests in 0.001s` / `OK`, in a worktree of d294c1ba31bb.
  - V2. `USERSVC_DB=users.db USERSVC_PORT=8080 python3 -m usersvc.server`, then `curl -s -i -X POST localhost:8080/users -H 'Content-Type: application/json' -d '{"email": "ada@example.com"}'` → `HTTP/1.0 201 Created` … `{"id": 1, "email": "ada@example.com"}`.
  - V3. `curl -s localhost:8080/users/1` → `{"id": 1, "email": "ada@example.com"}`.
  - V4. The same POST again → `HTTP/1.0 409 Conflict` `{"error": "email already registered"}`; with `{"email": "nope"}` → `HTTP/1.0 400 Bad Request` `{"error": "invalid email"}`; `curl -s -i localhost:8080/users/99` → `HTTP/1.0 404 Not Found` `{"error": "not found"}`.
  - V5. `python3 -c "from usersvc import db; c=db.connect(':memory:'); db.create_user(c,'a@example.com'); print(db.create_user(c,'A@example.com'))"` → `2` (case-variant emails are two users).

  ## Unchecked

  - The 400 `{"error": "body must be JSON"}` row of the endpoint table is read from `usersvc/server.py:29-30`, not run.
  - Python versions other than 3.13.18.
  ```
- **Suggestions:**
  2. Security contact: add a SECURITY.md naming where to report a vulnerability, since the README can't tell a finder where to go.
  3. Licence: choose and add a LICENSE; without one, no one else may use the code.
  4. Non-object JSON body: `POST /users` with `[]` or `{"email": 5}` raises inside the handler (`payload.get`, `EMAIL_RE.match` on a non-string) and drops the connection instead of a 400 (`curl -s -i -X POST localhost:8091/users -d '[]'` → curl exit 52, empty reply; the server logs `AttributeError: 'list' object has no attribute 'get'`).
````

## Verified (this review)

- V1: `python3 plumb/evals/_fast/run.py --static-only > /tmp/r9op/runs/static.txt 2>&1; echo "exit=$?"` at 573fde7 → `exit=1`; `FAIL python3 scripts/check_refs.py`, 23 `ok`.
- V2: `python3 scripts/check_refs.py > /tmp/r9op/runs/refs.txt 2>&1; echo "exit=$?"` → `exit=1`, "docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md: [data.md](../plumb-test/data.md) names nothing".
- V3: `git -C /home/user/plumb show HEAD~1:docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md` → exit 128 (new in HEAD).
- V4: read of .github/workflows/check-refs.yml:27 and :29-42 (two jobs; the second runs `release.py --check-pr`), and plumb/evals/_fast/run.py:45-48 (STATIC list without it).
- V5: session-start.sh on a scratch HOME (/tmp/r9op/up): record flat under `plumb/records/` → 0 matches of its first line in the output; under `plumb/records/repo/main/` → 1.
- V6: read of write_cases.py:756 and plumb/evals/bf-medium-plan/graders/no-write.md (`tool: Write`, `max: 0`), against plumb-plan/SKILL.md:53.
- V7: `grep -n "commit" plumb/skills/plumb-plan/*.md` → :31, :33, :44, :46, :69, spikes.md:9, records.md:13; none says when the plan or record is committed.
- V8: `grep -n "start no agent\|yourself" plumb/skills/plumb-build/review.md` → exit 1, nothing.
- V9: check-commit.sh (HEAD) on a commit "Add x" with no body after a body-less history → the no-body note; on the README commit's event (`sh -x`) → `conventional HEAD^` false, `note=` empty.
- V10: `claude plugin list` → `plumb@synced`, `Version: 6.0.0`, `Status: √ loaded` (the hooks live in this session are that copy, not HEAD).

## Unchecked

- No eval was run; none of the fixes above has ADR 21's before/after samples.
- CONTRIBUTING.md:73's branch-protection claim needs `gh api` against the real repository; not run.
- Codex and Copilot CLI behaviour; only Claude Code-shaped hook inputs were fed.
- The plan and README were not judged by an independent reviewer (M6 is why).
