# r5 fixes: skill text (2026-12-06)

Every finding assigned to the skill text is fixed in the working tree at /home/user/plumb, which is uncommitted. `--static-only` exits 0. The model-run eval tier was not run, so ADR 21's before and after samples are still owed. The changes touch 12 files plus `scripts/lint.lock`, which was rewritten by `lint_skills.py --update`. The charter, the hooks, `review-state.sh` and `scripts/test_*.py` were not edited.

## Findings

**1. The debug lock test (r5-test-writer 1).** plumb/skills/plumb-debug/SKILL.md:50-54.
- Before: "5. **Lock it** with a test written to plumb-test that forces the cause and fails before the fix on every run. … - Where nothing can force it, the test repeats the scenario inside itself k times, k ≥ ln(0.001)/ln(1−p) for step 1's rate p, so it fails before the fix on at least 999 runs in 1,000. Give p, k and the test's run time under Verified. - The test never itself passes and fails on the same code; one that would is no lock."
- After: "5. **Lock it** with a test written to plumb-test that forces the cause and fails before the fix on every run. It passes on every run after the fix. … - Where nothing can force it, the test repeats the scenario inside itself k times, with k ≥ ln(0.001)/ln(1−p) for the failure's rate p. It then still passes on the code before the fix on at most 1 run in 1,000. - Reset between the test's repeats all state a process keeps (caches, the hash seed, globals). Where that can't be done, measure p over repeats made inside one process, as the test makes them. The bound holds only under one of the two. - Give under Verified p and how it was measured, k, the miss rate (1−p)^k on the code before the fix, and the test's run time. - A test that can fail on the fixed code is no lock."
- The words "forces the cause and fails before the fix on every run" were kept on purpose. `_built/guards.json` guards that phrase, and `test_fast_select.py` pins it in commit 47181db. Rewording it failed `test_addition_next_to_a_larger_cut_is_still_owed`, which is not my file to change.

**2. Independent repeats and Fisher's test (r5-test-writer 4).**
- plumb-debug/SKILL.md:27 (new): "Start each repeat from fresh state: a new process, with no cache, file or random seed carried over from the last one. The counts in steps 2, 5 and 7 hold only for repeats that fail independently."
- :34. Before: "judge each commit by repeated runs against a margin". After: "judge each commit by runs repeated as step 1's are, against a margin".
- :64. Before: "and Fisher's exact test separates the old and new counts." After: "both counts come from runs repeated as step 1's are, and a one-sided Fisher's exact test on them gives a p-value below 0.05." The text says "p-value" because p already names the failure rate.
- Caveat: measuring p inside one process captures the rate once state has warmed. It does not capture correlation between repeats, so resetting state is the stronger of the two options. The text lists reset first for that reason.

**3. The Should fix line in templates (r5-test-writer 2).** Each line added below matches the line the coordinator is adding to the charter, placed after Unchecked and before Waiting on:
- plumb-docs/SKILL.md:58, plumb-operate/SKILL.md:87, plumb-plan/SKILL.md:84 and plumb-test/SKILL.md:84 each gain `- **Should fix:** <n>. <title>: <each reviewer finding left unfixed, and why> (or none)`.
- plumb-debug/SKILL.md:99, in the example, gains `- **Should fix:** none` after Reviewed. The template's `(or none)` means the example must show the line.
- These templates already carry the line or inherit it:
  - plumb-build lists it (:81).
  - plumb-refactor says "Fill these lines of the charter's report".
  - plumb-auto says "The charter's report, with these lines as given here".
  - plumb-ship says "Add the charter's other lines".
  - plumb-review and plumb-audit already have their own Should fix line.
  - plumb-explain and plumb-jira send no change for review, so neither gets the line.
- plumb-build/review.md:3. Before: "plumb-debug, plumb-refactor and plumb-plan send theirs by it too." After: "every plumb skill that sends work for review sends it by this file." The old list left out docs, operate, test and auto.
- Every template's labels now run in the charter's order.

**4. The audit's run count (r5-test-writer 3).** plumb-audit/SKILL.md:32.
- Before: "the count named under Decided". After: "the runs and their count under Verified".
- Why Verified and not a new Decided line: the count is what bounds a claim of absence ("no order dependence found"). Charter rule 12 puts a claim of absence with its search, and the search is these runs. The audit's other choices (scope, data held, security level) already go under Assumed. No choice remained that needed a Decided line.

