# r6 fixes: hooks (charter-gate, check-reply, check-commit, session-start, rules, review-state)

All six material findings (sec M1 to M4, pe 1 and 2) and five minors (sec m1, m5, m7 in part, m8; pe MultiEdit, submodule records, branch subfolders) are fixed in the working tree on top of 1ee53d7, uncommitted. Each has a test that fails on 1ee53d7's hooks and passes now. `python3 plumb/evals/_fast/run.py --static-only` exits 0 with 22 of 22 checks ok.

How old and new were compared: 1ee53d7's `plumb/` was extracted to `/tmp/r6fix/plumb` (`git archive 1ee53d7 plumb | tar -x -C /tmp/r6fix`). The new test files were copied to `/tmp/r6fix/scripts/`, where their `../plumb` resolves to the old hooks. The reviewer's drivers (`/tmp/r6sec.w5PN/{h,p2,p4,p5}.py`) were run with `HOOK=` set to each version. My own drivers are in `/tmp/r6fix/drv/`.

## Design choice for the word reader (M1, M2)

Three raw-text regexes decided "is a commit", "is a push" and "commits and pushes" (old charter-gate.sh:295, :324, :327). I deleted them as deciders. The word reader is now the only authority, and the shell reads its output:
- The reader already resolves each git call's subcommand past `-C`, `-c` and `--git-dir` (`gitcall`).
- In `mode=targets` it now prints `commit<TAB><sub>` for commit, merge, cherry-pick, revert or am, and `push<TAB>` for push.
- The raw regex stays only as a cheap prefilter (charter-gate.sh:296). A Bash call goes on only if the reader printed `commit<TAB>commit`, `push` or `?` (:298).

The "no git push the check could read" hold now fires only where the text names `git … push` and the reader found no git call at all and no quoted data naming one (:276).

This is fewer moving parts than patching the regexes, and it makes false holds structurally impossible for any git subcommand other than push. The cost is about 58 net added lines in charter-gate.sh (95+/37−), about 15 of them comments. The additions go to command substitutions read in place (`closer`, `current`), `find -exec`/`script -c`/`--`, and pipe-to-shell text.

## Material

### sec M1: ordinary git commands held as pushes or commit-and-push (regression)

- **Change:**
  - plumb/hooks/charter-gate.sh:232-237: the reader records `sawgit` and prints `commit` and `push` lines.
  - :296-298: prefilter, then the reader decides.
  - :351: the credit check needs a reader `commit` line.
  - :380: the push section needs a `push` or `?` line.
  - :383: the commit-and-push hold needs both a commit and a push line.
  - :276: the no-push-read line.
- **Test:**
  - scripts/test_charter_gate.py `test_reads_only_a_git_call_whose_subcommand_pushes_or_commits`.
  - Plus `git grep -n push` with no charter loaded, in `test_holds_the_first_edit_or_commit_until_the_charter_is_loaded`, which must not be held.
