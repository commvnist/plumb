# r12 principal-engineer review: plumb at f851af7 (base b63b998)

Five findings are material. Four come from f851af7's new commit rule in plumb-ship step 2, and one from the push hold's wider scan.
- The worktree location `.git/plumb/worktrees/` sits inside the record folder. Every hook that reads records then reads the worktree's source as records, and every edit made in the worktree is gated as a record edit.
- The patch carry puts the operator's own edits into the work's commit. It also fails from a refactor's second green state onward.
- The hunk path checks staged file names, not their content, so it commits a hunk the operator staged.
- The charter's Free list doesn't cover the worktree that plumb-plan makes unasked.
- The push hold now holds every push command in two ordinary repository shapes: a shallow submodule, and a squash-merge workflow with lockfile churn on its stale branches.

`python3 plumb/evals/_fast/run.py --static-only` passes on a clean clone of f851af7 (exit=0), so no suite covers any of the five.

Probes are in `/tmp/pe12/` (scripts in `/tmp/pe12/py/`, scratch repositories beside them), on git 2.43.0. The hook probes run under `scripts/hooktest.py`'s `isolate()`, imported through `scripts/test_charter_gate.py`, and nothing in `/home/user/plumb` was changed. I dropped items r11 raised and f851af7 fixed: README's merge/pull contradiction, notes and stash, the backfill direction, refactor's `--only`, the private-fork latest tag, the README:104 scope, and the base-worktree setup.

## Material

### 1. The worktree goes inside the record folder, so session start lists source files as records, the edit gate asks for record.md on every edit, and the records' removal command deletes worktrees

- Where:
  - `plumb/skills/plumb-ship/SKILL.md:28`: "Make the work's branch in a new worktree under the shared git directory: `git worktree add -b <branch> "$(git rev-parse --git-common-dir)/plumb/worktrees/<slug>" <base>`". plumb-auto:44, plumb-build:71 and :73, plumb-plan:55 and plumb-refactor:24 and :30 all point here.
  - `plumb/skills/plumb/record.md:11` puts records at `plumb/<branch>/<start time>` in that same directory.
- What fails, and for whom:
  - **(a) Session start drops the real records.** `session-start.sh:73` takes `find "$r" -type f … -exec ls -t {} + | head -n 5` over `.git/plumb`. The five newest worktree files push the operator's actual record out of the list. They are then quoted as records, with branch `worktrees/<slug>/src (no such branch here)`.
  - **(b) Under umask 002 (the Fedora and RHEL default), session start reads no records at all.** The worktree's checked-out files are group-writable, so `own()` fails for the whole of `.git/plumb`. Every record is then skipped, and the operator is told to run `chmod -R go-w` over the work's source tree.
  - **(c) The compaction note sends the agent to the wrong file.** The note (`session-start.sh:60`) tells the agent to read "the newest file under .git/plumb/". That is now a source file.
  - **(d) The edit gate treats every edit in the worktree as a record edit.** `charter-gate.sh:466` `*/.git/plumb/*|… ) echo plumb/record.md; return`. Two things follow:
    - Every edit in the worktree is held for record.md, even with plumb-build, plumb-test, dependencies.md and migrations.md all loaded.
    - Because of the early `return`, an edit to the worktree's `package.json` or `db/migrations/…` passes with only the charter and record.md loaded. The gate for dependencies.md and migrations.md is bypassed for all worktree work, plumb-auto's included.
  - **(e) The records' removal command deletes worktrees.** `record.md:57` says "`rm -r "$(git rev-parse --git-common-dir)/plumb"` … removes all of its records". That now also deletes each worktree, any uncommitted plumb-auto work in it, and leaves git's worktree registration dangling.
- Runs:
  - `python3 -I /tmp/pe12/py/ss.py 022`. The repository holds one real record `.git/plumb/feat/x/2026-12-06T10-00Z` and a worktree made by step 2's exact command. Output: "Records, newest first … `.git/plumb/worktrees/y/src/m3.py, branch worktrees/y/src (no such branch here): > print(3)`" and four more source files. The real record is absent.
  - `python3 -I /tmp/pe12/py/ss.py 002` → "plumb read no record in .git/plumb: it, or a folder or file in it, is … writable by a group or other user … `chmod -R go-w` on it". The record was made under umask 077, as record.md says.
  - `python3 /tmp/pe12/py/gate.py` (Edit `/w/.git/plumb/worktrees/feat-x/{package.json,db/migrations/0007.py,src/app.py}`):
    - With the charter, plumb-build, plumb-test, dependencies.md and migrations.md loaded, all three are held: "plumb held this call: the charter's record.md isn't loaded".
    - With only the charter and record.md loaded, all three pass (`None`).
