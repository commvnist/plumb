# r6: principal-engineer review of plumb HEAD 1ee53d7

I found five material findings. Two are hook or script defects, each shown by a run in a scratch repository under /tmp. Three are contradictions between files, shown by the lines quoted. None of the five is raised in r5-pe, r5-sec or r5-test-writer, and none is in r5-fixes-*. I drafted my findings before reading those files; the note on finding 3 says how it relates to r4-sec-sre.

## Scope

- Read: the repository's charter and record.md, every skill and every file beside one, the three agents, every hook, both READMEs, RATIONALE.md and CONTRIBUTING.md.
- Rule numbers: the repository's charter has 19 rules. The copy of plumb installed in this session still has 21, so every rule number below follows the repository. Every "charter rule N" reference in skills, hooks, RATIONALE, CONTRIBUTING and AGENTS.md points at the right rule; I checked each one.
- Static checks: run in a copy of the repository, `python3 plumb/evals/_fast/run.py --static-only` exited 0, with every test ok.

## Material

**1. review-state.sh drops `--hunks` silently when it runs from a subdirectory, so the reviewer judges HEAD instead of the change.**
- Where: `plumb/skills/plumb-build/review-state.sh:29-30` and `:36`, `GIT_INDEX_FILE="$index" git apply --cached --check "$hunks"` and `git apply --cached "$hunks"`. Usage line `:5` says "from inside the repository", and the header (`:9`) promises "a patch that doesn't apply to HEAD stops the script".
- Run: in a scratch repository with `sub/` and `other/f`, I made `/tmp/rs.patch` with `git diff HEAD` holding one added line in `other/f`. Then I ran `cd sub && sh review-state.sh --hunks /tmp/rs.patch`.
  - It exited 0 and printed `Judge: ce05bef…`.
  - `git show --stat` on that commit lists no file: an empty diff against HEAD.
  - The same command from the top level gives `other/f | 1 +`.
