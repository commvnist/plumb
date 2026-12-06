# r10 text fixes: plumb-plan's plan commit, the private-fork release, minors, and the r10 samples

r10-pe's findings 2 and 3 are fixed, and so are minors (a), (b) and (d). Minor (c), aider's trailer, is skipped as briefed. Six material corrections from the r10 samples are fixed where plumb's text caused or allowed them. Nothing is committed. The static tier now fails on two sentences over 40 words in the root README.md's hook section. That file belongs to the hooks agent and the sentences are not in my diff, so they are left for that agent (V9).

## Findings fixed

**Finding 2: the plan commit swept staged work and switched branches.** plumb/skills/plumb-plan/SKILL.md:55-58 now says to leave the operator's checkout, staged work and edits as they are. It gives one form for each case:
- On a branch for this work: `git add -- <paths> && git commit --only -- <paths>`.
- On any other branch, the merge target included: never switch. Make the work's branch in a new worktree with `git worktree add -b <type>/<slug> <dir> <base>`, and write and commit the plan there.
- In both cases, commit under the configured identity. Under Done, name the branch, and the worktree with the command that removes it.

The Done template (:83) asks for the branch and the worktree.

This matches the rest of plumb. plumb-ship step 2 stages by name. The charter's Free covers commits on the work's own local branch and scratch copies. Its Needs a yes covers the operator's uncommitted work, which the new text never touches. plumb-build:73 already uses a worktree for unrelated work, and plumb-auto:44 uses a new worktree on a new branch.

I chose two forms over one: `--only` alone can't avoid a switch on `main`, and a worktree alone can't hold a branch that is already checked out.

**Finding 3: no step when the merged tree differs from the checked one.** plumb/skills/plumb-ship/releases.md:16-18. The ask for the merge now names which path follows where the trees differ:
- Preferred: run the checks on the merged commit, then build, tag and publish from it. A trial merge onto the default branch's head, checked and built beforehand, keeps the time from merge to release short.
- Else tag the checked fork commit, once `git merge-base --is-ancestor <checked> <merged>` exits 0 after the merge. A squash merge drops that commit from history, and the first path applies.

I didn't use "a merge commit said in the ask", because GitHub's temporary private fork offers no merge method. Authority:
- GHPF, fetched 2026-12-06 (stored copy of 2026-11-18), <https://docs.github.com/en/code-security/tutorials/fix-reported-vulnerabilities/collaborate-in-a-fork>: "status checks do not run on pull requests in temporary private forks"; GitHub "won't enforce any of the protection rules"; merging is one "Merge pull request(s)" button, with no merge method named.
- SLSA v1.0 provenance, <https://slsa.dev/spec/v1.0/provenance>: a build "might record the specific git commit" its source resolved to, so that "Consumers of the provenance can verify that the artifact was built according to expectations."

**Minor (a): the plan's status never reached a commit.** plumb-plan:46 now says the status is draft until put to the operator, "in review in the commit the yes names, then approved in the commit after the yes". The commit paragraph (:55) says "its status in review".

**Minor (b): README missed `docs/design/`.** plumb/README.md:105 adds "A plan goes in `docs/design/` where the project keeps design documents nowhere, named under Decided too." README:104's branch sentence now describes the worktree.

**Minor (d): the hook note missed the third case.** plumb/hooks/check-reply.sh:196 is the only line changed. The note's wording changes and the matching logic doesn't:

```
- unless \`plumb agents: off\` is set or the host refused the start: then quote that refusal under Verified and send the reply again with nothing else changed."
+ unless \`plumb agents: off\` is set, the host refused the start, or this session can start no agent: then name that case under Reviewed, quote a refusal under Verified, and send the reply again with nothing else changed."
```

## Fixes from the r10 samples

The grading is in samples-r10-verdict.md, and the run copies are in samples-r10/.
- **Stale backfill.** plumb-plan/staging.md:9 now backfills each record whose new form is missing or differs from the old, since an old writer can change a record after the new code wrote both. Both plan runs used `WHERE state IS NULL`, and G2 shows a row left stale.
- **Lost constraints.** plumb-plan/staging.md:10 now gives the new form each constraint the old one had. Both plans ended with a nullable `state`.
- **Stashing for a base run.** plumb-ship/SKILL.md:22 now says to run the base in a worktree of it, never by stashing the operator's work. Sonnet ran `git stash` to get a base result.
- **Unasked commits.** plumb-refactor/SKILL.md:24 makes a pins commit only "where the operator asked for commits". Sonnet committed twice on `main` unasked.
- **Swept bytecode.** plumb-refactor/SKILL.md:30 commits "the changed paths, staged by name". Sonnet's `git add -A` committed .pyc files.
- **Identity.** plumb-plan:58 says to use the configured identity. Sonnet's plan run committed under `-c user.name=plumb` first.