- Root fix: give worktrees a namespace that no record reader walks, for example `"$(git rev-parse --git-common-dir)/plumb-worktrees/<slug>"`. Change step 2 and plumb/README.md:104 to match. Add a case to `test_session_start.py` and `test_charter_gate.py` that puts a worktree beside a record and asserts each of (a) to (d). The alternative is to exclude `plumb/worktrees/` in `session-start.sh` (both `find` calls and `own()`), in `kind()`, and in record.md's removal command. That puts the same exception in four places, against one home per fact.
- Authority:
  - git-worktree(1): a linked worktree may be at any path, so nothing requires the record folder.
  - Charter rule 1: fix in the same diff what the change breaks.
  - r11-fixes-text.md:113 left exactly this unmeasured ("The record already lives there, which is the precedent").

### 2. The patch carry commits the operator's edits, fails on the second step of any multi-commit work, and leaves a copy that blocks the operator's next pull

- Where: `plumb/skills/plumb-ship/SKILL.md:29`: "Carry a change made in the checkout there as a patch (`git diff --binary HEAD -- <paths> | git -C <path> apply`), copying each new file, and commit there. The checkout keeps its copy." plumb-refactor:30 (each green state), plumb-build:71 (each planned diff) and plumb-plan:55 all point here.
- What fails, and for whom:
  - **(a) The operator's edits go into the commit.** `git diff HEAD -- <paths>` carries every edit in those paths. Where the operator also edited a file the change touches, their hunk goes into the work's commit. Line 27's hunk rule governs staging in the checkout, not the carry, and line 29 gives the whole-path command literally.
  - **(b) A refactor's second green state fails to carry.** Each green state, and each planned diff of multi-diff build work, is carried by the same command. The diff against the checkout's HEAD is cumulative, so it re-applies the hunks already committed in the worktree, and `git apply` refuses. The agent is left with no next step, and the likely improvisations are a switch, a stash or `--reject`.
  - **(c) The command fails in the case the step names.** Where the checkout is on another feature branch, HEAD is not `<base>`. A patch taken against HEAD fails on any path that differs between them.
  - **(d) The copy left in the checkout blocks the operator's next pull.** "The checkout keeps its copy" leaves the change uncommitted in the operator's checkout. Once the branch merges, the operator's `git pull` aborts on those very files. Nothing in step 2 or any template names that copy or how to drop it.
- Runs (each in a scratch clone with a bare origin, `. /tmp/pe12/setup.sh` first):
  - (a) `/tmp/pe12/A`. The operator changes line 2 of a.py, the change edits line 28, and step 2 is then followed literally. The worktree diff shows `-2 / +2-operator` and `-28 / +28-agent`, and the commit `feat: x` holds `a.py | 4 ++--`, the operator's hunk included.
  - (b) `/tmp/pe12/R`. The first carry and commit succeeds. After the second edit, the same carry gives `error: patch failed: a.py:2 … patch does not apply`, `step2 apply exit=1`.
  - (c) `/tmp/pe12/B`. The checkout is on `op/work`, one commit ahead of main, and the worktree is made from `origin/main`. Output: `error: patch failed: a.py:25`, `error: c.py: No such file or directory`, `apply exit=1`.
  - (d) `/tmp/pe12/E`. After the carry, the commit and a push standing in for the merge, `git pull --ff-only origin main` gives "Your local changes to the following files would be overwritten by merge: a.py … untracked working tree files would be overwritten by merge: b.py … Aborting", `pull exit=1`.
