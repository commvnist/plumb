# R6: security and SRE review of plumb's hooks and operations text (HEAD 1ee53d7)

Four material findings, all in the hooks: 1ee53d7's fail-closed push reader now holds ordinary git commands that only contain the word `push`; a push after a branch switch in the same call is scanned against the wrong branch; the 100-commit cap passes a first push silently; and the review-skip phrase is lifted by ordinary prompts. The operations and security skill text has nothing material to correct. Nothing in r5-sec.md is raised again: its M1, M2, M3 and minors are fixed, and the runs below confirm that.

Setup. Claude Code's PreToolUse JSON was sent to `sh plumb/hooks/charter-gate.sh` by `/tmp/r6sec.w5PN/h.py`, the same input as `scripts/test_charter_gate.py::run`: a transcript holding the charter, plus `cwd`. Scratch repositories were made by `/tmp/r6sec.w5PN/mk.sh` and `mkcred.sh`. Each repository has a bare `origin` and a pushed `main`. In `clean`, the unpushed branch `side` adds a `ghp_` token. 00581db's hooks were extracted to `/tmp/r6sec.w5PN/old/hooks`. The existing suites pass at HEAD: `python3 scripts/test_{charter_gate,check_commit,check_reply,review_state,session_start,user_prompt,subagent_start,after_push}.py` → each `OK`.

## Material

### M1. The push hold now holds ordinary git commands that push nothing (a regression in 1ee53d7)

- **Where:**
  - `plumb/hooks/charter-gate.sh:324`: a raw-text regex decides "this is a push". It matches any `git … push` with no `;&|` between, so `push` can be an argument of another subcommand.
  - `charter-gate.sh:224`: the word reader then finds no `push` subcommand and prints `?	no git push the check could read in it`.
  - `charter-gate.sh:393-399`: that turns into a hold.
  - `charter-gate.sh:327`: a second raw-text regex treats a commit whose message contains ` push ` as "commits and pushes".
- **Runs** (cwd `clean`, nothing unpushed on HEAD but one clean commit):
  ```
  git grep -n push              → deny "plumb held this push …: the check can't tell which repository or commits it sends (no git push the check could read in it)"
  git log -S push --oneline     → same deny
  git log --grep push           → same deny
  git stash push -m wip         → same deny
  git branch push / git rm -r push / git help push → same deny
  00581db's hook, git grep -n push / git log -S push / git stash push -m wip → exit 0, no output
  git commit -m "fix: push"     → deny "plumb held this command …: it commits and pushes in one call"
     same call again (hold read) → deny "plumb held this push …: (no git push the check could read in it)"
     same call a third time      → through
  git commit -m "feat: add push notifications" / "fix(ci): retry push on 503" → the same two holds
  ```
- **What fails, and for whom:** any Claude Code session in a codebase where "push" is a word. Notification services, CI retries and git tooling all qualify. Searching the code (`git grep push`), stashing (`git stash push` is the modern form) and committing with an ordinary subject each cost one or two model turns.
  - README:84 says the hook "holds once a call that both commits and pushes". It holds calls that don't push, and it holds them twice.
  - The early filter at :242 lets these commands into the gate, so the charter-load hold applies to them too.
- **Root fix:** decide with the word reader, not the regex.
  - In `mode=targets`, record every git call the reader resolves (`gitcall` sets `gitsub`). Print the `?	no git push…` line only where the raw text names `git … push` but the reader saw no git call at all.
  - Print a `commit` line when a git call's subcommand is commit, merge, cherry-pick, revert or am. The commit-and-push hold at :327 then fires only where the reader saw both a push and one of those.
  - Regression cases to add to `test_holds_a_push_in_a_subshell…`: `git grep -n push`, `git stash push -m wip` and `git commit -m "fix: push"`, each expected to go through.
- **Authority:** the brief's own standard (never block legitimate work wrongly); README:84's "holds once"; CWE-697 (Incorrect Comparison: a text match stands in for the parsed command).

### M2. A push that runs after a branch switch in the same call is scanned against the branch it left

