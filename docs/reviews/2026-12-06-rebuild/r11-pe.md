# r11: principal-engineer review of plumb HEAD fabec54 (base origin/main b63b998)

Six findings are material. README.md contradicts itself and the hook about what the new push hold does with a merge or pull. The new scan misses notes and a stash pushed by name, an unlisted gap that 573fde7's `--mirror` reading had covered. staging.md's new backfill rule can overwrite correct data and can be judged done too early. plumb-refactor's commits still sweep in the operator's staged work, the fault r10 fixed only for plumb-plan. releases.md's new "tag the checked fork commit" path can publish a release that lacks an earlier release's changes. plumb/README.md:104 also promises a worktree for every commit, which only plan and auto give. The static tier passes on HEAD. Nothing below was raised in r10-pe, r10-fixes-* or samples-r10-verdict.

Scratch work is in /tmp/r11pe. Hooks ran under scripts/hooktest.py's isolate(), through test_charter_gate's LOADED transcript (/tmp/r11pe/h.py). Each repository has `main` pushed to a bare remote.

## Material

**1. README.md:145 says the hold catches a merge or pull before a push. The hook passes both, and README:135, :141 and the CHANGELOG say the opposite.**

- `README.md:145`: "a push in a command that makes a commit before it can be read: `commit`, `merge` (not `--ff-only`), `cherry-pick`, `revert`, `am`, or a `pull` that may merge (one without `--ff-only` or `--rebase`, whatever your `pull.rebase` setting)".
- Against it:
  - `README.md:135` lists only commit, cherry-pick, revert and am.
  - `README.md:141` lists merge and pull among the calls that "only move refs to commits already read".
  - `plumb/CHANGELOG.md:64` says "(a merge or pull adds no line its parents lack)".
  - `plumb/hooks/charter-gate.sh:192` is `writes()` = `commit cherry-pick revert am`.
  - `scripts/test_charter_gate.py:491` asserts that `git pull && git push` and `git merge main && git push` pass.
- Run: `python3 -I /tmp/r11pe/h.py` gives `git merge --no-ff -m m side && git push -> PASS` and `git pull && git push -> PASS`.
- What fails: the code's reasoning holds (an automatic merge adds no line its parents lack, and both parents have been read). But an operator or reviewer reading the "What it holds" list is told a hold exists that doesn't, and the same section says both things.
- Root fix: delete `merge (not --ff-only)` and the pull clause from :145, leaving `commit`, `cherry-pick`, `revert`, `am`, as :135 and the CHANGELOG have it.
- Authority: charter rule 1 (fix the prose the change makes untrue); CONTRIBUTING's rule that a hook's claim is tested.

**2. The scan reads only `HEAD --branches --tags`, so a credential in a git note, or in a stash pushed by ref name, is sent unread. README's "What it can't see" doesn't list either.**

- `plumb/hooks/charter-gate.sh:399-400`: `set -- --branches --tags` (plus `HEAD`), then `git log … "$@" --not --remotes`.
- `README.md:141` says it reads "every commit that `HEAD`, a branch or a tag holds". `README.md:151` limits the stash gap to a commit that "a push names by its hash".
- Runs (/tmp/r11pe/h.py, an AKIA key in a note, then in a stash):
  - `git push origin refs/notes/commits` → PASS.
  - `git push --mirror origin` with the note present → PASS. The real push then gave the remote `refs/notes/commits`, and `git -C rem.git notes show main` → `aws AKIA…`.
  - `git push origin refs/stash:refs/heads/x` → PASS. The real push gave the remote `refs/heads/x`, and `git -C rem.git grep -c AKIA refs/heads/x` → `refs/heads/x:c:1`.
- This is a regression in scope. 573fde7/e00b33b read "every ref for `--mirror`" (the README text fabec54 deleted). The new design's premise is "every commit it could send", and notes and other refs under `refs/` are exactly what `--mirror` and `refs/*` refspecs send.
- Root fix: scan `--all --not --remotes` in place of `HEAD --branches --tags` (`--all` includes HEAD, refs/notes and refs/stash). The same repository then gives: `git log -p --cc -U0 --all --not --remotes | grep -c AKIA` → 2; the current set → 0. Add the note and stash-by-name cases to test_charter_gate. Then narrow README:151 to commits held by no ref at all (the reflog, a deleted branch).
- Authority: README:141's own premise; charter rule 21 (a pushed secret is leaked); git-push(1) `--mirror` ("all refs under refs/").

