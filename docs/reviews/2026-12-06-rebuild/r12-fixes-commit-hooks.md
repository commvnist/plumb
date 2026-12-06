# r12 fixes: commit rule, worktree location, push hold (r12-pe 1 to 5, m1 to m5; r12-writer 1)

All five material findings and the five minors are fixed in the working tree of /home/user/plumb (branch claude/project-thread-ob4j5l, base f851af7). Nothing is committed or pushed. `python3 plumb/evals/_fast/run.py --static-only` exits 0 on the tree as it stands, which includes the docs agent's concurrent edits. The 15 affected hook mutants and B0 run clean (15 of 15 killed).

The worktree folder is `plumb_worktrees`, not the brief's `plumb-worktrees`. lint_skills.py reads every `plumb-<word>` as a skill name and fails on any that isn't one (`skills/plumb-ship/SKILL.md:28: names plumb-worktrees, which is no skill or agent`). The underscore follows the precedent of the old `plumb_records/` folder.

Before-runs use a copy of f851af7 at /tmp/r12c/head (`git archive HEAD | tar -x -C /tmp/r12c/head`), with the new test files copied in as `scripts/test_*_new.py`. Scratch scripts and outputs are in /tmp/r12c.

## 1. Worktrees out of the records folder (r12-pe 1, m1; r12-writer 1)

- **Change:**
  - plumb/skills/plumb-ship/SKILL.md:28 now reads `git worktree add -b <branch> "$(git rev-parse --path-format=absolute --git-common-dir)/plumb_worktrees/<slug>" <base>`. The path is absolute (m1) and sits beside `plumb/`, not inside it.
  - No hook code changed for this finding:
    - session-start.sh walks only `$g/plumb`.
    - charter-gate.sh kind()'s `*/.git/plumb/*` doesn't match `/.git/plumb_worktrees/`.
    - record.md:57's `rm -r "$(git rev-parse --git-common-dir)/plumb"` now removes only records.
  - plumb/README.md:104 and the CHANGELOG bullet at plumb/CHANGELOG.md:56 name `.git/plumb_worktrees/`.
- **Tests:**
  - scripts/test_session_start.py `test_lists_only_records_beside_the_works_own_worktree` runs the worktree command it reads from plumb-ship SKILL.md. It runs from a subfolder, under umask 022 and 002, with six files in the worktree newer than the record. It asserts four things:
    - only the record is listed;
    - nothing is reported as "read no record";
    - record.md's `rm -r` command, also read from the file, leaves the worktree registered and not `prunable`.
  - scripts/test_charter_gate.py, in `test_holds_an_edit_to_a_path_of_one_kind_until_the_file_that_governs_it_is_loaded`, asserts that an Edit in the worktree gets exactly the decision the same Edit in the checkout gets. The worktree path comes from the skill (helper `worktree()`). The cases are package.json, a migration, app/models.py and plumb/skills/x.md, each under three transcripts.
- **Runs:**
  - `python3 scripts/test_session_start.py` → Ran 15 tests, OK.
  - Before: `cd /tmp/r12c/head && python3 scripts/test_session_start_new.py SessionStart.test_lists_only_records_beside_the_works_own_worktree` → FAILED (failures=2, umask 022 and 002). The record line is missing from the output.
  - Before: `cd /tmp/r12c/head && python3 scripts/test_charter_gate_new.py CharterGate.test_holds_an_edit_to_a_path_of_one_kind_until_the_file_that_governs_it_is_loaded` → 13 FAIL subtests, e.g. "the charter's record.md isn't loaded" != "plumb-build's dependencies.md isn't loaded". After: OK.
- **Old → new:**
  - Session start listed worktree files as records, and under umask 002 hid every record. It now lists only records.
  - Each worktree edit was gated as a record edit, which let package.json and migrations through. It is now gated as the same edit in the checkout is.
  - The `rm -r` deleted worktrees. It now leaves them alone.
  - The path is absolute from any folder.
- **Limit (not fixed):** an edit in a submodule's worktree to a source folder named `plumb/` still matches kind()'s `*/.git/modules/*/plumb/*` and is gated for record.md. That takes a submodule worked in by plumb whose own source has a `plumb/` folder. I tried a one-line rewrite in kind() and dropped it as not worth the extra case.

