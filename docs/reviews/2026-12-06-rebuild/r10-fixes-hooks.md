# r10 fixes: the push hold, redesigned (hooks)

The push hold in `plumb/hooks/charter-gate.sh` no longer works out which refs a push sends. A credential on any unpushed local commit now holds every push once. That means any commit that HEAD, a branch or a tag holds and no remote-tracking branch does. Every form in r10-pe finding 1 is now held: R1 and R3 passed on e00b33b, and R4 passed in two of its three forms. Net change across my files is −124 lines. The hook went from 574 to 493 lines. The static tier exits 0 and the full mutation run exits 0. Nothing is committed. Two costs need your call: `git pull && git push` is now held once, and a push that names a commit on no branch by its hash now passes (Suggestions 2 and 3).

## What changed

- `plumb/hooks/charter-gate.sh`
  - Removed: `current()`, `brings()`, the HT/AL/EX/exq/moved state, the `&&` separator tracking and the whole refspec loop in `handle()`.
  - Removed from the scan: the `~ref`, `=X`, `--default`, `--gh`, push.default, remote.*.push and mirror resolution, and the separate commit-and-push hold block.
  - Kept: the word reader decides only whether there is a push or a `gh repo create --push`, and which repository it runs in.
  - `writes()` (:190) decides which git calls write a commit. These are commit, cherry-pick, revert, am, and merge or pull, unless `--ff-only` is given or the pull rebases.
  - A pull or fetch prints `~ <folder> <source>`. The scan (:364–:409) holds it once as unread unless `<source>` is `.` or a configured remote (`git config remote.<source>.url`).
  - Each push's repository is scanned with `git log … HEAD --branches --tags --not --remotes`. HEAD is included only where it names a commit, and the existing cap of 100 still applies.
  - The `--git-dir` vs `-C` distinction is gone. `git -C <gitdir>` reads a git directory as it reads a folder. See D3.
  - gh repo create also accepts `-s=<dir>` (an r10-pe minor finding).
- Hold texts
  - Credential hold: "an unpushed local commit adds what looks like a credential, at <commit file:line>; it may be on a branch this push doesn't send … If it is no credential …, or you have checked that this push doesn't send that commit, make the call again as it is".
  - Unread hold: "the check can't read every commit it may send (<why>)". The why is either a folder that holds no repository or is set by a variable, more than 100 commits, no readable git push, or "the command makes or brings in commits before it pushes".
- `scripts/test_charter_gate.py`: tests of the deleted parsing were replaced with behaviour tests.
  - `test_holds_every_push_while_an_unpushed_local_commit_adds_a_credential`: 29 forms from r6–r10, including all of r10-pe finding 1, plus a detached-HEAD commit. Held then lifted on a branch the push doesn't send.
  - `test_passes_ordinary_pushes_when_no_unpushed_local_commit_adds_a_credential`: 30 ordinary flows. These include push -u, --force-with-lease, HEAD:refs/for/main, pull --rebase, stash, worktree, checkout, tags, deletes, --mirror, gh pr create after the push, fetch . and branch -f.
  - `test_holds_once_a_push_after_a_call_that_brings_in_commits_the_check_cant_read`: r10 R4's three forms, a URL fetch, plain pull, and pull in a folder set by a variable.
  - `test_holds_once_a_call_that_commits_and_pushes`: now also covers merge, cherry-pick, revert, am and `sh -c` commit, each held once and then lifted.
  - Rewritten: the tag, stash and gh repo create tests.
  - Deleted: tests for a ref other than HEAD, odd branch names, and push.default/refspec configuration.
- `scripts/mutate_hooks.py`
  - Removed 17 stale mutants: G06, G11, G13, G14, G22–G28, G31–G36.
  - Added 12: G37–G45 and G47–G49. These cover the writes() list, --ff-only, pull rebase, pull counting as merge, the `~` line, `.`, the config check, HEAD in the scan, tags in the scan, the commit→unread line, the `~` branch and `-s=`.
  - G46 (`--git-dir` vs `-C`) survived, so that distinction was deleted.
  - Updated the timing line.
- `README.md`:
  - Rewrote the charter-gate bullets and "How the push hold finds commits" to the new rule. The new text lists what is held as unread and what the hold can't see.
  - Removed the old limits: refs held in a variable, `-`/`@{-1}`, HEAD after a commit, and push.default.
  - Changed the table rows at :41 and :97 and the git-reads line at :90.
