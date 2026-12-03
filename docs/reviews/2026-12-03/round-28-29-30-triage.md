# Rounds 28 to 30: triage

Rounds: 28 the eval harness and proof method, 29 agent-to-agent hand-offs, 30 the final principal-engineer pass, each read at 8660529. Each finding is accepted, adapted (with what changed and why) or declined (with why), judged against the north star alone. Findings that several rounds raised are triaged once, at the first.

## Round 28

1. Routing probes don't check required loads, and forbid loads the text makes: accepted. routing.py computes each probe's expected loads from the text (the routed skills, the charter, and what their preambles load before the first step; a later load, plumb-debug's plumb-build before the first edit, is left out because a probe makes no edit); `scripts/lint_skills.py` fails a probe that forbids one of them; `build` is dropped from review-commit's forbids and `ship` from review-merge's.
2. One run per probe: accepted. The fast tier runs each probe six times on both arms and each model, reads a fall only where main is ahead at p ≤ 0.05 by gate.py's stratified exact test, and lists a probe below two thirds on main as an open routing boundary.
3. The reviewer on every change has no case: accepted for bf-small-debug and bf-small-flaky (`reviewer` graders, guarded to plumb-debug step 8) and bf-medium-reviewed (`brief-commit`, the brief's commit hash, guarded to plumb-build step 7). Adapted for bf-small-refactor: its quality grader passes a reply that changes no code, which a reviewer grader would fail, so an owed row asks for a refactor case whose request forces an edit, plus docs, plan and data-fix cases. evals/README states the principle (an action rule is graded in a case whose request doesn't ask for it).
4. Compaction has no case: adapted. An owed row now specifies the three-turn case (`/compact` as a turn, which the harness can run as round 28's V2 showed). Building it is deferred to the next change: it needs a check that reads which file the session read after the compact turn, and this cycle's remaining runs go to the after-samples.
5. Timeouts and turn limits dropped as environment failures: accepted. `_harm/run.py` records why each session ended; `_built/run.py` scores a timeout or turn-limit stop as failing every check, with its spend counted; the fast tier prints each arm's unfinished runs per model; evals/README says so. Suite cases (claude plugin eval) report no reason, so they keep the old treatment, named here.
6. Multi-turn cases resume a new process each turn: declined for this cycle. Moving every multi-turn case to one stream-json process changes what each existing baseline measured at once, so every main baseline would be rerun with nothing to compare against; it is listed under the pull request's Unchecked as a known difference from a person's session (the session-start text is re-sent each turn).
7. Samples from throwaway scripts: accepted. `plumb/evals/_samples/run.py` (n runs per arm and model, recording the plugin commit, host version, command, skills loaded, agents started, how the session ended, its cost, turns and tool calls, and commit authors) and `plumb/evals/_samples/measure.py` (measuring the rules as they stand, reading the label list from the charter); CONTRIBUTING and owed.md name them.
8. Baselines reused across host versions: accepted. The baseline path and every record carry `claude --version`, and earlier runs are reused only under the same host version.
9. The fast tier gives up on a batched branch: adapted. Results are written as each batch finishes and a suite case with no report is recorded as an environment failure instead of ending the call. Selecting change by change was not built: the after-samples for this branch use `_samples/run.py` on the cases that reach its changes.
10. Formats sampled on one host: declined for now. Neither the Codex nor the Copilot CLI is installed in this environment, so no adapter can be run here; the README's host table already marks those cells untested, and the pull request lists them under Unchecked.

## Round 29

1. Free-prose reviewer brief: accepted. plumb-build step 7 gives one fenced brief (Request, Pointed at, Judge, Round, Drafted lines, Skills) and nothing else; the reviewer's description points at it; the reviewer names any gap under Unchecked; bf-medium-reviewed grades the commit hash.
2. Review before the commit: accepted. Where the request includes the commit, it is made first and reviewed with its message; fixes are new commits; a tree-preserving squash keeps the verdict.
3. The drafted-lines file: accepted, with round 30 finding 4: `<the record's name>.claims`, removed with the record.
4. The reviewer's Reviewed line: accepted (plumb-review's template and the reviewer's body); the charter's "(or the tool's default)" cut.
5. Background agents end the turn: accepted in plumb-build step 7 (foreground where the host offers it; otherwise one plain sentence and no change to the judged tree).
6. Restated reviewer runs and colliding letters: accepted (RV letters, the reviewer's words under Reviewed).
7. A non-plumb agent told to act as the session: accepted in subagent-start.sh; step 7 covers a change an agent made for the session.
8. The Record keeps only the opening request: accepted ("each later word of theirs on the work as written"; "as made" cut).
9. Plans and docs never reviewed: accepted. plumb-plan gains step 5 (send the plan to the reviewer), plumb-auto step 2 points at it, and the charter's every-diff sentence (round 30 finding 2) covers docs.

## Round 30

1. The commit author credits an AI: accepted. plumb-ship commits under the identity of the person answerable for the work and asks where the configured one names a tool; check-commit.sh notes such an author (a test fails on the old script); ADR 25 (proposed) supersedes ADR 9's identity sentence, and ADR 9 points at it; plumb/README says so. This branch's commits carry the host's configured identity, so it reaches main only by a squash merge authored by the repository owner's account, which the merge step checks.
2. Review reaches only build, debug and refactor: accepted (the charter's every-diff sentence, paid for by moving rule 9's look-alike example to plumb-refactor and cutting "(a summary is not it)" and Other artifacts' standard-headings parenthesis); plumb/README's agent table says every diff and plan.
3. A yes over unshown pull request text: accepted, reversing round 27 finding 2's adaptation. The description is written to its file before the yes, which shows it whole and names by label only a part repeated word for word.
4. Review files' names and Codex's read-only `.git`: accepted (the claims name; a patch-based review where git's directory can't be written; README rows widened).
5. The compaction note on a detached HEAD: accepted; the note points at `.git/plumb/` on any branch, with a test that fails on the old script.
6. check-reply.sh's own label list: accepted. The list now holds every label of the charter's, and a test holds the two equal (it fails on the old script).
7. Checks run three times: accepted (a run counts for a commit by its tree id, the reviewer's run included).
8. Stale READMEs: accepted (Decided's definition, the none rule, the agents-off consequence, the reviewer's reach). Extending check_refs to README format paragraphs is covered by the part check added in round 26, which already reads plumb/README.

## Runs

- V1: `python3 plumb/evals/_fast/run.py --static-only` → exit 0, 19 of 19 checks ok. The charter measures 17,985 characters.
- V2: the hook tests against the hooks at 8660529 → test_check_commit.py 1 failure (`test_flags_an_author_that_names_a_tool`), test_session_start.py 1 failure (the compaction test's detached-HEAD assertions), test_check_reply.py 1 failure (`test_judges_every_label_the_charter_lists`).
- V3: `routing.expected` over every probe → no probe forbids a skill its routed skill loads before the first step (debug expects charter, debug, test; review expects charter, review, test).
- V4: `gate.stratified_p([(0, 6, 6, 6)])` → 0.0011; `[(5, 6, 6, 6)]` → 0.5.
- V5: `python3 plumb/evals/_samples/measure.py docs/reviews/2026-12-03/round-25-samples/*/*.md` → per-sample lines and per-case k of n; both explanation samples fail labels-as-bullets, as round 25 counted by hand.