## 2. plumb-ship step 2's commit rule (r12-pe 2, 3)

- **Change, in plumb/skills/plumb-ship/SKILL.md:**
  - :26: "Commit only this change's paths, on the work's branch: `git add -- <paths>` … `git commit --only -- <paths>`." The guarded phrases are kept.
  - :27 is the hunk path. It is taken only while `git diff --cached --quiet` exits 0. Then `git diff -- <path>` is cut to this change's hunks, staged by `git apply --cached <patch>`, and committed with plain `git commit`. With anything staged, it asks under Waiting on. This replaces the `--name-only` guard.
  - :28: where the checkout isn't on the work's branch and the work will commit (a plan, commits asked for, several diffs), the work is done from its first edit in a new worktree on its branch.
  - :29: work already done in such a checkout goes there by its own hunks alone. New files are included through `git diff --no-index --binary /dev/null <file>`. The patch is applied by `git -C <worktree> apply --3way <patch>`, and the work commits and goes on there. Under Done, it names the copy left in the checkout and its removal (`git apply -R <patch>`), run only on a yes.
  - The cumulative `git diff HEAD | apply` carry is gone.
- **Pointers:**
  - plumb-plan/SKILL.md:55 adds "written from the start in the worktree step 2 makes where it makes one".
  - plumb-auto:44, plumb-build:71 and :73, and plumb-refactor:24 and :30 already point to "plumb-ship's step 2", which is consistent with the new text, so they are unchanged.
- **Runs:** `sh /tmp/r12c/ship.sh > /tmp/r12c/ship.out 2>&1; echo "exit=$?"` → exit=0. Each scenario uses a bare origin and a clone.
  - **S1, operator edits in the same file, checkout on the work's branch.** "nothing staged: exit=0", "apply --cached exit=0", "commit exit=0". The commit holds only `-28 / +28-agent`, and the checkout keeps ` M a.py` with `+2-operator`.
  - **S1b, operator staged a hunk in that file.** The old guard's name list is `a.py`, so it passed, and /tmp/pe12/D shows the operator's hunk committed. The new guard prints "nothing staged: exit=1", so the agent asks.
  - **S2, checkout on main, commits expected, two commits.**
    - The worktree path made from a subfolder is `/tmp/r12c/runs/s2/c/.git/plumb_worktrees/feat-z`, which is absolute.
    - "first commit exit=0" and "second commit exit=0" (`feat: two`, `feat: one`).
    - The checkout is still on `main` with only ` M o.py`.
    - The operator's next pull gives "exit=0", and `worktree remove exit=0`.
  - **S3, work already done in a checkout on another feature branch (`op/work`, one commit ahead), operator edit on line 2.**
    - Before: the old carry gives "error: patch failed: a.py:25 … old carry exit=1".
    - After: `apply --3way exit=0` and "commit exit=0". The commit holds `a.py | 2 +-` and `c.py | 1 +`, `+28-agent` only.
    - The copy in the checkout is ` M a.py`, `?? c.py`. `apply -R exit=0` leaves only the operator's `+2-operator`.
    - A second commit in the worktree gives exit=0.
  - **S4, the operator's next pull.** After the carried branch merges, `git pull` gives "Your local changes … would be overwritten by merge … untracked working tree files would be overwritten … Aborting". After the named `git apply -R`, it gives "pull after the removal exit=0" (merge commit).
- **Old → new:**
  - The operator's hunks were carried into the commit. Now only the change's own hunks are.
  - The second carry failed. The worktree now exists from the first edit, and a carry happens once.
  - A carry onto a different base failed. `--3way` now merges it.
  - The copy left in the checkout blocked the pull, unnamed. It is now named under Done with its removal.
  - A hunk the operator staged was committed. The agent now asks.

## 3. Charter Free list (r12-pe 4)

- **Change:** plumb/skills/plumb/SKILL.md:20 now ends "commits on the work's own local branch, and its own worktree and record, each named under Done."
- **Equal cut:**
  - :42 drops the example "(a token or keyed hash)".
  - :44 drops `, "everything else as before"` from the list of all-case claims. plumb-test/approaches.md:9 still gives that example.
  - "at 95% confidence" (added by r1-pe m1) and the opening's "Where these pull apart" (quoted in plumb/README.md:7 and ADR 0030) were left alone.