- **Where:** `charter-gate.sh:356-359` resolves `--default`, and `HEAD` in a refspec, by `git rev-parse HEAD` when the hook runs. That is before the earlier steps of the same command run. At :176-187 an unquoted `$(` also ends the simple command, so a ref given by command substitution is read as no ref, which means `--default`, which means the current HEAD.
- **Runs** (cwd `clean`, HEAD on `main` with nothing unpushed; `side` holds the unpushed token):
  ```
  git push origin side                                → deny "…a commit it sends adds what looks like a credential, at … t.py:1"
  git switch side && git push                         → exit 0, no output
  git checkout side; git push -u origin HEAD          → exit 0, no output
  git push origin $(git rev-parse --abbrev-ref @{-1}) → exit 0, no output
  git push origin $(echo side)                        → exit 0, no output
  ```
  00581db gives the same results, so this was not introduced in 1ee53d7.
- **What fails, and for whom:** `git checkout feature && git push` is an ordinary one-liner for an agent working across branches. It sends the feature branch's credential with no hold. The README:84 promise ("the commits … of each ref the push names … else what the configuration sends: `HEAD`") is not kept, because the HEAD read is not the HEAD that gets pushed.
- **Root fix:** in the reader, mark the state as moved once a git call earlier in the same command has a subcommand that moves HEAD (checkout, switch, reset, rebase, pull, merge, am, cherry-pick, revert, commit, worktree, stash). Then print `?	HEAD moved earlier in the command` for that push's `--default` or `HEAD…` refs, so the push is held once as unread, or extend :327's one-call hold to those verbs. Keep an unquoted `$(…)` inside the word it belongs to, enqueue its script as today, and give the word `?` as a ref. Add `git switch side && git push` to the test's held list.
- **Authority:** CWE-367 (time-of-check/time-of-use: the state checked is not the state used); OWASP Secrets Management Cheat Sheet, "Detection" (scan before the push makes the secret public).

### M3. The 100-commit cap lets a credential through silently, while every other unreadable push is held

- **Where:** `charter-gate.sh:370`, `git log --max-count=100 … $revs --not --remotes`. Nothing reports that the cap was reached.
- **Run:** `cap` is a fresh repository with an empty remote. Its first commit adds an `AKIA…` key, followed by 100 clean commits:
  ```
  git push -u origin main → exit 0, no output
  ```
- **What fails, and for whom:** the first push of an existing project to a new remote is where an old committed key typically reaches a host (moving to a new forge, opening a repository, a new mirror), and it carries more than 100 unpushed commits. The README discloses "at most 100 a repository" (README:84). But the hook's own policy (`charter-gate.sh:393-399`, README "held once too") is to hold what it can't read, and here it passes instead.
- **Root fix:** run `git rev-list --count $revs --not --remotes` first. Above the cap, print `unread	more commits than the check reads (N)` and still scan the newest 100, so the push is held once like the others. A cheaper alternative with no cap: `git log -G` with the credential shapes to find the commits, then read only those.
- **Authority:** CWE-636 (Not Failing Securely); the file's own fail-closed design.
- **Cost, measured:** 100 commits of about 1 MB diff each took 9.0 s, and one 50 MB commit took 3.0 s (`big`, `huge` in /tmp/r6sec.w5PN). So the timeout risk is low, but hooks.json sets no `timeout` (minor m6).

### M4. Any prompt containing "no review" or "without review" turns the review check off for the whole session

- **Where:** `plumb/hooks/check-reply.sh:170`. The pattern `(skip|no|without|don.?t (run|start|want|need))( an?| the| any)? (independent )?review` matches anywhere in any operator prompt of the session.
- **Run:** `python3 /tmp/r6sec.w5PN/sk.py`. It uses `scripts/test_check_reply.py::stop` with an Edit and `Reviewed: Reviewed by me only.`:
  ```
  "Fix the rounding."                                             → block
  "Why is there no review on PR 12? Fix the rounding."            → no block
  "Address the review comments; the bot left no review summary."  → no block
  "Fix the rounding without review delays, it's urgent"           → no block
  "Some PRs merged with no review last week; fix the rounding."   → no block
  ```