- `plumb/CHANGELOG.md` Unreleased: one Security bullet replaces the old push-hold bullet. I removed the six parsing bullets (four in Security, two in Fixed) and the trailing sentence of the reviewer-refusal bullet.
- Not mine, left alone: the working tree also holds uncommitted edits to `plumb/hooks/check-reply.sh` (one line, r10's no-agent case), `scripts/lint.lock` and the plumb-plan, plumb-ship and releases.md CHANGELOG lines. These come from the concurrent skill work.

## Old (e00b33b) vs new

r10-pe finding 1. Setup: test_charter_gate's `pushed_repo()`, on main, with the credential only on `side`. For R4, `side` is deleted and a clone holds it. Script: `/tmp/r10fix/cmp/r10.py`.

| Form | e00b33b | new |
|---|---|---|
| R1 `git branch fix side && git switch fix && git push -u origin HEAD` | PASS | held, settings.py:1 |
| R1 `git branch fix side && git checkout fix && git push` | PASS | held, settings.py:1 |
| R3 `git branch -f main side && git push origin main` | PASS | held, settings.py:1 |
| R3 `git update-ref refs/heads/main side && git push` | PASS | held, settings.py:1 |
| R4 `git pull --no-rebase --ff-only <clone> side && git push` | PASS | held once (makes or brings in commits) |
| R4 `git fetch <clone> side && git merge --ff-only FETCH_HEAD && git push` | held ("commits and pushes", by accident of `merge`) | held once (brings in) |
| R4 `git pull --ff-only <clone> side; git push origin main` | PASS | held once (brings in) |
| control `git switch side && git push`, `(git switch side && git push)`, `git fetch . side:fix && …` | held | held |
| minor `gh repo create acme/x --private -s=. --push` | PASS | held, settings.py:1 |

r9-sec p1 (37 cases) and p6 (8 cases): a repo on `feat` with nothing that looks like a credential. These are copies of /tmp/r9sec/bin pointed at each tree, in `/tmp/r10fix/r9`.

| Case | e00b33b | new |
|---|---|---|
| p1 `git push -u origin main` @ empty repo | held as unread ("a ref it names that the check cannot find") | through |
| p1 `git push origin v1.0` (no such tag) | held as unread | through |
| p1 `git commit --amend --no-edit && git push --force-with-lease` | held once ("commits and pushes") | held once (makes or brings in commits) |
| p6 `git pull && git push` | through | **held once**: plain pull counts as a merge, per the brief |
| other 33 p1 and 7 p6 cases | through | through |

## Why rebase, reset, checkout, switch, branch, tag, update-ref, stash and worktree need no hold

- These calls only point refs at commits that already exist, or write new commits whose added lines come from commits that already exist:
  - checkout, switch, branch, tag, update-ref and reset move or create refs.
  - stash writes refs/stash, which no push here reads, and worktree adds a checkout.
- A rebase writes new commits, but each new commit's added lines come from one of two places. Either from the replayed commit's own added lines, or, under `-X ours/theirs`, from the side it is replayed onto. That side is either an unpushed local commit, already scanned, or remote history.
- A conflict stops the rebase and fails the `&&` chain, so no hand-written line is committed within the command. If a `;` push follows a stopped rebase, it sends the commits replayed so far, which are copies of scanned ones.
- The exceptions write lines from a script, not from existing commits: `rebase --exec`, and an exec line under `GIT_SEQUENCE_EDITOR`. README lists them as limits.
- A moved ref can also point at a commit no branch, tag or HEAD holds. Examples are a stash, a deleted branch or the reflog, reached by hash. That is also listed as a limit. The edge runs (V5) show it passes now.

- **Read first:** `plumb/hooks/charter-gate.sh:364`, the new scan block, and `:190`, `writes()`. Judge first whether "every unpushed local commit, held once" is the hold you want. A stale local branch with a fixture-like match will now hold each push once until the hold has been read, and the next push with the same matches then goes through.
- **Why:** each review round from r6 to r10 found a new command shape for which refspec, HEAD-move and configuration parsing either missed a sent credential or held a clean push. In r10-pe R1, `git branch fix side && git switch fix && git push -u origin HEAD` passed on e00b33b (V3). Reading every unpushed commit removes the need to know which refs a push sends.
- **Decided:**
  - D1. Order-insensitive commit hold: any commit-writing call or path/URL pull anywhere in the command holds a push in it, not only one before the push. The reader handles `sh -c` scripts and `$(...)` after the outer command, so their order is lost. `git push && git commit -m x` is now held once too. The alternative was tracking order through the queue, which is the kind of parsing being removed.
  - D2. HEAD added to the brief's `--branches --tags`. A detached-HEAD commit is on no branch and was read before, through HEAD. Without it, `git push origin HEAD:refs/heads/x` from a detached HEAD sends it unread. The test kills G44.
  - D3. Dropped the `--git-dir` vs `-C` distinction. G46 survived every suite, and `git -C <gitdir>` reads a git directory. In the one case where they differ, GIT_DIR naming a linked worktree's `.git` file, the result is a hold ("a folder that holds no repository"), never a pass.
  - D4. A pull or fetch from `.` doesn't hold. It brings nothing from outside the repository. `git fetch . side:fix` only creates a ref to a commit already scanned.
- **Assumed:**
  - A1. The brief's list is the full set of commit writers: commit, merge, cherry-pick, revert, am and pull. Plumbing (commit-tree, filter-branch, `rebase --exec`) is not read. README lists it under what the hold can't see.
- **Risk and way back:**
  - Callers of `git push` and `gh repo create --push` under Claude Code see these changes:
    - A push with a credential on any unpushed local commit, even one the push doesn't send, is held once (before: passed).
    - `git pull && git push`, `git pull --rebase=false && …`, `git merge --abort; git push` and `git fetch --depth 1 origin && git push` are held once (V5, V6).
    - A push to an empty remote, or of a tag that doesn't exist, is no longer held as unread.
    - A push that names, by hash, a commit no ref holds now passes. It was held on e00b33b (V5).
  - Way back: revert the diff before it merges. After a release, the next release can restore e00b33b's hook and tests. No stored data or state is written.
- **Verified:**
  - V1. `python3 scripts/test_charter_gate.py > /tmp/r10fix/t1.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 36 tests … OK".
  - V2. The new suite against the old hook: `cp -r` e00b33b's `plumb/` (from `git archive e00b33b plumb scripts`) plus the new `scripts/test_charter_gate.py` and `hooktest.py` into `/tmp/r10fix/oldtest`, then `python3 scripts/test_charter_gate.py` → exit=1, "FAILED (failures=51)". These include R1/R3 (`update-ref … && git push`, `git switch side && git push`), every R4 form, and commit/merge/cherry-pick/revert/am with push.
  - V3. `PLUMB_ROOT=/tmp/r10fix/old python3 /tmp/r10fix/cmp/r10.py` and `PLUMB_ROOT=/home/user/plumb python3 /tmp/r10fix/cmp/r10.py` → exit=0 each, with the outputs in the first table (`/tmp/r10fix/cmp/r10-old.txt`, `r10-plumb.txt`).
  - V4. `cd /tmp/r10fix/r9 && PLUMB_ROOT=<tree> python3 p1.py; PLUMB_ROOT=<tree> python3 p6.py` for both trees → exit=0 each. "through" counts: p1 34/37 old vs 36/37 new; p6 8/8 old vs 7/8 new. The differences are the second table.
  - V5. `python3 /tmp/r10fix/cmp/edge.py` (new) and `edge_old.py` (old) → exit=0.
    - New: `git fetch --depth 1 origin && git push` held once; `--depth=1` passes; `git merge --abort; git push` held once; `git pull --rebase=false && git push` held once; `git branch fix <hash> && git push origin fix` PASS; `git push origin <hash>:refs/heads/x` PASS.
    - Old: the last two were held, one as unread and one at settings.py:1.
  - V6. `python3 scripts/mutate_hooks.py > /tmp/r10fix/mutall.txt 2>&1` (run in the background, since a foreground call is capped at 10 min) → exit=0 in 29 min 9 s, "88 of 90 killed; 2 survived (0 not in EQUIVALENT or ACCEPTED); B0 control: passed every suite". An earlier `--only G37…G49,G01,B0` run showed G46 surviving (D3).
  - V7. `python3 plumb/evals/_fast/run.py --static-only > /tmp/r10fix/static2.txt 2>&1; echo "exit=$?"` → exit=0, 24 checks ok. The release PR check was not run (no `--pr-title`). The first run failed lint on two README sentences over 40 words, now split.
  - V8. `dash -n plumb/hooks/charter-gate.sh` → no output, exit 0.
- **Reviewed:** no independent review ran. This agent has no tool to start a plumb-reviewer. The calling session should run plumb-build's step 7 on the diff before it lands.
- **Unchecked:**
  - macOS bash 3.2, BWK awk and BSD sed were not run. Runs used dash, mawk 1.3.4 and GNU sed. The new code uses `set --`, `${t}` tests, `awk -v` with a one-line value and `?:` in awk, and no `case` inside `$()`.
  - Codex and Copilot hosts were not run.
  - The fast eval tier was not run: this is hook code only, and its behaviour tests are in the static tier.
- **Waiting on:**
  - 1. Commit the diff: after review, commit `plumb/hooks/charter-gate.sh`, `scripts/test_charter_gate.py`, `scripts/mutate_hooks.py`, `README.md` and the CHANGELOG lines named above. The concurrent agent's `check-reply.sh`, `lint.lock` and skill CHANGELOG lines stay out unless they belong in the same commit. I made no commit, as the brief said.
- **Suggestions:**
  - 2. Stop holding a clean merge or pull. By the same argument as rebase, a merge from a configured remote or a local branch adds no line that neither parent has unless a person resolves a conflict, and an `&&` chain stops at a conflict. Dropping `merge` and `pull` from `writes()`, keeping path/URL pulls, would end the new `git pull && git push` hold (V4, p6). The remaining exceptions would be a custom merge strategy and `rerere.autoupdate`.
  - 3. Close the hash-named commit gap. One option is to read every commit a reflog holds as well (`--reflog`), excluding the stash's own reflog. That costs one extra hold after a credential is amended away. The other is to state the limit as it stands, which the README already does.
  - 4. A fetch option that takes a separate value (`--depth 1`, `-j 4`) is read as the source and holds once (V5). Skipping the known value-taking options would remove that hold.
