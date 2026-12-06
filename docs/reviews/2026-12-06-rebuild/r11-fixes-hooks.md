# r11 fixes: push hold (charter-gate.sh), on fabec54

All five findings and the minor items are fixed in the working tree, which is uncommitted. Each fix has a test that fails on fabec54 and passes now. `python3 -B scripts/test_charter_gate.py` ran 40 tests, OK. `python3 plumb/evals/_fast/run.py --static-only` exits 0. The 7 new mutants are all killed, and B0 passes. The other agent's files were not touched. The CHANGELOG and README edits were small Edit-tool replacements of the push-hold text only.

Files: `plumb/hooks/charter-gate.sh`, `scripts/test_charter_gate.py`, `scripts/mutate_hooks.py`, `README.md` (hook section :41, :90, :97, :134, :137, :141, :145-150, :153-154), `plumb/CHANGELOG.md` (the Security push-hold bullet).

How old runs were made: `git archive fabec54 | tar -x -C /tmp/r11fix/old`, then the new `scripts/test_charter_gate.py` was copied in.
- `/tmp/r11fix/old_tcg.txt`: Ran 39, FAILED (failures=40). Many of these are only the changed note wording.
- `/tmp/r11fix/old2_tcg.txt`: the same, with fabec54's note wording changed to the new wording by sed, so each failure is behaviour. Ran 39, FAILED (failures=13). The failures are listed per finding below.
- The probes are r11-sec's, `cd /tmp/r11sec/bin && python3 <probe>.py`. They now run against the working tree.

## 1. (sec 1) A read hold lifted every later push

- **Change:** charter-gate.sh:434-436. The hold's checksum is now `printf '%s\n' "$found" "$command" | cksum`, so a read hold lets through only the same call.
- **Test:** `test_holds_every_push_while_an_unpushed_local_commit_adds_a_credential` (test_charter_gate.py:455-459). `held_then_lifted("git push -u origin main")` now returns its transcript. After that transcript, `git push -u origin side` must still be held at `settings.py:1`. `held_then_lifted` (:600-614) now returns `after`.
- **Old:** old2_tcg.txt, at test_charter_gate.py:459: `AssertionError: 'settings.py:1' not found in ''`. The later push passed.
- **New:** passes. `p1_lift.py` gives T1 held, T2 (same call) PASS, and T3 `git push -u origin side` **held**. Before the fix, T3 was PASS.
- **Mutant:** G52 (`"$found" | cksum`) is killed by that test.

## 2. (sec 2) Count in the keyed text; a 100-commit cap; "unpushed" wording

- **Change:** charter-gate.sh:405-418.
  - The `rev-list --count` and `--max-count=100` lines are gone.
  - `git log` streams into an awk (:416-417) that stops after 32 MB of diff (`n > 33554432`). Past that, it prints `unread\tcommits past the newest 32 MB of diff it reads`. That text holds no count, so the unread hold, already keyed on the command, holds once per command.
  - The note (:436, :438) now reads "a local commit no remote-tracking branch holds adds what looks like a credential … it may be on a ref this push doesn't send … take it out of those commits first". "unpushed" is gone from both the note and the reason.
- **Why 32 MB**, measured with `p8_perf.py`, each push call timed twice:

  | Bound | 94 MB import (88.7 MB diff) | 320 MB lockfile series |
  |---|---|---|
  | 8 MB | 0.56 s held | 0.52 s held |
  | 32 MB | 1.34 s / 1.49 s held | 1.24 s held |
  | 64 MB | 2.73 s / 2.39 s held | 2.58 s held |
  | 96 MB | 3.54 s / 3.35 s PASS (read whole) | 3.54 s held |

  - Before the fix: 3.3 s for the import, and 10.7 s / 11.2 s for the lockfile series.
  - 32 MB keeps the worst case near 1.3 s on this 4-core container. A 94 MB import is held once as unread.
  - `p8_perf.py many 20000` (20,000 small commits, read whole): 1.22 s / 1.26 s, PASS.
- **Tests:**
  - `test_reads_many_small_commits_whole_and_holds_once_past_its_bound_on_diff` (:520) replaces `test_holds_once_a_push_of_more_commits_than_it_reads`:
    - 110 small, partly tagged commits with the key in the oldest: the hold names `settings.py:1`.
    - 110 small commits (the p3 and p4 shapes): PASS.
    - A 34 MB commit: held once as "past the newest 32 MB of diff it reads", then lifted when the same call is made again. After a new commit, the same call is still lifted.
  - `test_names_a_pushed_commit_no_remote_tracking_branch_holds_as_such` (:564), the p5 shape: a `--depth 1 -b main` clone, a fixture pushed on `feat`, then a new commit. The note says "a local commit no remote-tracking branch holds" and has no "unpushed".