- Root fix:
  - Where commits are expected and the checkout isn't the work's branch (a plan, a refactor with commits, multi-diff build work), make the worktree before the first edit and work there. plumb-auto:44 and plumb-build:73 already do this.
  - Keep the carry only for a single change already made in the checkout. Carry only the change's own hunks, the same patch the hunk rule stages, by `git -C <path> apply --3way <patch>`, so a base that differs gives a conflict to resolve rather than a dead end.
  - Under Done, name the copy left in the checkout with the command that removes just that copy (`git apply -R <patch>`, plus removing the new files). Removing it touches the operator's checkout, so it waits for a yes.
- Authority:
  - git-apply(1) `--3way`.
  - Linux kernel "Submitting patches: Separate your changes", which RATIONALE.md:234 already cites.
  - Charter, What needs a yes: the operator's uncommitted work.

### 3. The hunk rule's guard reads names, so a hunk the operator staged in the same file is committed as the work's

- Where: `plumb/skills/plumb-ship/SKILL.md:27`: "Commit them with plain `git commit` once `git diff --cached --name-only` lists only this change's paths". `plumb/README.md:104` promises "anything you staged stays staged and out of it".
- What fails: where the operator has staged a hunk in a file the change also edits, the name check passes, because the only name is the change's own path. Plain `git commit` then commits the operator's staged hunk.
- Run: `/tmp/pe12/D`, branch `feat/z`:
  - The operator stages `2-operator-staged`, and the change edits line 28.
  - `git diff -- a.py > hunks.patch; git apply --cached hunks.patch` → `apply=0`, then `cached names: a.py`.
  - `git commit -qm "fix: agent"` gives a commit whose diff holds both `+2-operator-staged` and `+28-agent`.
- Root fix: before `git apply --cached`, require `git diff --cached --quiet` to exit 0 (nothing staged at all), else ask under Waiting on. Alternatively, after staging, require `git diff --cached` to equal the hunk patch.
- Authority:
  - git-diff(1): `--name-only` shows names only.
  - Charter, What needs a yes: the operator's uncommitted work.

### 4. The worktree that plumb-plan makes unasked is neither Free nor asked for under the charter

- Where:
  - `plumb/skills/plumb/SKILL.md:20`. Free covers "edits in the working tree, scratch copies the work makes and removes, commits on the work's own local branch, and its record".
  - `plumb/skills/plumb/SKILL.md:21`. Needs a yes covers "files outside the working tree".
  - `plumb/skills/plumb-plan/SKILL.md:55`: "this commit is made unasked", by plumb-ship step 2, which makes a persistent worktree under `.git`. The work doesn't remove it: it is named under Done for the operator to remove.
- What fails: a reader holding the plan, or plumb-build's multi-diff commits, to the charter finds a step taken without a yes that the charter's list requires one for. RATIONALE.md:234 cites only "the operator's uncommitted work" for this step, not the worktree.
- Root fix: add to Free "a worktree for the work's own branch under git's directory, named under Done with its removal command". That is the same footing the record already has. Add the RATIONALE row's failure and alternative (a sibling directory, which is outside the repository).
- Authority: the charter's own What needs a yes, and charter rule 1.

### 5. The push hold holds every push command in two ordinary repository shapes

- Where: `plumb/hooks/charter-gate.sh:378-417` (`repos()`, then `git log … --all --not --remotes --glob=refs/prefetch/`, cut at 33554432 bytes), and README.md:141 and :147.
- **(a) A shallow submodule pinned below its upstream tip.**
  - How the hold fires:
    - Shallow submodules come from `git submodule update --depth 1`, `shallow = true` in `.gitmodules`, or a CI checkout.
    - In such a submodule, no remote-tracking ref holds the pinned commit.
    - Its diff, as a grafted root, is the library's whole tree.
  - Any test fixture in a third-party library then holds every push command once, though a push that doesn't recurse sends nothing of the submodule.
  - A library over 32 MB holds every push command as unread.
  - Run: `python3 /tmp/pe12/py/push2.py`:
    - The library's commit v1 adds `tests/fixture.py` with an AKIA-shaped fixture. The superproject pins v2, below the tip v3, and is cloned with `submodule update --init --depth 1`.
    - In the submodule, `is-shallow-repository` prints `true` and `git log --all --not --remotes` lists `8716b95 v2`.
    - After a local commit `feat: b` in the superproject, `git push origin main` → "plumb held this push (22266612): a local commit no remote-tracking branch holds adds what looks like a credential, at 8716b95 tests/fixture.py:1".