- **Runs** (`/tmp/r6fix/drv/m.py` and the reviewer's `p2.py`, cwd `/tmp/r6sec.w5PN/clean`):
  ```
  OLD git grep -n push / git log -S push / git log --grep push / git stash push -m wip / git branch push /
      git rm -r push / git help push → "plumb held this push …(no git push the check could read in it)"
  OLD git commit -m "fix: push" (and "feat: add push notifications", "fix(ci): retry push on 503",
      "docs: explain git push --force", commit -F - heredoc "push notifications") → "it commits and pushes in one call"
  NEW each of those → PASS
  NEW git push origin side → still held: "a commit it sends adds what looks like a credential, at f5d2ae0 t.py:1"
  ```
- The reviewer's 33 credential forms (`p5.py`) are all still held. Three changed reason from the credential to "unread", as listed under m7 below.

### sec M2: push after a HEAD-moving call scanned against the old HEAD; `$(...)` split the ref word

- **Change:**
  - charter-gate.sh:235 sets `moved` after checkout, switch, reset, rebase, pull, merge, am, cherry-pick, revert, commit, worktree or stash.
  - :264 and :266: after that, a `HEAD`/`@` ref or the default prints `?	HEAD moved by an earlier git call in the command`. The push is held once as unread.
  - :101-106: `$(...)` and backticks are no longer command boundaries. Their text is enqueued as a script, and the word keeps a `$` (`closer()` at :119 finds the matching `)` past quotes).
  - :263: a ref holding `$` or a backtick prints `?	a ref given by a variable or a command's output`.
- **Test:** `test_holds_once_a_push_whose_head_moved_earlier_in_the_command`.
- **Runs:**
  ```
  OLD git switch side && git push                         → PASS
  OLD git checkout side; git push -u origin HEAD          → PASS
  OLD git push origin $(git rev-parse --abbrev-ref @{-1}) → PASS
  OLD git push origin $(echo side) / `echo side`          → PASS
  NEW git switch side && git push                         → held: "…(HEAD moved by an earlier git call in the command)…"
  NEW git checkout side; git push -u origin HEAD          → same hold
  NEW git push origin $(…@{-1}) / $(echo side) / `echo side` → held: "…(a ref given by a variable or a command's output)…"
  NEW git push && git checkout side                       → PASS (push before the move)
  ```
- **Limit:** the order is exact within one script. Across a script handed to a shell (`sh -c '…'`) and the outer command, a move inside the handed script after the outer push is still counted as before it. That can over-hold, never under-hold. The reverse, `sh -c 'git checkout x'; git push`, is not caught, because handed scripts are read after the outer command. This is noted under Unchecked.

### sec M3: over 100 unpushed commits, an older credential passed silently

- **Change:** charter-gate.sh:426-427. `git rev-list --count $revs --not --remotes` runs first. Above 100, it prints `unread	<n> of them past the newest 100 it reads`, and the newest 100 are still scanned (:428).
- **Test:** `test_holds_once_a_push_of_more_commits_than_it_reads` (a key in commit 1 of 101, empty remote).
- **Runs** (`/tmp/r6fix/drv/m3.py`, `/tmp/r6sec.w5PN/cap`):
  ```
  OLD git push -u origin main → PASS
  NEW git push -u origin main → held: "the check can't tell which repository or commits it sends (1 of them past the newest 100 it reads), so nothing has read them for a credential."
  ```
- **README:** "at most 100 a repository" now says "the newest 100 a repository; where there are more, it holds the push once, naming how many it didn't read".

### sec M4: any prompt mentioning "no review" turned the review check off

- **Change:** plumb/hooks/check-reply.sh:163-165 defines `SKIP`, used at :173. It matches only where a sentence opens with the instruction. A sentence opens at the prompt's start, a newline, `. ! ? ; :`, or a clause after `, and|then|but|so`, with an optional `please`. The instruction is one of:
  - `skip`, `don't` or `do not` `run|start|do|want|need`, `no need for|to`, or `without`, then (a|an|the|any) (independent) review(er);
  - `no (independent) review(er) (is) needed`.
  
  Bare "no review" and "without review" anywhere are dropped.
- **Test:** test_check_reply.py, in `test_reads_agents_off_and_attribution_keep_…`: the reviewer's four prompts plus "Why did you skip the review?" must block, and four instruction forms must turn the check off. The existing "Fix the rounding, and skip the review this time." still turns it off.
- **Runs** (`/tmp/r6fix/drv/m4r.py`, the reviewer's sk.py setup):
  ```
  prompt                                                          OLD               NEW
  Fix the rounding.                                               block             block
  Why is there no review on PR 12? Fix the rounding.              review off        block
  Address the review comments; the bot left no review summary.   review off        block
  Fix the rounding without review delays, it's urgent            review off        block
  Some PRs merged with no review last week; fix the rounding.    review off        block
  Why did you skip the review?                                    review off        block
  Fix it; no need to review it.                                   block             review off
  Fix the rounding, and skip the review this time. / Skip the review. / Fix it. No review needed. /
  Fix it. Don't run the reviewer. / Please skip the review. / Without a review this time.   review off  review off
  ```
- **README:** README.md's check-reply bullets list the forms, and that a prompt that only mentions a review leaves the check on.

### pe 1: review-state.sh --hunks from a subfolder judged HEAD's tree

- **Change:**
  - plumb/skills/plumb-build/review-state.sh:20 makes the patch path absolute.
  - :30, :32 and :38 run both `git apply` calls from `git rev-parse --show-toplevel`.
- **Test:** test_review_state.py `test_hunks_apply_from_a_subfolder_too`, with the patch named by its full path and relative to `sub/`.
- **Runs:**
  - Test file: old → `FAILED (errors=2)`, new → `OK`.
  - Hand-written hunk patch (no `diff --git` header): old exits 1 with "does not apply to HEAD".
  - Scratch repository `/tmp/r6fix/ss/rs`, from `sub/`:
  ```
  OLD sh review-state.sh --hunks /tmp/r6fix/ss/rs.patch   (git diff output) → exit 0, Judge: 57f7c6e…, git show --stat lists no file
  NEW same                                                → exit 0, Judge: 0f501da…, " f | 1 +"
  OLD hand-written hunk patch → "error: sub/f: does not exist in index … does not apply to HEAD", exit 1
  NEW same → Judge: 3517ca4…, exit 0
  ```

### pe 2: records made under umask 002 skipped silently; only the root folder checked

- **Change:**
  - plumb/skills/plumb/record.md:13 (new bullet): in either place, the `plumb` folder, its folders and the record are made under `umask 077` (folders 0700). A later session reads no record from a folder another user or group could write, and names that folder. The fallback bullet (:12) loses its own umask sentence, now covered by :13.
  - plumb/hooks/session-start.sh:43-44: `own()` checks every entry under the root (`find "$1" ! -type l \( -perm -0020 -o -perm -0002 \)`), not only the root.
  - :66-68 and :80-84: each root that exists but fails `own()` is named in one line. The line says why the folder was skipped and that `chmod -R go-w` makes it readable if every record in it is the operator's.
- **Test:** test_session_start.py `test_names_a_record_folder_it_skips_as_one_made_under_umask_002`. A record is made under `umask 002`, then the root is chmod'ed, then only the branch folder is made 0775.
- **Runs:**
  - Test file: old → `FAILED (failures=1)`, new → `OK`.
  - Scratch `/tmp/r6fix/ss/r`:
  ```
  OLD (umask 002 record) → reminder ends with the skill map, nothing about records
  NEW                     → "plumb read no record in .git/plumb: it, or a folder or file in it, is a link, not the operator's, or writable by a group or other user, …"
  NEW after chmod -R go-w → "- .git/plumb/feat/2026-12-06T10-00Z, branch feat:" with both lines
  NEW only feat/ 0775     → skip line again (OLD listed the record: it checked the root only)
  ```

## Minors

- **sec m1** (reviewer and auditor refusals). Change in charter-gate.sh:
  - :206-212: `-c` (shells and `script`) takes the first word after its options, past `--`.
  - :213-215: `find -exec/-execdir/-ok/-okdir … ;|+` is read as a command, each word re-quoted by `quote()` (:55).
  - :219-222: quoted text naming a push or curl, wget, gh or glab is kept, with `\n` read as a newline. It is read as a script where the command holds a shell word (`| bash`), and is data otherwise.
  - :174-181: `gh api graphql` with a `query=` field that starts `query` or `{` and names no `mutation` counts as a read; `-F query=@file`, a mutation, or text naming one still sends.
  - :187: `gh browse` is a read.
  
  Test: `test_refuses_the_reviewer_and_auditor_a_command_that_sends` has new sends and reads.
  ```
                                               OLD       NEW
  bash -c -- 'git push'                        PASS      REFUSED
  printf 'git push\n' | bash                   PASS      REFUSED
  script -qc 'git push' /dev/null              PASS      REFUSED
  find . -exec curl {} \;                      PASS      REFUSED
  gh api graphql -f query='query{viewer{login}}'  REFUSED  PASS
  gh browse                                    REFUSED   PASS
  gh api graphql mutation / -F query=@f / query+mutation with operationName   REFUSED  REFUSED
  printf 'git push\n' (no shell), grep -rn 'git push' .   PASS  PASS
  ```
  The reviewer's 89-form `p4.py`: old and new differ only in those 6 lines.
- **sec m5** (check-commit's "hands a commit" on a script written). Change: plumb/hooks/check-commit.sh:206-216. The `-m` messages that decide a handed commit are read from the command without the body of a here-document that `cat` or `tee` writes to a file.
  - Not the word reader: check-commit's handed note exists for text given to another program, such as `ssh host "git commit …"` and `mb run <<EOF`. The reader treats that text as data, so using it would drop the three tested handed cases.
  - Test: `test_checks_a_commit_handed_to_another_program_by_its_text` gains two cases.
  - Old → `FAILED (failures=2)`, each printing the hands-a-commit note; new → `OK`.
  - This session's installed plumb printed the same note on each of my own `cat > x.py <<'EOF'` commands.
  - A heredoc fed to an interpreter (`python3 - <<EOF`) is still treated as handed.
- **pe MultiEdit.** Change: hooks.json:35 adds `MultiEdit`. charter-gate.sh:299 adds `*'"MultiEdit"'` to the case; without it the hook would have exited 0 even once the matcher sent it.
  - Tests: `test_hooks_json_sends_each_tool_the_gate_reads`, and the MultiEdit case in `test_holds_the_first_edit_…`. Both fail on old.
- **pe submodule records.** Change: charter-gate.sh:474 adds `*/.git/modules/*/plumb/*`.
  - Test: a third path in `test_holds_a_write_to_the_record_in_either_place…`. It errors on old, because the hook doesn't hold.
- **pe branch subfolders:** fixed by pe 2's `own()`.
- **sec m8.** Change: plumb/hooks/rules.sh:29-32 now states the trust. The remote's default branch counts as last fetched, trusting whoever can push to it: on a fork the agent can push to, the agent too, and a local `update-ref` moves the tracking ref. plumb/README.md:136 says "as last fetched" and names the fork case; its lead-in now reads "where the work isn't meant to write it". There is no behaviour change and so no test.
- **sec m7 (in part).** Because `$(...)` is now read in place, it was cheap to read `$(git branch --show-current)`, `$(git rev-parse --abbrev-ref HEAD)` and `$(git symbolic-ref --short HEAD)`, quoted or not, as `HEAD` (charter-gate.sh:57, :104, :262).
  - Test: two cases at the end of the M2 test.
  - `p5.py`: `git push origin "$(git rev-parse --abbrev-ref HEAD)"` went from an unread hold to the credential hold. The unquoted `$(...)` and backtick forms were a credential hold before only by accident: the split command fell to `--default`. They keep the credential hold, now by design. `b=$(git branch --show-current); git push origin "$b"`, `$BRANCH` and `for` loops are held once as unread as before, with the new reason text "a ref given by a variable or a command's output".

## Docs and changelog

- README.md (small edits; the other agent reworded some of them since):
  - :59-61: the refusal list adds `script -c`, `find -exec`, piped into a shell, `gh browse` and a GraphQL query.
  - :110: session-start reads nothing that anyone else can write, and names a skipped folder.
  - :135: what a commit or push is.
  - :141: the newest 100.
  - :146-148: unread causes, including HEAD moved, and `$(...)` with the two forms read as HEAD.
  - The check-reply bullet: the skip-the-review forms.
- plumb/README.md:136: the default-branch trust.
- plumb/CHANGELOG.md: under Unreleased, Security has 6 lines (M4, M2 and m7, M3, m1, MultiEdit and submodule, pe 2) and Fixed has 4 (pe 1, M1, m5, m8).

## Checks

- `python3 plumb/evals/_fast/run.py --static-only` → exit 0, 22 of 22 `ok`. Log: /tmp/r6fix/static.log.
- New hooks: test_charter_gate 29 OK, test_check_commit 42 OK, test_check_reply 28 OK, test_review_state 7 OK, test_session_start 13 OK.
- Old hooks with the new tests (/tmp/r6fix/scripts):
  - charter_gate: FAILED (failures=30, errors=1);
  - check_commit: FAILED (failures=2);
  - check_reply: FAILED (failures=6);
  - review_state: FAILED (errors=2);
  - session_start: FAILED (failures=1).
- dash and `bash --posix` (`/tmp/r6fix/drv/posix.py`, `shells.py`): identical results on 7 probes (M1, M2, credential, `sh -c`).
- Performance, mawk:
  - 200 `$(date)` assignments plus a commit: 0.18 s.
  - A 580 KB heredoc to a file: 0.97 s.
  - 100 `$(…)` in one ref: 0.16 s.
- The 64-script cap now holds only where a push is involved (charter-gate.sh:275), so a long script with many `$(...)` and a commit isn't held as an unread push.

## Not fixed, or unchecked

- **BWK awk and bash 3.2 not run.** I downloaded Debian's `original-awk` .deb into /tmp/r6fix/bwk (after an `apt-get update` in this container). Running the suites under it was refused by this session's permission check. The awk features used are all POSIX: `split`, `index`, `substr`, a local array parameter, `--depth` in a condition, and `gsub` with a plain `"\n"` replacement. `quote()` avoids backslashes in a gsub replacement. No `case` was added inside `$()`, and no multi-line `-v`.
- **Ordering across handed scripts (M2).** `sh -c 'git checkout x'; git push` is not seen as moved, because handed scripts are read after the outer command.
- **A named branch moved by an earlier call** (`git checkout side; git reset --hard X; git push origin side`) is still scanned at its pre-command commit. The brief scoped M2 to the HEAD and default refs.
- **sec m2, m3, m4, m6 were not in the brief and are unchanged:** the scan needs a transcript; `--not --remotes` covers every remote; commit messages are not scanned; there is no hook `timeout`.
- **m5 is narrow.** Only a `cat`/`tee` here-document to a file is excluded. `python3 - <<EOF` with `git commit -m` inside still gets the "hands a commit" note.
- **record.md is skill text.** The fast eval tier's `--dry-run` selects the full suite (763 owed cases), because of the concurrent docs edits. No model eval was run for the umask sentence. Its behaviour is held by the session-start test.
- **No independent review ran.** This agent has no agent-start tool; the caller runs plumb-build's step 7.