- **Run:** a token estimate with lint_skills' own rate → 4940.8, against 4944.9 at f851af7. The cap is 4950.
- **Not mine, for the docs agent:** the RATIONALE.md What-needs-a-yes row may want the worktree's failure and alternative, as r12-pe 4 suggests (a sibling directory, which is outside the repository).

## 4. Push hold false holds (r12-pe 5, m4)

- **Change, in plumb/hooks/charter-gate.sh:392-437:**
  - **Shallow commits count as sent.** :416 reads `git rev-parse --git-path shallow` in each repository scanned. Each listed hash goes to git log as `^<hash>` on `--stdin`, placed before `--not`, so it is negative whatever the git version's `--not` handling of stdin.
    - Correctness: a shallow-file commit has no parents locally, so `^hash` excludes that commit alone. A local commit made on top of it is still read; the test asserts this.
  - **HEAD and named refs are read first.** :392-394 take the command's words, strip `+` and `:dst`, and keep only plain, non-option words, plus `--all`, `--branches` and `--tags`; `--mirror` maps to `--all`. :417 resolves HEAD and those words to commit hashes with one `git cat-file --batch-check`, so a file named like a branch can't make git log ambiguous.
  - **A bounded `logs()` runs twice:**
    - first on HEAD and the named refs, holding as unread past 32 MB or on a git log failure;
    - then on `--all` minus those, up to 32 MB more, stopping without a hold.
  - **Fetched notes (m4):** a notes ref can't be told apart from local notes without a remote-tracking copy, so this is documented rather than excluded. Since notes are "other refs", their size no longer holds.
- **Docs:**
  - README.md:141 now covers shallow, first-read refs, the second bound with no hold, stale branches and fetched notes.
  - README.md:147 now covers the unread hold only for HEAD or named refs.
  - A new "can't see" bullet at README.md:154 covers commits on unnamed refs past the bound or unreadable that a configured push sends (`remote.<name>.push`, `push.default=matching`, `push.followTags`).
  - The CHANGELOG Security bullet is at plumb/CHANGELOG.md:69.
- **Tests (scripts/test_charter_gate.py):**
  - `test_counts_a_shallow_submodules_pinned_commit_as_sent` is push2.py's scenario as a test. It asserts that the push passes, and that a credential committed on top of the pinned commit is held as `conf.py:1`, never `fixture.py`.
  - `test_holds_as_unread_only_past_the_bound_on_head_or_a_ref_the_command_names` uses a stale branch with 34 MB of diff:
    - These pass: `git push origin main`, `git push`, `git push origin main:refs/heads/oldish`.
    - These hold "past the newest 32 MB": `git push origin old`, `+old:main`, `--all`, `--mirror`, `git -C . push origin 'old'`, and `git push` with HEAD on the stale branch.
  - The partial-clone test is updated:
    - HEAD's credential is now found past an unreadable tag (`k.py:1`).
    - `git push origin v2`, which names the unreadable tag, holds as "commits git log could not read".
    - `git push origin main` passes.
    - `git push backup v2` with the remote offline still holds.
- **Runs:**
  - `python3 scripts/test_charter_gate.py` → Ran 42 tests, OK.
  - Before, the three tests on f851af7's hook (`cd /tmp/r12c/head && python3 scripts/test_charter_gate_new.py CharterGate.test_counts_a_shallow_submodules_pinned_commit_as_sent CharterGate.test_holds_as_unread_only_past_the_bound_on_head_or_a_ref_the_command_names CharterGate.test_holds_once_where_a_partial_clone_lacks_what_it_reads_and_fetches_nothing`) → FAILED (failures=5). The shallow case gives "…a credential, at 84cc87c fixture.py:1". The stale case gives "(4219962342) … commits past the newest 32 MB" for `git push origin main`, `git push` and `main:refs/heads/oldish`.
  - The PE's probes, before and after:

    | Probe | f851af7 (`python3 -I /tmp/r12c/py/push2_head.py`, `push_head.py`) | Now (`python3 -I /tmp/pe12/py/push2.py`, `push.py`) |
    |---|---|---|
    | push2, shallow submodule, ordinary push | held: "…credential, at f797e91 tests/fixture.py:1" | `None` |
    | push, stale branches, 35102272 bytes of diff, `git push origin main` | held (4219962342) | `None` (1.8 s) |
    | push, next push command | held (1814900274) | `None` |

