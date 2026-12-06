# r11: security review of plumb's hooks (HEAD fabec54)

Four findings are material. (1) Once an agent has read a credential hold for one push, every later push in the session goes through, including one that sends the commit the hold named. (2) "No remote-tracking ref holds it" is used to mean "unpushed", but it isn't the same thing. In three ordinary repository shapes this turns into a hold on every push after each new commit, or into a note telling the agent a pushed commit is unpushed. (3) A superproject push with `--recurse-submodules=on-demand` sends submodule commits that nothing scans, and README doesn't list this case. (4) In a partial clone the scan fetches blobs from the remote, which breaks README:90's "None makes a network call". A failed `git log` also cuts the scan short without any notice. The redesign held every r10 form I tried. Tags naming trees or blobs, orphan branches, another worktree's HEAD read through `-C`, and a repo with no remote all behave as README says. The suite passes on HEAD.

Scratch work is in /tmp/r11sec. Every probe runs the hook through `scripts/test_charter_gate.py`'s `run()`, imported after `hooktest.isolate()`, with Claude Code's PreToolUse JSON (`tool_name` Bash, `tool_input.command`, `cwd`, `transcript_path`) and a transcript whose charter is loaded. The helpers are in `/tmp/r11sec/bin/lib.py`. A "read" hold is the `held_then_lifted` transcript shape: the held call, its result, and then a later assistant turn. Run each probe as `cd /tmp/r11sec/bin && python3 <probe>.py`. Tools were git 2.43.0, dash, and mawk 1.3.4.

## Material

### 1. A credential hold read for one push lifts every later push with the same matches, including one that sends the commit

- **Where:** `plumb/hooks/charter-gate.sh:421`. The hold's key is `cksum` of `$found` alone, which holds the commit hashes and file:lines. `state()` (:313-334) then lets through any call whose hold text matches.
- **Run (`p1_lift.py`):** main is pushed, and `side` holds an unpushed commit that adds an AKIA key.
  - T1: `git push origin main` → held at `settings.py:1`, "it may be on a branch this push doesn't send".
  - T2: the same call, after the hold was read → PASS. This is correct, because main doesn't carry the key.
  - T3: in a later turn, `git push -u origin side` → **PASS**. The key is then on the remote.
- **Who meets it:** any agent that does what the note says ("you have checked that this push doesn't send that commit, make the call again"), and later in the session pushes the branch that holds the commit. Working on main, then switching to the side branch and pushing it, is an ordinary sequence. The credential is published with no further hold.
- **Promise not kept:** README.md:141 says "the same call made again goes through once you have checked". In fact any call goes through. charter-gate.sh:371 says the same thing.
- **Root fix:** key the hold on the matches and the command together: `printf '%s\n' "$found" "$command" | cksum`. The commit-credit hold already keys on the message, and the unread hold on the command. The cost is that a stale fixture holds each distinct push command once.
- **Fix trial (`p1_fix.py`, against a copy with that one change at `/tmp/r11sec/fix`):** T1 held, T2 PASS, T3 **held**.
- **Authority:** README.md:32 and :141 (the same call); the charter's rule that a pushed credential counts as leaked (charter-gate.sh:363).
- **Test to add:** in `test_charter_gate.py`, add `held_then_lifted("git push origin main", …)`. Then assert that `git push origin side`, made after that transcript, is still held.

### 2. "No remote-tracking ref holds it" is not "unpushed": recurring false holds and false notes in ordinary repository shapes

- **Where:** the positive set `HEAD --branches --tags` and `--not --remotes` (:399-405). The cap line carries the count, `"%s of them past the newest 100 it reads" "$((count - 100))"` (:404), and that text is part of the hold's key (:431). Each new commit changes the text, so a hold that has been read never lifts the next push.
- **Run (a), `p4_squash.py`, squash-merge with pruned branches:**
  - Setup: eleven feature branches of 10 commits each. Each was pushed, squash-merged on the host and deleted there, then `git fetch --prune` ran. The local branches were kept, as git leaves them.
  - Result: 110 commits are "unpushed" by the hook's rule. `git push -u origin feat-new` → held: "the check can't read every commit it may send (11 of them past the newest 100 it reads)".
  - Who meets it: GitHub and GitLab squash or rebase merges with branch auto-delete and `fetch.prune` are a common default. No branch is pushed unsafely here.
- **Run (b), `p3_clone.py`, a fresh clone whose upstream tags commits no branch holds:**
  - Setup: release commits made on a detached HEAD and tagged, or release branches deleted after tagging. The clone copies all 130 tags.
  - Result: `git push -u origin fix` → held, "31 of them past the newest 100".
  - Read, then the same push → PASS.
  - After one more commit, `git push` → held, "32 of them…". The first command text → held again, "32 of them…".
  - Who meets it: anyone working on such a project. Every push after every commit is held once, for commits that came from the remote itself.
