# r11 fixes, skill text (findings 1, 3, 4, 5, 6 and the minors), on HEAD fabec54, uncommitted

The five text findings are fixed. The static tier exits 0 with every check ok, test_charter_gate included, once the other agent's hook edits had settled. Nothing is committed. Scratch runs are in /tmp/r11fix.

## Finding 1: README.md:145, merge and pull clauses

- Before: "`commit`, `merge` (not `--ff-only`), `cherry-pick`, `revert`, `am`, or a `pull` that may merge (one without `--ff-only` or `--rebase`, whatever your `pull.rebase` setting);"
- After (README.md:145): "`commit`, `cherry-pick`, `revert` or `am`;". This now matches README.md:135, CHANGELOG ("a merge or pull adds no line its parents lack") and the hook's `writes()`.

## Finding 3: plumb-plan/staging.md:8-10, backfill

- Before:
  - Step 1: "Add the new form and write both."
  - Step 2: "Backfill each record whose new form is missing or differs from the old … Repeat until a read shows none."
  - Step 3: "Move reads … only once every writer writes it and the backfill is done."
- After:
  - staging.md:8: "Add the new form. Keep both forms in step while old code still writes: a trigger in the store fills the form a write left alone from the one it changed, else every new writer writes both."
  - staging.md:9: "Backfill each record whose new form is missing, or whose stored old form differs from the old form derived from its new one: an old writer changed it since. Never select by deriving the new form from the old, where that mapping loses information (a split name, a time zone, precision): it rewrites records the new code wrote right."
  - staging.md:10: "Move reads to the new form once a read after the final backfill pass shows none left. Start that pass only after a read shows the last old writer has stopped (the versions deployed, the store's connected clients)."
- Authority: Ambler and Sadalage, *Refactoring Databases*, Rename Column and Split Column (a synchronisation trigger, or both forms written, during the transition). RATIONALE.md:226's row now names this, and the two failure modes.
- Run: `python3 -I /tmp/r11fix/stage2.py > /tmp/r11fix/stage2.txt 2>&1; echo "exit=$?"` → exit=0. The script is adapted from /tmp/r11pe/stage.py (SQLite; `full_name` split into `given`/`family`).
  - `A. old rule (new differs from old->new) selects: [1, 2]`. Row 2 is right as the new code wrote it, but the old rule rewrites it.
  - `B. new rule (stored old != old derived from new) selects: [1]`. After the pass, row 2 is still `('Mary Ann Evans', 'Mary Ann', 'Evans')`.
  - `C. old writer changed row 1 after the pass; a pass started now selects: [1]`, then `(1, 'Ada King', 'Ada', 'King')`.
  - `D. rows stale again after another old write: [1]`. A pass run while an old writer still runs is never final, so the final pass waits for the last old writer to stop.
  - `E. with trigger, stale rows after an old write: []`. Both rows stay in step.

## Findings 4 and 6: staged-work safety stated once, in plumb-ship step 2

- Before:
  - plumb-ship:24 said "Stage files by name, or only this change's hunks".
  - plumb-ship:34 said "A repository with no remote has no shared branch: commit on the branch checked out".
  - plumb-plan:55-58 had its own `--only` and worktree bullets, with no location given and no exception for a repository without a remote.
  - plumb-refactor:24/:30 said "staged by name".
  - plumb-build:73 said `git worktree add` with no location.
  - plumb/README.md:104 promised a worktree and untouched staged work for every commit.
- After:
  - plumb-ship/SKILL.md:25-31, step 2, "**Commit only this change,** leaving the operator's checkout and staged work as they are":
    - Commit only this change's paths: `git add -- <paths>` for new files, then `git commit --only -- <paths>`. Anything else staged stays staged and out of the commit.
    - Where a file also holds other edits: hunks by `git apply --cached`, then plain `git commit` once `git diff --cached --name-only` lists only this change's paths; else ask. (`--only` commits a path's whole working-tree content, so it can't carry hunks.)
    - Where the branch checked out isn't the one step 5 gives the work, the one it merges into included, never switch. Make `git worktree add -b <branch> "$(git rev-parse --git-common-dir)/plumb/worktrees/<slug>" <base>`. The location is under the shared git directory, beside the record, so it is in no one's working tree and shows in no `git status`.
    - Carry a change made in the checkout there as a patch (`git diff --binary HEAD -- <paths> | git -C <path> apply`), copying each new file, and commit there. Name the path and `git worktree remove <path>` under Done.
    - Reading "the staged diff" became "the diff the commit holds", since with `--only` the staged diff isn't what is committed.
  - plumb-ship/SKILL.md:40, step 5, keeps the no-remote case: "commit on the branch checked out, with no worktree". That reconciles it with step 2.
  - Pointers in place of copies:
    - plumb-plan/SKILL.md:55: "as plumb-ship's steps 2 and 3 say". Its three bullets are removed, the identity bullet included, since step 3 holds it.
    - plumb-refactor/SKILL.md:24 and :30.
    - plumb-build/SKILL.md:71 and :73.
    - plumb-auto/SKILL.md:44.
  - plumb/README.md:104 now says:
    - Each commit holds only the work's changes (`git commit --only`), so anything staged stays staged and out.
    - The checkout is never switched. On another branch, the work's branch is made in a worktree under `.git/plumb/worktrees/`, which the report names with its removal command.
    - With no remote, the work commits on the branch checked out.
  - RATIONALE.md:224 (plan row) points to plumb-ship step 2. RATIONALE.md:234 (ship step 2) gains the failures and git docs (`--only`, `worktree add -b`).