**3. staging.md's new backfill rule overwrites correct new-form data where the mapping loses information, and can be judged done while old writers still run.**

- `plumb/skills/plumb-plan/staging.md:9`: "Backfill each record whose new form is missing or differs from the old: a writer still on the old code can change a record after the new code wrote both. Repeat until a read shows none."
- `staging.md:10`: "Move reads to the new form, only once every writer writes it and the backfill is done."
- Run: `python3 -I /tmp/r11pe/stage.py` (SQLite).
  - (a) `full_name` is split into `given`/`family`. New code correctly wrote `('Mary Ann Evans','Mary Ann','Evans')`. "Differs from the old", read as old→new mapping ≠ new, selects rows `[1, 2]` and rewrites row 2 to `('Mary','Ann Evans')`, corrupting data the new code wrote right. The same happens wherever the new form holds more than the old (time zones, precision, a split field).
  - (b) A pass shows `0` stale rows. An old-code writer that is still deployed then updates `email`. Its retirement makes "every writer writes it" true, and "the backfill is done" was already true, so reads move to a new form holding `a@x` while the old form holds `b@x`.
- Who meets it: every plan that stages a rename or reshape. Both r10 plan samples did exactly this migration.
- Root fix:
  - Detect staleness in the direction that can't lose data: a record is stale where the stored old form differs from the old form derived from the new one.
  - Or prefer what RATIONALE's new authority actually prescribes: Refactoring Databases' Rename Column keeps the columns in step with a database trigger during the transition, so no window exists.
  - And require the final backfill pass to start after the last old-code writer has stopped.
  - Name the trigger as the alternative weighed.
- Authority: Ambler and Sadalage, *Refactoring Databases*, Rename Column (synchronisation trigger), already cited at RATIONALE.md:226; charter rule 13.

**4. plumb-refactor's commits still sweep the operator's staged work into a `refactor:` commit, the fault r10 fixed for plumb-plan with `--only`.**

- `plumb/skills/plumb-refactor/SKILL.md:30`: "a commit of the changed paths, staged by name, where the operator asked for commits". `:24` makes the pins a `test:` commit under the same condition.
- Run (/tmp/r11pe/rf): `op.txt` staged by the operator, then `git add -- a.py && git commit -m "refactor: step"` → the commit holds `a.py` and `op.txt`. The same commit made with `git commit --only -m … -- a.py` holds only `a.py`, and `git status` still shows `A  op.txt`.
- Staging by name controls what this work adds. It doesn't keep out what is already in the index. plumb-refactor doesn't load plumb-ship, whose step 2 reading of the staged diff would catch it. This is the same unasked change to "the operator's uncommitted work" that plumb-plan:56 now guards against.
- Root fix: make both commits with `git commit --only -- <paths>`, as plumb-plan:56 does. Or state the rule once (charter or plumb-ship step 2) and point to it from plan and refactor.
- Authority: charter rule 2 ("the operator's uncommitted work"); git-commit(1) `--only`.

**5. releases.md:18's fallback tags a fork commit that can lack changes the default branch already released.**

- `plumb/skills/plumb-ship/releases.md:18`: "Else tag the checked fork commit itself, once `git merge-base --is-ancestor <checked> <merged>` exits 0 after the merge."
- Run (/tmp/r11pe/rel): fork at A, main gets B and is tagged v1.3.0, fork commit F, merge M.
  - `git merge-base --is-ancestor F main` → exit 0, so the rule allows tagging F.
  - `git merge-base --is-ancestor v1.3.0 F` → exit 1; `git ls-tree F` lacks B's file.