- Cause: git-apply(1) says that, run from a subdirectory, "patched paths outside the directory are ignored as if they were excluded by --exclude". This also covers `--check`, so the guard passes.
- Failure: the case `--hunks` exists for (review.md:92, a file that also holds the operator's edits) sends the plumb-reviewer agent a commit equal to HEAD.
  - The reviewer approves a state that lacks the change, and the report's Reviewed line names it as the review of the work.
  - Nothing reports an error.
  - `scripts/test_review_state.py` runs `--hunks` only from the repository root (`:90`, `:101`, `:127`). r5 P1 fixed a different path in the same script, the `--no-index` fallback, and left this one.
- Fix (root): run both `git apply` calls from the top level, for example `(cd "$(git rev-parse --show-toplevel)" && GIT_INDEX_FILE="$index" git apply --cached ...)`. Here `$index` and `$hunks` must be absolute, so resolve `$hunks` with `$(cd "${hunks%/*}" && pwd)/${hunks##*/}` first. Then add a test that runs `--hunks` from a subdirectory.
- Authority: git-apply(1) (subdirectory exclusion); charter rule 12 (a claim rests on a run of the state as it stands).

**2. A record in git's directory, made at a common umask, is invisible to the session-start hook, so a later session never offers to resume it.**
- Where:
  - `plumb/skills/plumb/record.md:11-12` asks for `umask 077` only for the fallback state directory. The primary location, `plumb/<branch>/<start time>` under `git rev-parse --git-common-dir`, carries no instruction about permissions.
  - `plumb/hooks/session-start.sh:41-43` (`own()`) and `:65` skip any record root whose folder is group- or other-writable.
- Run: in a scratch repository on branch `feat`, I ran `(umask 002; mkdir -p .git/plumb/feat && printf 'fix the crash\nStatus: open\n' > .git/plumb/feat/2026-12-06T10-00Z)`.
  - `ls -ld .git/plumb` gives `drwxrwxr-x`.
  - `echo '{"source":"startup"}' | sh plumb/hooks/session-start.sh` ends with the skill map and no "Records" block.
  - After `chmod -R go-w .git/plumb`, the same run lists `- .git/plumb/feat/2026-12-06T10-00Z, branch feat:` with both opening lines.
- Failure: umask 002 is the default for ordinary users on Fedora and RHEL, where /etc/bashrc sets it when the user's group is their private group. A shared repository (`core.sharedRepository=group`) has the same effect.
  - On those machines, every record an agent writes as record.md says is skipped without a word.
  - The resume offer that the charter (`:82`), record.md (`:50`) and README.md (`:81`) promise never appears.
  - plumb/README.md:134 tells the operator that "each later session names it to you".
- Fix (root): make record.md's permission rule cover both places. Create the `plumb` folder and the record with `umask 077`, wherever the record lives, and say why: the session hook ignores a record another user could have written. Add a session-start test whose record folder is made under umask 002, so the two can't drift again.
- Authority: CWE-276 (incorrect default permissions), the reason the hook filters; charter rule 12 (the resume promise has no run on a default Fedora or RHEL setup).

**3. The charter calls production an example of "no undo", which contradicts plumb-operate's way-back model and mislabels every deploy as irreversible.**
- Where:
  - Charter, `plumb/skills/plumb/SKILL.md:22`: "Needs a yes to an irreversible step: anything with no undo, such as production, deleting or rewriting stored data… Show the step as irreversible, with its way back or a statement that none exists".
  - Charter `:26`: a standing instruction gives a yes "never [for] an irreversible one".
  - `plumb-operate/SKILL.md:19`: "Each change to what it runs or holds needs a yes, as production does in the charter's What needs a yes".
  - `plumb-operate/SKILL.md:31` and `:39`: the ask carries the exact way back, taken "under the same yes" at the first breach.
  - `plumb-operate/runbooks.md:48`: "a step that can't be undone (charter, What needs a yes) waits for its own yes".
- Failure, read as written:
  - Every production deploy, flag flip or configuration change must be shown to the operator as irreversible, though step 2 proves its way back by a timed run. That is a false claim in the ask, and it trains the operator to ignore the irreversible marker that should stop a `DROP COLUMN`.
  - Every step of a production runbook is a step that can't be undone, so each waits for its own yes, and runbooks.md:48's one yes for the whole runbook never covers a production runbook.
  - No `plumb:` line, even in the operator's own user-level file, can let a reversible production step such as a canary go ahead.
  - The charter's "Free / Needs a yes / irreversible" tiers stop sorting by undo, the property the RATIONALE row ("Approving a step you thought could be undone") says they exist for.
- Relation to r4: r4-sec-sre:19-21 asked that no committed project line grant production. Classing production as "no undo" over-applies that fix. r4's own proposal kept production grantable from the operator's user-level file.
- Fix (root): remove "production" from the no-undo examples. Add one bullet: "A live system (production): a yes from the operator's own words or user-level file, never a project's committed line; a step there that can't be undone is also irreversible."
- Authority: Bezos's two-way and one-way doors, the classing RATIONALE itself cites; NIST SP 800-34 (recovery); OWASP LLM06:2025 (approval scaled to impact).

**4. The README's fallback line for hosts without plumb's hooks sends the agent to the one place Codex can't write the record.**
- Where:
  - README.md:52, the line to put in `~/.codex/AGENTS.md`: "after a compaction, first read this work's record, the newest file under `plumb/` in git's common directory that opens with this conversation's request".
  - README.md:47 and :105: on Codex, `.git` is read-only, so "A record refused there goes under your state directory (`~/.local/state/plumb/records/`…)".
  - record.md:12 sets the same fallback.
- Failure:
  - The line exists for a host whose hooks don't run (README.md:49). Codex's hooks need a trust step, and the line is the alternative to it (README.md:36, :103).
  - On exactly that host the record is in `${XDG_STATE_HOME:-~/.local/state}/plumb/records/<repository folder>/…`.
  - After a compaction, the agent, which no longer has record.md in context, looks only in git's common directory, finds no record, and resumes from the summary. The charter (`:82`) and record.md (`:47-48`) forbid exactly that.
  - session-start.sh:50-52 names both roots, so the hook and its fallback line disagree.
- Fix: in README.md:52, name both places: "the newest file under `plumb/` in git's common directory, or under `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/<repository folder>/`, that opens with this conversation's request". Add a check that holds the line and session-start's `where` text to the same two roots.
- Authority: charter Report, Record (`:82`); CONTRIBUTING.md:21 ("where a host has no event for a moment plumb relies on, the host table in README.md names the instruction-file fallback"). That fallback must work on the host it names.

**5. The canonical reply in plumb/README.md breaks the charter's form, and the agent copies it.**
- Where: `plumb/README.md:73-123`, "A report for a small change reads like this". It is a plumb-build reply, which ends in the charter's default template.
- It breaks the charter in three places:
  - (a) It has no `- **Should fix:** none`. The charter's template gives that line "(or none)" (`SKILL.md:94`), and Form (`:67`) says a line is left out "unless its template gives it a `none`". The plumb-review example (`plumb-review/SKILL.md:111`) and the plumb-debug example (`plumb-debug/SKILL.md:183`) both carry it.
  - (b) Waiting on 1 (`:88`) asks one yes to "commit the change…, push it to `origin`, and open a pull request". The pull request text is shown whole, but the commit message the push carries is not. The charter's yes (`:24`) covers a step "shown whole: … what it carries (commits by hash, text in full)", and plumb-ship's step 4 makes the commit body the history's record where merges keep commits.
  - (c) Verified (`:84-85`) adds two unlettered bullets ("new test …: red on …"). The charter (`:73`, `:91`) says Verified lists each run lettered V1, V2, …, and these restate V2 and V3.
- Failure: this is the first reply format users and agents see, and the README calls it the shape a report takes.
  - (a) teaches the agent to drop a required line.
  - (b) teaches it to ask for a push without showing the text the push sends.
  - (c) teaches a second form for Verified items.
  - No hook catches (a) or (b): check-reply.sh checks order, form and numbering, not missing lines or what a yes shows.
- Fix:
  - Add `- **Should fix:** none` before Waiting on.
  - Put the commit message whole under item 1, fenced, beside the description; or split the item into commit (free), then push and pull request, with the commit's hash shown.
  - Fold the two test bullets into V2 and V3's results.
- Authority: charter Report (Form, Labels, Text to send), What needs a yes (`:24`); Nielsen heuristic 4 (consistency), cited in RATIONALE for Labels.

## Minor

- **Where `plumb agents:` is read differs between skill and hooks.**
  - `plumb-build/SKILL.md:63` says "only from the operator's user-level instruction files and from the base branch's version of the project's".
  - `rules.sh:10-13` and `plumb/README.md:164` read the remote's default branch, plus `CLAUDE.local.md`, which is neither user-level nor committed.
  - For a pull request into a release branch, the agent and check-reply.sh disagree about whether the review is off.
- **The record is missing from the charter's Free list.** Writing `.git/plumb/…` or the state directory touches "files outside the working tree", which charter `:21` puts under Needs a yes. Only record.md:13 exempts it, and that file isn't loaded until the record starts. The charter's `:20` should name the record and the review commit object.
- **The reviewer's write rule contradicts its own procedure.** plumb-reviewer.md:30 says "Never … write outside that scratch copy", while plumb-review/SKILL.md:26 has it run `git worktree add --detach`, which writes `.git/worktrees/<name>` in the operator's repository.
- **`timeout` is missing on macOS.** plumb-build/SKILL.md:54 says to bound a run with "`timeout`", which macOS doesn't ship (coreutils installs it as `gtimeout`). CI runs on macOS (CONTRIBUTING.md:21).
- **The README names too few `none` lines.** plumb/README.md:65 names only Waiting on as a line that reads `none`. The charter's template also gives Should fix one.
- **Closing keywords skip verification.** plumb-ship/SKILL.md:58 allows a closing keyword, which closes the issue at merge, while plumb-jira/SKILL.md:77 moves a fixed defect "only to the resolved or verification status" unless the project lets the fixer close it.
- **MultiEdit is counted but never gated.** hooks.json:35's PreToolUse matcher has no `MultiEdit`, while charter-gate.sh:281 and check-reply.sh:152 count MultiEdit as an edit. Where the host still offers that tool, its edits pass the load gate.
- **The record's start time has no format.** record.md:11 names `<start time, UTC>` but no format. An ISO time with `:` is an invalid file name on Windows, where Copilot CLI and Codex run.
- **A submodule's record is never gated.** charter-gate.sh `kind()` gates records only under `*/.git/plumb/*`. A submodule's common directory is `.git/modules/<name>`, so its record is never held for record.md.
- **The review example proves a finding by a read.** In plumb-review/SKILL.md:107/:110, the example's Blocking finding rests on a `grep` (a read). The charter (`:77`) says what code does is shown by a run or an argument, and plumb-review step 4 (`:31`) says "Make each finding happen".
- **The record-folder check stops at the top folder.** session-start.sh `own()` checks only the root folder's mode, so a group-writable branch subfolder under a 0755 root is still read as the operator's own.

## Checked and sound

- Every charter rule reference in the repository.
- ASVS 5.0 chapter numbers V6, V7, V8, V9 and V11.
- OWASP LLM07 and LLM10.
- MADR 4.0 parts.
- CVSS 4.0 and 3.1 metric groups.
- Jira ADF and wiki markup.
- The burn-rate pairs and their 1/12 short windows.
- Rule 12's 3n bound and plumb-test's N = 3/target.
- The bisect union bound and the lock's k.
- Git 2.44 autosquash.
- `git rev-parse --git-common-dir` from a subdirectory.
- range-diff syntax.
- `--force-with-lease=<branch>:<hash>`.
- The check-reply.sh label list against the charter.