- Runs:
  - `bash /tmp/r11fix/only.sh > /tmp/r11fix/only.txt 2>&1; echo "exit=$?"` → exit=0. The operator stages `op.txt`, then:
    - With `--only`, the commit holds `M a.py`, `A new.py`, and the status after it is `A  op.txt`.
    - The same commit without `--only` holds `M a.py`, `A new.py`, `A op.txt`.
    - With the worktree under `$(git rev-parse --git-common-dir)/plumb/worktrees/docs-plan` while on `main`, branch `docs/plan` gets the commit. The operator stays on `main` with `A  op.txt`, and `git status` in the worktree is clean. `git worktree remove` works.
  - `bash /tmp/r11fix/carry.sh > /tmp/r11fix/carry.txt 2>&1; echo "exit=$?"` → exit=0. Here the repository has a remote, the operator is on main with `op.txt` staged, and the change is made in the checkout.
    - After the patch and copy into the worktree, `fix/a` holds `M a.py`, `A new.py`.
    - The checkout stays on `main` with ` M a.py`, `A  op.txt`, `?? new.py`.
    - The push-negotiation warning in the output comes from the local bare remote and doesn't affect the result.

## Finding 5: releases.md:18, fallback tag of the checked fork commit

- Before: "Else tag the checked fork commit itself, once `git merge-base --is-ancestor <checked> <merged>` exits 0 after the merge. A squash merge leaves it out of public history".
- After (releases.md:18): "Else tag the checked fork commit itself, only where it holds the line's latest release and the merge kept it. After the merge, show both `git merge-base --is-ancestor <latest tag> <checked>` and `git merge-base --is-ancestor <checked> <merged>` exit 0; `git describe --tags --abbrev=0 <merged>` names the nearest tag. A squash or rebase merge leaves the checked commit out of history, and the first path applies."
- RATIONALE.md:244 now names this failure, citing SV (a later version holds the earlier one's changes).
- Run: `bash /tmp/r11fix/rel.sh > /tmp/r11fix/rel.txt 2>&1; echo "exit=$?"` → exit=0. This is r11-pe's scenario: fork at A, v1.3.0 tagged on main at B, fork commit F, merge M.
  - `latest release tag on the line: v1.3.0`.
  - `checked F ancestor of merged M: exit=0`, but `latest tag ancestor of checked F: exit=1`, so the fallback is refused. `F`'s tree is `a f`, with no `b`.
  - A fork rebased onto v1.3.0 (G) gives `exit=0` for both checks, so the fallback is allowed.
  - In a rebase merge (H cherry-picked onto a moved main), `checked H ancestor of main: exit=1`.

## Minor: plumb-ship:22, base run in a fresh worktree

- Before: "Run the base in a worktree of it, never by stashing the operator's work."
- After (plumb-ship/SKILL.md:23): "… Install there by the project's command, and copy in the untracked configuration the run needs, first. Compare the failure's text, not only its status, so a setup failure isn't read as the same one."
- RATIONALE.md:233 names the failure.
- The minor on the plumb-plan/plumb-build worktree location is covered by finding 4/6's location.

## Evals and CHANGELOG

- plumb/evals/_fixtures/write_cases.py:1875: bf-medium-plan's `no-switch`/`no-sweep` guards now cite plumb-ship ("never switch", "Anything else staged stays staged and out of the commit") in place of the removed plumb-plan text. Cases were regenerated (`cd plumb/evals && python3 _fixtures/write_cases.py` → exit=0).
- plumb/evals/_built/guards.json:17: inline-commit's `staged-by-name` guard now cites "Commit only this change's paths".
- plumb/evals/_built/run.py:953: `session_settings` reads `git rev-list --branches --not <start>`. Before, it read `<start>..HEAD`. With a remote (pr-rename's PUSHED_SCAFFOLD), plumb-ship now commits in a worktree and leaves HEAD where it was, so the old read would have scored nothing.
- CHANGELOG Unreleased:
  - :39 rewrites the backfill sentence.
  - :50 says the plan's commit is made as plumb-ship's step 2 says.
  - :51 covers the base-run setup.
  - :52 is a new bullet for plumb-ship step 2 as the one home, with the before.
  - :80 covers the release fallback.

## Checks (from /home/user/plumb)

- `python3 scripts/check_refs.py` → `references ok`, exit=0. Before the guard edits, it named the three dead guards and "plumb-ship 2 … has no eval case guarding it".
- `python3 scripts/lint_skills.py --update` → `skills ok (1498 words loaded in every session)`, updating scripts/lint.lock. Word changes:
  - plumb-ship/SKILL.md: 2510 → 2709 (step 2 and the base-run text).
  - plumb-plan/SKILL.md: 2036 → 1930.
  - staging.md: 355 → 429.
  - releases.md: 1013 → 1047.
  - refactor, build and auto: +6 or +7 each.
  - The charter is untouched.
- `python3 scripts/build_codex.py` → exit=0.
- `python3 plumb/evals/_fast/run.py --static-only > /tmp/r11fix/static2.txt 2>&1; echo "exit=$?"` → exit=0, every check `ok`. Only `release.py --check-pr` was not run, since it needs a PR title.
  - An earlier run (/tmp/r11fix/static.txt) failed only test_charter_gate, 29 failures. Those came from the other agent's charter-gate.sh edits ("ref" vs "branch" wording), still in progress then. It passes now.

## Unchecked

- No eval tier was run. `python3 plumb/evals/_fast/run.py --dry-run` selects the full suite (100% of cases, since the branch rewrites every skill against origin/main), so no sample shows the new text's effect on agent output.
- The SQLite runs don't exercise Postgres or a real two-way trigger with recursion guards. The trigger in stage2.py fires one way (old → new), and the new writer writes both.
- Not measured: whether agents carry a change into a worktree by the patch step, or whether `.git/plumb/worktrees/` trips a host's sandbox (writes under `.git`). The record already lives there, which is the precedent.