- **Old:**
  - old2_tcg.txt, at :547: `'settings.py:1' not found in "…(11 of them past the newest 100 it reads)…"`.
  - old_tcg.txt (pure fabec54), at :583: `'unpushed' unexpectedly found`. In old2 that assertion fails too, on the reason's "unpushed commits".
- **New:** all pass. Probes:
  - `p3_clone.py`: `fresh clone, first push | git push -u origin fix | PASS`. Before: held, "31 of them past the newest 100". The probe then stops with a TypeError, because it expected a hold.
  - `p4_squash.py`: `git push -u origin feat-new | PASS`. Before: held, "11 of them past the newest 100".
  - `p5_single.py`: still held once per push command, by design. Its wording is now "a local commit no remote-tracking branch holds".
- **Mutant:** G55 (bound ×10) is killed by the test.

## 3. (pe 2) Notes, the stash, and other worktrees' HEADs

- **Change:** charter-gate.sh:414-415 scans `--all --not --remotes --glob=refs/prefetch/`.
  - `--all` covers every ref (refs/notes, refs/stash, tags, refs/original…) and each worktree's HEAD. Checked on git 2.43.0: in /tmp/wtt, `git log --oneline --all` lists another worktree's detached commit `wtonly`.
  - `--glob=refs/prefetch/` on the negative side counts what `git maintenance` prefetched from a remote as sent. Without it, `--all` would read upstream commits that aren't yet on a tracking branch (Scalar prefetches hourly).
  - The old `HEAD --branches --tags` set and its `rev-parse HEAD` line are removed.
- **Tests:**
  - `test_reads_every_ref_and_worktree_head_the_stash_and_notes_too` (:687) replaces `test_reads_every_branch_and_tag_never_the_stash`, which r9 sec m2 had asserted. That reversal follows the brief's choice of completeness, since the hold lifts when the same call is made again. Each case below is held, then lifted when the same call is made again:
    - a note holding a key, for `git push origin refs/notes/commits`, `git push origin 'refs/notes/*'` and `git push --mirror origin`;
    - a stash, for `git push origin refs/stash:refs/heads/x`, `git push origin 'stash@{0}:refs/heads/x'` and `git push`.
    - Another worktree's detached commit pushed by hash from the main worktree is held at `w.py:1`.
  - `test_counts_what_maintenance_prefetched_as_sent` (:726): after `git maintenance run --task=prefetch`, the key exists only in `refs/prefetch/remotes/origin/side`, and `git push` → PASS.
- **Old:** old2_tcg.txt shows 7 failures in this test: the notes cases at :704 (`'<hash>:1' not found in ''`), the stash cases at :713, and the worktree case at :724. The prefetch test passes on fabec54, which never used `--all`. It guards the new negative glob.
- **New:** both tests pass.
- **Mutants:** G51 (back to `HEAD --branches --tags`) and G57 (no prefetch glob) are both killed.

## 4. (sec 3) Submodules

- **Change:** charter-gate.sh:380-387, the function `repos()`, and :407, `repos "$r" | while … do`.
  - `repos()` prints the repository, then, where `.gitmodules` exists at its top level, each gitlink from `git ls-files -s -z` whose folder holds a `.git`. It recurses into each.
  - Each repository it prints is scanned as above, against its own remotes.
  - The scan runs whether or not the push recurses. That matches the design rule that which refs a push sends isn't worked out (config, `-c`, and the `check` and `on-demand` modes).
- **Test:** `test_reads_a_submodules_commits_a_push_can_send` (:740). A submodule at `lib/sub` holds a local key commit. Both `git push --recurse-submodules=on-demand origin main` and `git push` are held at `conf.py:1`. A clean submodule → PASS.
- **Old:** old2_tcg.txt at :752, `'conf.py:1' not found in ''`, for both commands.
- **New:** passes. `p6_sub.py`: the on-demand push is held at `conf.py:1`. Before, it was PASS.
- **Mutant:** G56 (scan `$r` only) is killed.

## 5. (sec 4) Partial clone

- **Change:** charter-gate.sh:414-417.
  - The scan's `git log` runs with `GIT_NO_LAZY_FETCH=1`.
  - Its exit status is passed into the awk as the line `exit $?`. A non-zero status prints `unread\tcommits git log could not read`, so the push is held once.
  - Version: Ubuntu's git 1:2.43.0-1ubuntu7.4 honours the variable. `/usr/share/doc/git/changelog.Debian.gz:85` says "debian/patches/CVE-2024-32465.patch: disable lazy-fetching by default". The upstream versions named in the comment and README (2.45.1, and the backports 2.44.1 down to 2.39.4) are from memory, not checked against upstream release notes. Older git ignores the variable and fetches as before.