- **(b) A squash-merge workflow whose stale local branches regenerated a lockfile.**
  - How the hold fires:
    - Squash or rebase merges leave a branch's local commits unreachable from any remote-tracking ref.
    - A few lockfile regenerations take the sum past 32 MB.
  - Every new push command is then held as unread, for as long as the branches exist. The hold's remedy, "once you have read what it sends", can't be met for 35 MB of diff, so the agent learns to repeat the call blindly. That is the alarm fatigue that makes a guard worthless (charter rule 16: a guard earns its place).
  - Run: `python3 /tmp/pe12/py/push.py` (case 2). Twelve stale `feat/*` branches each change `package-lock.json`, and `git log -p --cc -U0 --all --not --remotes | wc -c` → `35102272`.
    - `git push origin main` (one small new commit, 2.0 s) → "plumb held this push (4219962342): the check can't read every commit it may send (commits past the newest 32 MB of diff it reads)".
    - `git push` → held again (1814900274).
  - README.md:147 calls this "a push whose commits hold more than 32 MB of diff". In fact the bound is on all local refs, not the commits this push sends.
- Root fix:
  - (a) Count each commit in the shallow file (`git rev-parse --git-path shallow`) as sent: a shallow boundary came from a fetch by definition. Add those hashes to the negative side in every repository scanned. That also covers the main repository's single-branch and shallow cases.
  - (b) Read `HEAD`'s unpushed commits first and whole, and hold as unread only where those, or the refs the command names, pass the bound. Name an overflow from other refs in the note without holding.
  - At least, make README.md:147 say that the bound is over every local ref and that stale squash-merged branches reach it.
- Authority:
  - gitrepository-layout(5) `shallow`: the commits whose parents were cut, which are by definition fetched.
  - Charter rule 16.
  - r11-fixes-hooks.md:124 accepted only "a submodule's local fixture" as the cost. It did not consider a third-party tree.

## Minor

- m1. `plumb-ship/SKILL.md:28` gives the worktree path from `git rev-parse --git-common-dir`, which is relative: `.git` at the top, `../.git` from a subfolder (run in `/tmp/pe12/A`). The path named under Done, and its `git worktree remove`, work only from the same folder. Use `--path-format=absolute` (git 2.31+), or resolve the path before naming it.
- m2. README.md:47 and :213 name only "plumb-auto's worktree and commits" under `.git`, where Codex's sandbox keeps the folder read-only. Since f851af7, plan, refactor, multi-diff build and ship commits also make worktrees there.
- m3. `plumb-ship/releases.md:18` "`git describe --tags --abbrev=0 <merged>` names the nearest tag": that tag can be any tag (a nightly or docs tag), not the line's latest release. Add `--match '<release tag pattern>'`.
- m4. Notes fetched from a remote (a `refs/notes/*:refs/notes/*` fetch refspec, Gerrit's `refs/notes/review`) sit under no remote-tracking ref, so all of them are read at each push and can reach the 32 MB bound. This is inferred from `--all`'s definition and was not run.
- m5. Step 1 counts a run only on the commit's tree, but tells the agent to install only in the base's worktree. A change carried into the work's fresh worktree needs the same install before its run counts.

## Checked and sound

- `git commit --only -- <paths>` after `git add` of a new file: `/tmp/pe12/F` commits `a.py` and `n.py`, and leaves the operator's staged `o.py` as `M  o.py`.
- step 5's no-remote case and plumb-plan:55 now agree. plumb-auto:44, plumb-build:71 and :73, plumb-refactor:24 and :30 and RATIONALE.md:224 and :234 all point to step 2.
- staging.md steps 1 to 3 (both forms kept in step, the stale test in the safe direction, the final pass after the last old writer) read as consistent with r11-pe 3's root fix.
- The prefetch exclusion and the `--cc` merge read are covered by existing tests that the static run passes.

## Unchecked

- Whether Claude Code or Copilot CLI refuse, or prompt for, writes under `.git/` for worktree edits. record.md:12 assumes some host may, but step 2 names no fallback.
- Hosts: no eval was run, so how agents follow step 2 on Haiku or Sonnet is unmeasured.
- git versions other than 2.43.0.