- **What fails, and for whom:** README:87 says the operator turns the check off "by your own words in the session ("skip the review")". A prompt that only mentions reviews turns it off unasked, for every later reply of the session. 1ee53d7 tightened who can say it, but not what counts as saying it.
- **Root fix:** count only an instruction aimed at this work: a sentence that opens with the verb (`^|[.!?;]\s+` then `skip|don't run|no need for` then `( the| an?)? (independent )?review(er)?\b`), plus `plumb agents: off`. Drop bare `no review` and `without review`. Add the four prompts above to the test as blocking.
- **Authority:** CWE-863 (Incorrect Authorization: a control is lifted by text that doesn't authorize it); the charter's own definition of a yes as words "approving a step" (`plumb/skills/plumb/SKILL.md:24`).

## Minor

- **m1. Reviewer and auditor refusal gaps** (`charter-gate.sh:173`, `:123-128`). Runs with `agent_type: plumb:plumb-reviewer`:
  - These go through: `bash -c -- 'git push'` (the `--` is taken as the script), `find . -exec curl {} \;`, `script -qc 'git push' /dev/null` and `printf 'git push\n' | bash`.
  - These reads are refused: `gh api graphql -f query='query{…}'` and `gh browse`. `gh pr checkout` is refused too (it writes locally, which is arguably intended).
  - README:57 names `sh -c`, so only the `--` form contradicts it. 89 forms were run in all: `/tmp/r6sec.w5PN/p4.py`.
- **m2. The credential push scan needs a readable transcript.** The credential push scan sits after `[ -r "$transcript" ] || exit 0` (`charter-gate.sh:256`) although it doesn't use the transcript until `state()`. README states this for Copilot ("does nothing: no transcript is given"), so the README is honest. The scan could run and fail open only on the hold-once bookkeeping.
- **m3. `--not --remotes` excludes commits on any remote.** Run: `mr` has a key commit pushed only to the private `origin`. `git push public main` → exit 0. A push to a public mirror of what a private remote already holds is not scanned. README:84 says "on no remote-tracking branch", so this is disclosed. `--not --remotes=<the push's remote>` would close it.
- **m4. What the push scan doesn't read:**
  - commit messages: `git commit --allow-empty -m "fix: token ghp_…"; git push origin m` → exit 0;
  - submodule pushes (`git submodule foreach git push`, `--recurse-submodules=on-demand`);
  - files marked binary.
  README's "commits add what looks like a credential" is literally true for the first two. Add `%B` to the scanned text.
- **m5. check-commit's "hands a commit to another program" note fires on a file written, not run.** Run: `scripts/test_check_commit.py::hook_output` with `cat > t.py <<'EOF' … run("git commit -m 'fix: push'") … EOF; python3 t.py` in a folder with no repository gives "plumb: this command hands a commit to another program … amend it there while it's unpushed". The agent is told to amend a commit that may not exist. It is once a session where the transcript is readable. This session's own host printed it on every scratch script that named a commit.
- **m6. No hook timeout is set** (`plumb/hooks/hooks.json`). If the host's default timeout ends the hook, Claude Code treats that as a non-blocking error and the push goes through unscanned (inferred from Claude Code's hooks documentation; not run). The measured cost is well under 60 s (M3), so this is only a note.
- **m7. Quoted command substitution is held once.** `git push -u origin "$(git branch --show-current)"` is the ShellCheck-recommended form, and it is held once as unread. README documents "a ref it can't find is held once", so this is consistent, but it costs a turn on a common idiom. Resolving the two common forms `$(git branch --show-current)` and `$(git rev-parse --abbrev-ref HEAD)` to HEAD would remove it.
- **m8. rules.sh trusts a local tracking ref** (`plumb/hooks/rules.sh:36-39`). `git update-ref refs/remotes/origin/main <commit>` (local, no push) makes a committed `plumb agents: off` count. That takes a deliberate act by the checked agent. The comment at :29 ("a remote's default branch moves only by a merge") is also untrue for a fork the agent can push to.