**5. Fixup folding on old Git (r5-pe P2).** plumb-ship/SKILL.md:37.
- Before: "(`git commit --fixup`, then `git rebase --autosquash`), so no commit narrates the review."
- After: "(`git commit --fixup`, then `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash <base>`), so no commit narrates the review. Without `-i`, Git before 2.44 folds nothing and still exits 0. Show under Verified that `git log --format=%s <base>..` lists no `fixup!` subject."
- Run on git version 2.43.0, in a scratch repository at /tmp/fx (a base commit, `feat: add b`, then `git commit --fixup=HEAD`):
  ```
  --- plain autosquash:
  exit=0
  Successfully rebased and updated refs/heads/main.
  fixup! feat: add b
  feat: add b
  --- with -i and no-op editor:
  exit=0
  Rebasing (2/2)Successfully rebased and updated refs/heads/main.
  exit=0
  feat: add b
  ```
- No hook blocks `rebase -i`: a grep of plumb/hooks/*.sh shows only comments.

**6. plumb-auto's comment on the pull request (r5-pe P4).** plumb-auto/SKILL.md:54.
- Before: "Where the checkout ends with the session (a host's container), so does the record. If the request covers a push, keep the plan and step states in one comment on the task's pull request. Otherwise the report holds them whole."
- After: "Where the checkout ends with the session (a host's container), the record ends with it, and the report holds the plan and step states whole. Where the request names opening a pull request, its description holds them too."
- The record already holds them, as :53 says.

**7. Minor findings.**
- plumb-refactor/SKILL.md:21. Before: "bugs included and marked as "Tests ahead of a change" in plumb-test's [data.md] says." After: "bugs included. Mark each pinned bug as plumb-test's [data.md](../plumb-test/data.md) says under "Tests ahead of a change"."
- plumb-test/SKILL.md:49. Before: "Scale the proof charter rule 15 asks for to what the test is said to cover, as Proof below says." After: "Prove the test against each property it is said to cover, as Proof below says."
- plumb-build/review.md:45. Before: "… with both sides' evidence. So does a Blocking finding raised in round 3 or later against code an earlier fix added." After: the second sentence is deleted.
  - :46 ("Round 3 is the last. Every finding still standing after it goes under Waiting on") already covers any finding raised in round 3.
  - That sentence dates from before the round cap existed (see `git show origin/main:plumb/skills/plumb-build/SKILL.md`, line 47).

**8. RATIONALE and CHANGELOG.**
- No sentence in RATIONALE was made false by these changes. Three rows gain an authority:
  - plumb-debug 5 (:183): "a repeated test whose miss rate is far above its bound because its repeats share state"; the binomial bound holds only for independent repeats.
  - plumb-debug 7 (:185): "rarer than before" claimed on noise; one-sided Fisher's exact test.
  - plumb-ship 5 (:237): Git 2.44 release notes and charter rule 13.
- CHANGELOG `## Unreleased`:
  - :26 dropped its stale clause on the lock ("fails at the reproduction's rate over N runs").
  - :33 (audit) adds "the runs and their count under Verified".
  - :34 (debug) replaces "so the test never flakes" with the fixed-outcome lock and its reported miss rate, fresh-state repeats, and the one-sided Fisher test.
  - New lines :41-43 cover the plumb-ship fold, the plumb-auto pull request comment, and the Should fix lines in the templates.

## Runs (from /home/user/plumb)
- `python3 scripts/check_refs.py` → exit=0, "references ok". On the first try it failed: `_built/flaky-commit` guards 'forces the cause and fails before the fix on every run'. I restored that phrase and did not move the guard; guards.json is unchanged.
- `python3 scripts/lint_skills.py` → exit=1 before the lock update. The word counts of 11 skill loads had changed, and the new Should fix line repeats across docs, operate, plan and test.
- `python3 scripts/lint_skills.py --update` → "updated scripts/lint.lock". A rerun gave exit=0: "skills ok (1485 words loaded in every session)".
- `python3 plumb/evals/_fast/run.py --static-only` → exit=0 with all 22 checks ok.
  - The first try failed `test_fast_select.py` (see item 1). After the fix it passed.
- `python3 plumb/evals/_fast/run.py --dry-run` → exit=0: "the selection covers 100% of the suite" for the branch against its pinned main. No model run was made.

## Open
- Once the charter gains its Should fix line, the repeat spans change. `lint_skills.py --update` must then run again.
- The fast eval tier (Haiku 5.5 and Sonnet 5.5) has not run on these changes.