- **Run (c), `p5_single.py`, a `--depth 1` clone:**
  - Setup: the clone's fetch refspec is `+refs/heads/main:refs/remotes/origin/main`, as CI and sandbox clones have. After `git push -u origin feat`, the refs under refs/remotes are still only `origin/HEAD` and `origin/main`.
  - Result: a commit already on the remote, with a test fixture shaped like a key, is held again on the next `git push`. The note calls it "an unpushed local commit" and says to "take it out of the unpushed commits". It holds once per session. Its commits also grow toward the cap of (a).
  - Gerrit's `refs/for/*` pushes leave no tracking ref in the same way. That is inferred, not run.
- **Promise not kept:** README.md:32 says "a hold never stops work outside plumb's scope, but each one costs a model turn" (one turn), and :141 says "holds the push once". In (a) and (b) the hold comes back on every push after a commit.
- **Root fix:**
  - Take the count out of the keyed text, so the cap holds once per push command and not once per new commit.
  - Trial (`p3_fix.py`, the same copy with "more than the newest 100 it reads"): after a new commit, the first command made again → PASS, and only a new command text is held.
  - Better: bound the scan by diff bytes rather than by 100 commits. The 110 small stale commits in (a) are 13 KB of diff (`p8_perf.py many`: 20,000 commits, 13,360 bytes for the newest 100). They would be read in full and not held at all.
  - For (c), the note should say "a local commit no remote-tracking branch holds", not "unpushed" (text fix at :421 and :423).
- **Authority:** README.md:32 and :141. The brief's criterion: no false hold on ordinary legitimate work.

### 3. A push with `--recurse-submodules=on-demand` sends submodule commits unscanned; README doesn't list it

- **Where:** the scan reads only `$r`, the superproject (:398-405). README.md:148-153 ("What it can't see") has no submodule line. `grep -n -i submodul README.md plumb/README.md` finds nothing.
- **Run (`p6_sub.py`):** the superproject is on main, and its submodule `sub` holds an unpushed commit adding an AKIA key.
  - Control: `cd sub && git push origin main` → held at `conf.py:1`.
  - `git push --recurse-submodules=on-demand origin main` from the superproject → **PASS**. The real push then put the key on the submodule's remote ("submodule remote now holds the key: True").
  - With `push.recurseSubmodules=on-demand` in config, a plain `git push` does the same. That follows from git's documented setting and was not run.
- **Who meets it:** projects that use submodules with on-demand push, which is the documented way to keep a superproject's pointers pushable.
- **Root fix:** in the scan, list the populated submodules (`git -C "$r" ls-files -s | awk '$1 == 160000 { print $4 }'`, each with a `.git`). Scan each one as `$r` is scanned, recursively, and treat one that can't be read as unread. At the least, add the case to README.md:148-153.
- **Authority:** README.md:143 ("It reads the repository the push runs in"), whose limits list is meant to be complete, and the brief's criterion of a README that is honest about limits.

### 4. In a partial clone the scan fetches from the remote, and a failed `git log` cuts the scan short without notice

- **Where:** `git -C "$r" log … -p … 2>/dev/null` (:405). Its exit status is never checked.
- **Run (`p10_partial.py`):** a `--filter=blob:none` clone of an upstream with tag-only release commits (as in 2b). Missing blobs before the hook: 5. `git push -u origin fix` → PASS. Missing blobs after the hook alone ran: **0**. The hook fetched them from the remote.
- **Run (`p11_trunc.py`):**
  - Setup: the same clone shape. The unpushed key commit `7a586d6` is older than a fetched tag-only commit `42589d2`. The promisor remote is unreachable, and the push goes to a second remote, `backup`.
  - Result: `git push backup fix` → **PASS**.
  - Cause: `git -C <clone> log --max-count=100 -p --cc -U0 … --not --remotes` → `exit=128`, 0 commits printed, "fatal: … does not appear to be a git repository". The key commit was never read.
- **Who meets it:** large repositories cloned blobless (`--filter=blob:none`, Scalar). Each push makes a fetch round trip. It can stall on an SSH or credential prompt, which a hook can't answer. Where that fetch fails, the scan is empty and the push passes.
- **Root fix:**
  - Run the scan's git calls with `GIT_NO_LAZY_FETCH=1`. Trial: with it set in the hook's environment, missing stayed at 5, and the key on a newer local commit was still held. I recall git documenting this variable from 2.44, but the 2.43.0 here honoured it. That version claim is unchecked.
  - On a non-zero exit from `git log`, print `unread\tcommits it can't read (<repo>)`, so a failure holds once instead of passing.