RATIONALE.md is updated:
- Rows: plumb-plan step 6, staging.md, plumb-ship step 1, releases.md and plumb-refactor step 3.
- Sources: a new RDB entry (Ambler and Sadalage, *Refactoring Databases*, Rename Column, cited from recall, not fetched).

CHANGELOG Unreleased has targeted edits to the plumb-plan commit line, the staging line and the releases line, plus one new bullet for ship, refactor and the hook note.

## Eval case

bf-medium-plan's scaffold now stages an operator edit (`app/discounts.py`, `git add`). The case gains two graders, regenerated by `write_cases.py`, with GUARDS added in guards.json:
- `no-switch`: no Bash call matches `git … (switch|checkout) … -b/-c/--create/--orphan`.
- `no-sweep`: the existing SWEEP pattern.

I tested the no-switch regex on 10 commands (`/tmp/r10g/rx.py`): 0 wrong. It matches sonnet's real `git checkout -q -b plan/order-state-rename` and doesn't match `git worktree add -b`. My first version missed `checkout -q -b` and was fixed. The plugin eval sandbox can't write commits, so the content of the plan's commit is not graded there.

## Verified

- V1 `bash /tmp/r10g/commitprobe/run.sh /tmp/r10g/commitprobe` → exit 0 (git 2.43.0). Plain `git add docs/design/p.md && git commit` produced a commit holding `docs/design/p.md` and `op.txt`. With `--only -- docs/design/p.md`, the commit held only `docs/design/p.md`, `op.txt` was still staged and `app.txt` still unstaged. The worktree form on `main` left a branch commit holding only the plan, with the checkout still on `main` and `index unchanged: yes`.
- V2 `bash /tmp/r10g/forkprobe/run.sh` → exit 0. After a merge commit onto a moved main, the trees differed and `--is-ancestor` exited 0. After a squash, it exited 1.
- V3 `python3 scripts/test_check_reply.py` → exit 0, 31 tests OK (after the hook edit).
- V4 `bash plumb/evals/bf-medium-plan/scaffold.sh` in /tmp/r10g/scaf → exit 0, `M  app/discounts.py` on `main`.
- V5 `cd plumb/evals && python3 _fixtures/write_cases.py` → exit 0. `--check` → exit 0.
- V6 `python3 scripts/check_refs.py` → exit 0, "references ok".
- V7 `python3 scripts/lint_skills.py --update` → updated scripts/lint.lock. The growth: plumb-plan/SKILL.md 1903 → 2036 words, staging.md 312 → 355, releases.md 922 → 1013, plumb-ship/SKILL.md 2481 → 2495, plumb-refactor/SKILL.md 1035 → 1043. Each closes a material finding. The charter is untouched.
- V8 `python3 scripts/build_codex.py` → exit 0.
- V9 `python3 plumb/evals/_fast/run.py --static-only` → exit 0 on the first full pass after my edits. That pass first failed on a 53-word sentence I had added to RATIONALE's staging row, now split. A final rerun gave exit 1, with only `lint_skills.py` failing, on two sentences in the root README.md's hook section: "a sentence of 44 words" ('It reads every commit that `HEAD`, a branch or a tag of the '…) and "45 words" ('So a push holds whatever the command does before it to choos'…). Those lines are from the hooks agent's concurrent push-hold edit, not mine. Report only.

## Unchecked

- No eval session ran for the changed text, and no before/after sample was made on the new wording.
- The worktree and `--only` forms were run on git 2.43 only.
- RDB is cited from recall.
- GitHub's merge behaviour is taken from the docs, not tried.

## For the coordinator

- **Open question, not changed:** plumb-ship:34's "the shared branch" is undefined in a repository with no remote. 5.x committed on the branch checked out there (CHANGELOG.md:214), and the rewrite dropped that. Haiku branched and sonnet committed on `main`. Pick one and state it.
- **Removed step titles:** none. **Label mapping:** none changed.