- What fails: a temporary private fork is cut from the default branch and lives through the embargo. A release made from main meanwhile isn't in F, so tagging F as the next version ships a regression to every user of v1.3.0. The ancestor check guards public traceability, not content.
- Root fix: allow the fallback only where the latest release tag of that line is an ancestor of `<checked>`. Else the preferred path (checks and build on the merged commit) is the only one. Say "a squash or rebase merge" at :18, since a rebase merge also leaves the checked commit out of history.
- Authority: releases.md:15 (Source: "on the shared branch, or … on that line's branch"); SemVer 2.0 (a later version contains the earlier one's changes); SLSA provenance.

**6. plumb/README.md:104 promises a worktree, and untouched staged work, for every commit plumb makes. Only plumb-plan and plumb-auto do this, and plumb-ship's new no-remote sentence conflicts with plumb-plan's.**

- `plumb/README.md:104`: "It commits where you or the project's rules ask, where work spans several diffs, under `plumb-auto`, and a plan … Where you are on another branch, the one it merges into included, the new branch is made in a worktree of its own, so your checkout and anything you staged stay as they were."
- Against it:
  - The search `grep -rn "worktree" plumb/skills | grep -v "working tree"` finds a worktree for commits only at plumb-plan/SKILL.md:57 and plumb-auto/SKILL.md:44. plumb-build:73 has one too, but only for unrelated work.
  - Multi-diff build work, and commits you asked for, follow plumb-ship step 5 (`plumb-ship/SKILL.md:34`), which names no worktree. Its new sentence says "A repository with no remote has no shared branch: commit on the branch checked out".
  - plumb-plan:57 says that on the branch the work merges into, it never commits there and makes a worktree, with no-remote repositories not excepted.
  - Finding 4 shows the staged-work promise failing for refactor commits.
- Root fix: either narrow README:104 to the plan and plumb-auto, or put the worktree and `--only` rule in plumb-ship step 5 / step 2 and have plan and refactor point there. Make plumb-plan:57 follow plumb-ship:34's no-remote case, or the reverse.
- Authority: charter rule 1; one home per fact (charter rule 9).

## Minor

- `plumb-ship/SKILL.md:22` "Run the base in a worktree of it": a fresh worktree has no installed dependencies, build output or untracked config. A base failure from setup can then be read as "shown on the base too" and put to the operator for a yes. Say to install by the project's command in the worktree first and to compare failure text, not only status.
- plumb-plan:57 gives no location for `<dir>`. A worktree outside the repository is "outside the project's working tree" (charter rule 2), yet the commit is "made unasked". Inside it, the worktree shows as untracked in the operator's status. Name a location (git's directory, or a scratch directory named under Done) and reconcile the rule 2 wording. plumb-build:73 shares this.
- The scan holds every push once while any local branch carries a matching fixture, and in every session. Repeating the call is the documented release, so the hold trains repetition. A per-commit acknowledgement (the hold's checksum keyed to the commit list rather than the command) would release it once for those commits.
- `README.md:151` "by its hash": a stash is also pushed by name (`stash@{0}:x`, `refs/stash:…`). This is folded into finding 2's fix.

## Checked, nothing material

- plumb-plan:56 `git add -- <paths> && git commit --only -- <paths>`: commits only the plan's paths and leaves other staged work staged (the /tmp/r11pe/rf run, second half).
- check-reply.sh:196's third case matches review.md:60-62 "Without an agent", and :145's grep exempts "unavailable".
- releases.md:16-17's trial-merge path. GHPF as fetched (stored copy 2026-11-18) says status checks and CI don't run, protection rules aren't enforced, all PRs are merged at once, and the merge method isn't stated. That is consistent with the RATIONALE row and with the merge-base guard.
- CHANGELOG Unreleased labels against the charter: the repository charter has no Read first, Fix first, Intent or Goal label (`grep -rn "Read first\|Fix first\|\*\*Intent:\|\*\*Goal:\|Unknowns" plumb/skills plumb/agents plumb/hooks README.md plumb/README.md` → one prose hit, retiring.md:20).
- `python3 plumb/evals/_fast/run.py --static-only > /tmp/r11pe/static.txt 2>&1; echo "exit=$?"` → exit=0, every check ok.

## Unchecked

- No eval tier or sample was run. Findings 3 to 6 rest on reads and the scratch runs named.
- Postgres was not run. Finding 3's logic is store-independent, and its runs are SQLite.
- Hook runs were on Linux with GNU tools only. Push-time cost of `git log -p` over 100 large commits was not measured against hook timeouts.