- **Authority:** README.md:90 ("None makes a network call"); charter rule 11 (never swallow an error).

## Minor

- **m1. Commit and tag messages aren't read** (`--format='commit %h'`, :405).
  - `p9_msg.py`: a key in an unpushed commit's subject (`git push origin main`) → PASS. A key in an annotated tag's message (`git push origin v1`) → PASS.
  - README.md:134 says "adds what looks like a credential" and never says the message is outside that. Fix: add `%B` (and, for tags, `git for-each-ref --format='%(contents)'` over the unpushed tags) to what is matched, or state the limit.
- **m2. No byte bound on the scan, and the whole diff is held in a shell variable** (`scan=$(…)`, then `printf` twice, :381-417).
  - `p8_perf.py lock`: 100 unpushed commits, each rewriting a 1.5 MB lockfile, give 320 MB of diff. Each push call takes **10.7 s and 11.2 s** (`git log` alone 2.4 s, the awk 0.9 s; the rest is the shell variable and grep).
  - `p8_perf.py import 100`: a first push of one 94 MB import commit takes 3.3 s.
  - The time grows with the size of the diff, and each later push pays it again. The byte bound in fix 2 also fixes this. Streaming once through awk, rather than holding `$scan`, would cut the memory to about a third.
- **m3. "`HEAD`" in README.md:141 and :151 means this worktree's HEAD only.**
  - `p7_misc.py` W2: from the main worktree, `git push origin <hash>:refs/heads/x` sends another worktree's detached commit → PASS. The hash case is documented.
  - W1: `git -C <wt> push origin HEAD:refs/heads/x` → held, correctly.
  - Text fix for :151: "a commit no branch, tag or this worktree's `HEAD` holds (a stash, a deleted branch, the reflog, another worktree's detached `HEAD`) …" (text fix).
- **m4. A commit only under `refs/notes` or another custom ref namespace** is outside `--branches --tags`. A push that names that ref (`git push origin refs/notes/*`) isn't read, and README's limit names only "by its hash". This is inferred from :399, not run, and rare.

## Checked and sound

- `p2_tags.py`: a lightweight tag naming a tree (as linux's `v2.6.11-tree`) and an annotated tag naming a blob leave `rev-list` at exit 0. The key on `side` is still held.
- `p7_misc.py`:
  - An orphan `gh-pages` branch holding a key → held.
  - With no remote at all, a clean push to a path → PASS, and the same push with a key → held.
  - A remote with its fetch refspec unset, clean → PASS.
- r10-pe finding 1's forms are covered by `test_holds_every_push_while_an_unpushed_local_commit_adds_a_credential`. Of all the reviews, r10-pe finding 1 alone was in scope here.
- Portability, by reading :373-436. No `case` sits inside `$()`; `kind()`'s `case` is in a function body. `awk -F '\t'`, `IFS="$(printf '\t')"`, `$((…))`, `set --`, and `match()`/`RLENGTH` are POSIX and BWK-safe. No `-v` value spans lines, and no GNU-only sed flag is used.
- `for f in plumb/hooks/*.sh; do dash -n $f || echo "BAD $f"; done` → no output.
- `python3 -B scripts/test_charter_gate.py > /tmp/r11sec/tcg.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 36 tests … OK".
- Dropped as raised and fixed, or documented:
  - another remote's tracking refs counting as sent (README:152);
  - a commit named by hash (:151);
  - one call that commits and pushes, held once and then lifted (:145);
  - pull or fetch from a path or URL (:146);
  - aliases, scripts and connectors (:149);
  - the shapes the credential list misses (:155);
  - every r9-sec-sre and r10-pe item marked fixed in r10-fixes-hooks.

## Unchecked

- macOS bash 3.2, BWK awk and BSD sed and grep were not run; only GNU tools, mawk and dash exist here. The `\b` in the CREDIT pattern under BSD `grep -E` is unchanged from earlier rounds and was not re-judged.
- Codex and Copilot were not run.
- Claude Code's hook timeout, which decides whether 2's and m2's slow scans are cut off and let through, was not looked up.
- `GIT_NO_LAZY_FETCH`'s first git version was not checked.
- Fixes 1 and 2 were tried only with the probe scripts. Neither the full suite nor `mutate_hooks.py` was run against them.
- The other hooks (check-commit.sh, after-push.sh, check-reply.sh, session-start.sh, user-prompt.sh, subagent-start.sh, menu.sh, loaded.sh) were read only where they meet the push scan. Their new probes were not run.