- **Old → new:**
  - A shallow submodule held every push. It now holds none, and still reads local commits on top of the pinned commit.
  - Stale branches or fetched notes past 32 MB held every push as unread. Now only HEAD's history, or a ref the command names (or `--all`, `--mirror`, `--branches`, `--tags`), past 32 MB or unreadable holds.
  - Other refs past the second 32 MB, or unreadable, go unread without a hold. This is documented as a can't-see.

## 5. Minors

- **m3:** plumb/skills/plumb-ship/releases.md:18 now reads `git describe --tags --abbrev=0 --match '<the line's tag pattern>' <merged>` names the line's latest release. Run in /tmp/r12c/desc, where v1.2.0 is followed by a nightly tag: "before: nightly-2026-12-06", "after: v1.2.0" (`--match 'v[0-9]*'`).
- **m5:** plumb-ship/SKILL.md:23 now reads "Install there, and in the work's own worktree (step 2) before a run there counts, by the project's command, and copy in the untracked configuration the run needs, first."
- **m2:**
  - README.md:47 now reads "the work's worktree and commits, under `.git`".
  - README.md:217 now reads "the work's own worktree and commits under `.git`", replacing "plumb-auto's".
- **m1:** absolute path, see 1.
- **m4:** see 4.

## 6. Mutants

- scripts/mutate_hooks.py: G51, G53 and G57 are re-pointed at the new lines. G58 to G68 are added:
  - G58: shallow;
  - G59: the bound's `exit`;
  - G60: the first scan's hold;
  - G61 and G62: flag words;
  - G63 and G64: `+` and `:dst`;
  - G65 and G66: named words and HEAD;
  - G67: the hash filter;
  - G68: the option filter.
- A first G59 (`if (why != "")` → `if (1)` on overflow) survived. It is equivalent, because an empty reason never makes `unread` non-empty, so it was replaced by the `exit` mutant.
- **Run:** `python3 scripts/mutate_hooks.py --only G51,G53,G55,G57,G58,G59,G60,G61,G62,G63,G64,G65,G66,G67,G68,B0` → "15 of 15 killed; 0 survived …; B0 control: passed every suite", exit=0.

## End checks

- `python3 plumb/evals/_fast/run.py --static-only` → exit=0. All 24 checks print `ok`: lint_skills, check_refs, `write_cases.py --check`, `build_codex.py --check` and every scripts/test_*.py. The PR changelog check didn't run, since no `--pr-title` was given.
- `python3 scripts/lint_skills.py --update` was run, earned by releases.md (+6 words) and plumb-ship/plan (+97/+16 words). The lock also pins the docs agent's concurrent word changes present at that moment (plumb-ship step 5's new sentence, and charter −2).
- `python3 plumb/evals/_fast/run.py --dry-run` → "the selection covers 100% of the suite: run every case". No eval was run (ADR 21's before/after samples on Haiku 5.5 and Sonnet 5.5 are owed for the skill-text changes in 2, 3 and 5).

## Unchecked

- BWK awk: the new awk lines were run under mawk only, since this machine's `nawk` is mawk. The word split uses `tr` to avoid `\047` in a regex.
- macOS bash 3.2 and BSD sed/tr were not run. tr's 11-character sets are given in full rather than relying on padding.
- git versions other than 2.43.0. `--path-format=absolute` needs git 2.31 or later.
- How agents follow the new step 2 on Haiku or Sonnet. No eval ran.

## Files

My changes are in:
- plumb/skills/plumb-ship/SKILL.md:23, :26-:29
- plumb/skills/plumb-ship/releases.md:18
- plumb/skills/plumb/SKILL.md:20, :42, :44
- plumb/skills/plumb-plan/SKILL.md:55
- plumb/hooks/charter-gate.sh:363-372, :390-437
- scripts/test_charter_gate.py
- scripts/test_session_start.py
- scripts/mutate_hooks.py
- scripts/lint.lock
- README.md:47, :141, :147, :154, :217
- plumb/README.md:104
- plumb/CHANGELOG.md:56, :69

plumb/hooks/check-commit.sh and scripts/test_check_commit.py show edits that are not mine (the docs agent's label list).