- **Test:** `test_holds_once_where_a_partial_clone_lacks_what_it_reads_and_fetches_nothing` (:768). It is a `--filter=blob:none` clone with a key commit dated 2001, plus a fetched tag-only release commit whose blob is missing.
  - With the remote reachable: held once as "commits git log could not read", then lifted. The missing-object count is unchanged.
  - With the remote renamed away: `git push backup fix` is held as unread.
- **Old:** old2_tcg.txt at :790. The hook lazily fetched, read the key, and gave the key note in place of the unread note. The review's `p11_trunc.py` on fabec54 was PASS.
- **New:** passes. Probes:
  - `p10_partial.py`: missing blobs before 5, after 5. Before the fix: 5, then 0.
  - `p11_trunc.py`: `git push backup fix` → held (commits git log could not read). Before: PASS.
- **Cost:** a blobless clone holding a fetched tag-only commit has each new push command held once as unread.
- **Mutants:** G53 (exit status ignored) and G54 (no `GIT_NO_LAZY_FETCH`) are both killed.

## 6. Minors and README

- **m1:** README.md:154 says a credential in a commit's or a tag's message isn't read. Only the lines commits add are read.
- **m3:** item 3 now covers other worktrees' HEADs. README.md:153 narrows the gap to a commit no ref or worktree's `HEAD` holds (a deleted branch, the reflog, an older stash entry), named by hash or reflog entry (`stash@{1}`).
- **README.md:141** describes:
  - the new set (`git rev-list --all --not --remotes`) and submodules;
  - the 32 MB bound, and "another push is held again";
  - the case where no remote-tracking branch follows a pushed commit: a single-branch or shallow clone, or Gerrit's `refs/for/`. The Gerrit case is reasoned from refspec matching, not run.
- **README.md:147-148** adds two unread bullets: more than 32 MB of diff, and commits git can't read, with the old-git caveat.
- **README.md:41, :90, :97, :134, :137** say "a local commit no remote-tracking branch holds" (or the same without "local" in the :41 table) in place of "unpushed".
- **Line length:** two README sentences, and the :41 table row, were split or shortened to pass the static tier's 40-word sentence lint.
- **CHANGELOG** (the Security bullet "`hooks/charter-gate.sh` holds a `git push`…"): updated for the wording, `--all`, worktrees, submodules, the 32 MB bound, the partial clone, "another push is held again", and the unread cases.

## 7. Mutants

- `scripts/mutate_hooks.py`: G44 and G45, whose text is gone, are removed. G51 to G57 are added.
- `python3 scripts/mutate_hooks.py --only G51,G52,G53,G54,G55,G56,G57,B0 > /tmp/r11fix/mut.txt 2>&1; echo "exit=$?"` → "7 of 7 killed; 0 survived …; B0 control: passed every suite", exit=0.
- The full run (about 30 min) was not run.

## Verified

- `python3 -B scripts/test_charter_gate.py > /tmp/r11fix/new_tcg.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 40 tests … OK". The baseline on fabec54 was Ran 36, OK.
- `python3 plumb/evals/_fast/run.py --static-only > /tmp/r11fix/static.txt 2>&1; echo "exit=$?"` → exit=0, every check ok. Only the pull-request changelog check was not run, since no `--pr-title` was given.
  - An earlier run failed `scripts/test_lint_skills.py`, on three README sentences over 40 words, all in my edits. They are fixed. No failure is in another agent's files.
- `dash -n plumb/hooks/charter-gate.sh && bash -n plumb/hooks/charter-gate.sh` → ok.

## Decided

- **Submodules are always scanned,** not only when the push recurses. Working out recursion means reading `--recurse-submodules`, `-c push.recurseSubmodules` and config, which is the command parsing the design dropped. The cost is that a submodule's local fixture holds each push command once.
- **Bound of 32 MB,** from the timing table above. 96 MB would read the 94 MB import whole, but at 3.4 s.
- **The stash is read** (it reverses r9 sec m2), as the brief prefers completeness.

## Unchecked

- macOS bash 3.2, BWK awk, BSD `tr` and BSD grep. Only dash, bash 5, mawk and GNU tools exist here. The new code uses no `case` in `$()` and no multi-line `-v`. awk reads `top` through ENVIRON, and `tr '\000' '\n'` is POSIX.
- The upstream git version that first honours `GIT_NO_LAZY_FETCH`.
- Whether `--all` includes other worktrees' HEADs on git older than 2.43. That was checked only on 2.43.0.
- A submodule path holding a tab or a newline. `ls-files -z` gives it unquoted, but the awk split on tabs and the `tr` to newlines cut it, so it is misread and skipped (inferred, not run).
- A superproject reached through `--git-dir` or `GIT_DIR` (no work tree): its submodules aren't listed.
- Claude Code's hook timeout against the 1.3 s worst case.
- The full mutation run.