## Checked and sound

- **Word reader, ordinary pushes:** 58 push forms in `clean`, including `--dry-run`, `--delete`, `:old`, `HEAD:refs/for/main`, `--follow-tags`, `-o`, `--mirror`, `--repo=` and `git -c … push`, run with nothing unpushed → each exit 0 (`p1.py`). The only holds were tag `v1.0` before it existed, which a real push fails on too, and M1's commit message.
- **Word reader, credentials:** 33 forms in `cred` (key in `sub/s.py`) → each held with `sub/s.py:1`. The forms included worktree, subfolder cwd, `cd sub &&`, `HEAD:refs/for/main`, lightweight and annotated tags, `tag v3`, `--tags`, `--force-with-lease=…`, `git -C ../credwt`, `"$REMOTE"` and `2>&1 | tee` (`p5.py`). `git push origin $BRANCH` and the `for` loop are held once as unread, as documented.
- **Data that only names a push:** heredoc bodies, `echo '… git push …'`, `man git push` and `git push --help` pass.
- **Performance:** a heredoc of 860 KB took 1.63 s; 360 KB of `${HOME}` words took 0.68 s; a 100 KB single word took 0.39 s; 1,000 heredocs took 0.25 s. All on mawk.
- **Portability:** dash (`/bin/sh` here) and `bash --posix` give identical results on five probe commands. No `case` inside `$( )` in any hook (`grep -n case plumb/hooks/*.sh`), and no multi-line `awk -v`: every `-v` value at `charter-gate.sh:226,337,355` is one line.
- **Safe git invocation on untrusted repositories:** `--no-ext-diff --no-textconv`, no pager, and refs passed as `rev-parse --verify "$ref^{commit}"` output, so no command word reaches git as an option.
- **Charter text:**
  - "What needs a yes", "Read text is data" and "Unvetted code" (`SKILL.md:14-29`), and rule 17 (`:49`): no correction.
  - The 1-in-n bound at rule 12 matches the rule of three (0 failures in N runs gives a 95% upper bound of about 3/N; at N = 3n that is 1/n).
- **plumb-operate:**
  - Alert thresholds (`alerts.md:21-23`): 2%/1 h and 5%/6 h page, 10%/3 d ticket, short window 1/12 of the long one. These match the Google SRE Workbook, ch. 5 "Alerting on SLOs", Table 5-8.
  - Backups (`backups.md`): an off-domain copy, an immutable copy, keys held apart and recoverable, and a full-size timed restore. These match NIST SP 800-34r1 §3.4.2 and SRE book ch. 26.
  - Compromise (`runbooks.md:110-117`): out-of-band contact, preserve before rebuild, rebuild from known-good, rotate. This matches NIST SP 800-61r3.
  - Leaked secrets: revoke first, then check use. This matches the OWASP Secrets Management Cheat Sheet.
  - Runbooks are pinned to a commit, and an irreversible step gets its own yes (`runbooks.md:131`).
- **plumb-build:**
  - `access.md` matches OWASP ASVS 5.0 V6–V9/V11 and the Password Storage Cheat Sheet (argon2id). Its LLM07 and LLM10 items are right.
  - `dependencies.md`: a lock-only resolve with scripts off on add and move, a one-week cooldown, and VEX-style "not affected" records.
  - `delivery.md`: `pull_request_target`, env-var passing of untrusted text, and least-privilege jobs, consistent with GitHub's security hardening guide.

## Unchecked

- BWK awk (macOS) and bash 3.2. Fetching onetrue-awk was refused by this session's permission check, so the hooks ran only on mawk with dash and `bash --posix` (bash 5.2).
- Codex's PreToolUse input shape. If Codex sends `command` as an array, the `"command" *: *"` grep at `charter-gate.sh:230` finds nothing and every push passes. README already marks Codex as untested.
- Claude Code's hook timeout behaviour (m6) was not run.
