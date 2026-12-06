# r13 principal-engineer review: 5cf98c8 (base b63b998)

Request changes. The commit moves every edit of committing work into a worktree under `.git/`. On Claude Code that path is protected: each edit there prompts, an allow rule can't pre-approve it, and `dontAsk` denies it. Jest also finds no test under any path holding `/.git/`, so a project's checks run in that worktree pass with zero tests, or fail with "No tests found". Two smaller faults sit in step 2's literal commands, and one is a contradiction plumb-auto inherits. The push hold's shallow and overflow logic holds up under ordinary use.

Scratch: /tmp/pe13 (repos under /tmp/pe13/r, /tmp/pe13/js; a clone at /tmp/pe13/clone for the static run and mutants). Nothing in /home/user/plumb was changed. git 2.43.0, node 22, Jest 29.7.0.

## Verified

- V1: `python3 plumb/evals/_fast/run.py --static-only` in a clone at 5cf98c8 → exit=0, every check `ok` (the PR changelog check not run: no `--pr-title`).
- V2: Claude Code docs, "Choose a permission mode" (https://code.claude.com/docs/en/permission-modes), Protected paths: "Protected directories include the following: `.git` …". The table: `default`, `acceptEdits` → "Prompted"; `auto` → "Routed to the classifier"; `dontAsk` → "Denied"; `bypassPermissions` → "Allowed". Also: "`permissions.allow` rules in settings files do not pre-approve protected-path writes." The only worktree exception listed is "Claude's own git worktrees under `.claude/worktrees/`".
- V3 (Jest): a repo with `sum.test.js`. In the checkout, `npx jest` → "Tests: 1 passed", exit 0. In the worktree made by step 2's exact command (`$(git rev-parse --path-format=absolute --git-common-dir)/plumb_worktrees/feat-x`), `npx jest` → "No tests found … Pattern: - 0 matches", exit=1, and `npx jest --passWithNoTests` → exit=0. Cause: `node_modules/jest-haste-map/build/index.js:155` `const VCS_DIRECTORIES = ['.git', '.hg', '.sl']` is added to every ignorePattern (:294, :303) and matched against absolute paths. pytest in the same worktree → "1 passed".
- V4 (step 2 happy path), /tmp/pe13/r/a. The checkout is on main with a staged `op.txt` and an operator edit on b.txt line 1. The change edits a.txt and b.txt line 10, and adds sub/n.txt. The worktree is made from `sub/`, and its path is absolute. Then the cut patch, `git diff --no-index --binary /dev/null sub/n.txt` (exit=1), `git -C <wt> apply --3way` → "Applied patch … cleanly … Falling back to direct application", exit 0. `git commit --only -- a.txt b.txt sub/n.txt` → 3 files, the operator's line absent. `git apply -R <patch>` in the checkout → exit 0, leaving ` M b.txt` (operator's line kept) and `M  op.txt` still staged.
- V5 (`--no-index` from a subfolder): in `sub/`, `git diff --no-index --binary /dev/null m.txt` → `diff --git a/m.txt b/m.txt`. With `"$PWD/m.txt"` it gives `a/tmp/pe13/r/a/sub/m.txt`. Applying the first with `git -C <wt> apply --3way` → exit 0, and the worktree shows `A  m.txt` at the top level, not `sub/m.txt`.
- V6 (mixed hunk commit), /tmp/pe13/r/c, no remote, nothing staged. The operator edits b.txt l1. The change edits a.txt and b.txt l10. Bullet 2 is followed literally: `git apply --cached` of the l10 hunk, then plain `git commit`. The commit holds `b.txt | 2 +-` only, and a.txt is left out. Variant: the same hunk staged, then bullet 1's `git commit --only -- a.txt b.txt`. The commit holds `-l1 +OPERATOR` and `-l10 +AGENT`, so the operator's edit is committed.
- V7 (push hold), /tmp/pe13/py/gate.py, under `isolate()`. A shallow `--branch v1` clone (no remote-tracking branch) with a clean local commit → pass. The same clone with a GitHub-token line added → held, naming `new.txt:1`. A repo with `git fetch --depth 1 file://<up> main:imported` (the upstream tip adds an AWS-key fixture), then `git push origin imported` to an empty remote → pass (the shallow commit counts as sent).
- V8 (mutants on charter-gate.sh, test_charter_gate.py in the clone):
  - Dropping the shallow lines → FAIL test_counts_a_shallow_submodules_pinned_commit_as_sent.
  - The second pass printing unread → FAIL.
  - Dropping the command's words from `first` → FAIL.
  - `logs --all "$first" ""` → `logs --all "" ""` (the second pass no longer excludes HEAD's and the named refs' commits) → exit=0: survives.
- V9: `git interpret-trailers --parse` on a body ending `Should fix: x` / `Waiting on: y` → no trailers. On `Verdict: x` / `Blocking: y` → both parsed.
- V10: `git show b63b998:plumb/skills/plumb/SKILL.md:8` ends "Correct first, then clear, then small."; docs/adr/0017 holds no priority order (read whole).

## Material

### 1. The work's worktree sits in a host-protected path: on Claude Code every edit of committing work prompts, or is denied, with no setting to allow it

- Where:
  - plumb/skills/plumb-ship/SKILL.md:28: "Where the work will commit (a plan, commits asked for, several diffs), do it from its first edit in a new worktree on its branch: `git worktree add -b <branch> "$(git rev-parse --path-format=absolute --git-common-dir)/plumb_worktrees/<slug>" <base>`".
  - plumb-auto/SKILL.md:44, plumb-plan/SKILL.md:55 and plumb-build/SKILL.md:73 point there.
  - README.md:47 gives Claude Code "work" for "the work's worktree and commits, under `.git`".
  - plumb/README.md:101: "Ask for `plumb-auto` and it runs a whole task to the end".
  - README.md:217 tells only Codex users to allow writes.
- What fails, and for whom: every Claude Code operator whose checkout is on another branch when plumb plans, builds several diffs, commits on request, or runs plumb-auto.
  - Each Edit/Write in `.git/plumb_worktrees/<slug>/…` is a protected-path write (V2). In `default` and `acceptEdits` it prompts on every file. In `dontAsk` it is denied. In `auto` it goes to the classifier. The docs say `permissions.allow` can't pre-approve it.
  - An unattended plumb-auto stalls at the first edit. The README's remedy for Codex ("allow writes to it in your permissions profile") has no Claude Code equivalent.
  - Before this commit, edits stayed in the checkout and only git commands wrote under `.git`. "From its first edit" moves every file edit there. r12-pe left this under Unchecked.
- Root fix:
  - Put the worktree where no supported host protects it, where no path segment is `.git` (see 2), and where the checkout's own tools don't crawl it. For example `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/<repository folder>/<slug>`, beside the record fallback. Claude Code can allow such a folder (`additionalDirectories` or an allow rule), and Codex can too (`writable_roots`).
  - Correct README.md:47, :217 and plumb/README.md:101, :104 to give the step each host needs.
  - The location is a choice others' setups come to rest on, so record it with the alternatives it beat: `.git/` (protected, hidden from Jest), Claude Code's exempt `.claude/worktrees/` (inside the working tree, where the checkout's Jest and `git status` see it) and a sibling of the checkout (outside every allowed root).
  - The record's own writes under `.git/plumb/` meet the same prompt. That part is pre-existing, and record.md:12's fallback covers only a refusal, not a prompt.
- Authority: Claude Code permission-modes doc (V2); charter rule 13 (verify before relying: the "works" cell was never run); plumb-auto "If the host would prompt before the task's own writes, say so before starting".

### 2. A worktree under `.git/` hides every test from Jest, so step 1's check passes on zero tests or fails falsely

- Where: plumb-ship/SKILL.md:28 (the path), with :18–23 (step 1 counts a run in "a worktree of it", installing "in the work's own worktree … before a run there counts").
- What fails, and for whom: any JavaScript/TypeScript project tested with Jest, a widely used JS test runner.
  - jest-haste-map ignores every file whose absolute path holds `/.git/` (V3).
  - In step 2's worktree, `npx jest` reports "No tests found" with exit 1, a failure the change didn't cause.
  - With `passWithNoTests` (common in monorepo and lint-staged setups) it exits 0. Step 1 then records the checks as passed on the commit, and the work ships unchecked. That is a false Verified line: charter rule 11, never fake success, and rule 12.
- Root fix: same as 1, a location with no `.git` path segment. Add a case to the fast tier or a script test that runs a Jest-like VCS ignore (`/\.git/` against the absolute path) at the worktree path step 2 names.
- Authority: jest-haste-map source (V3); charter rules 11, 12, 14.

### 3. Step 2's new-file command names the file by the agent's folder, so a file made in a subfolder lands at the worktree's top level, exit 0

- Where: plumb-ship/SKILL.md:29: "new files included (… `git diff --no-index --binary /dev/null <file>`), by `git -C <worktree> apply --3way <patch>`".
- What fails, and for whom: an agent whose shell is in a subfolder (a monorepo package), or that passes an absolute path, which Claude Code's tools give.
  - `--no-index` writes the path as given, not from the top level (V5). `sub/m.txt` is created in the worktree as `m.txt`, and an absolute path as `tmp/…/sub/m.txt`.
  - The apply exits 0, and the commit then holds the file in the wrong place.
  - This is the same fault the CHANGELOG lists as fixed in review-state.sh ("wrote a new file's diff by its path from that folder").
  - The `--no-index` diff also exits 1 whenever it succeeds, so `… && git -C <wt> apply` stops before the apply.
- Root fix (text fix): "new files included (`git -C "$(git rev-parse --show-toplevel)" diff --no-index --binary /dev/null <path from the top level>`, which exits 1 on success)". A script test that carries a subfolder's new file and asserts its path is the proof.
- Authority: git-diff(1) `--no-index` (paths as given); plumb's own Fixed entry for review-state.sh.

### 4. Step 2's two commit bullets, followed literally on a change with a mixed file, either drop the change's other files or commit the operator's edit

- Where:
  - plumb-ship/SKILL.md:26: "Commit only this change's paths … `git add -- <paths>` for new files, then `git commit --only -- <paths>`."
  - :27: "Where a file also holds edits that aren't this change's, and `git diff --cached --quiet` exits 0, stage only this change's hunks (…`git apply --cached <patch>`) and commit with plain `git commit`."
- What fails, and for whom: the operator, on a change touching a mixed file and an unmixed tracked one, in the checkout (no remote, or the checkout on the work's branch).
  - Bullet 2 alone stages the hunk and runs plain `git commit`. The unmixed tracked file was never staged, since bullet 1 stages only new files, so the commit omits it (V6).
  - Bullets 1 and 2 together, `--only` on all the change's paths after staging the hunk, take the mixed file whole from the working tree and commit the operator's line (V6). This was r12-pe 3's harm, now reached by another route.
  - The "read the diff the commit holds" bullet would catch it afterwards, by a rewrite.
- Root fix (text fix) for :27: "Where a file also holds edits that aren't this change's, and `git diff --cached --quiet` exits 0: stage the change's other paths whole (`git add -- <paths>`) and only this change's hunks of that file (`git diff -- <path>` cut to them, then `git apply --cached <patch>`). Check that `git diff --cached --name-only` lists only the change's paths, then commit with plain `git commit`, never `--only`. With anything staged before, ask under Waiting on."
- Authority: git-commit(1) `--only` ("commit … taking the updated working tree contents of the paths"); Kernel "Separate your changes" (RATIONALE.md:235).

### 5. In a repository with no remote, plumb-auto is told both to use a new worktree and, through step 2, to commit on the operator's checked-out branch

- Where:
  - plumb-auto/SKILL.md:44: "Work in a checkout given for the task, else a new worktree on a new branch …, made as plumb-ship's step 2 says. Never touch the operator's checkout, uncommitted work or untracked files."
  - plumb-ship/SKILL.md:40: "A repository with no remote has no shared branch: commit on the branch checked out, with no worktree."
  - Step 2's worktree bullet applies only "Where the branch checked out isn't the one step 5 gives the work".
- What fails, and for whom: an unattended plumb-auto run in a local-only repository. Following step 2 as plumb-auto says, it commits on the operator's branch, in the checkout holding their uncommitted work, which plumb-auto forbids. Following plumb-auto, it breaks step 5. Which one an agent takes is a coin flip, and one path moves the operator's branch while they are away.
- Root fix (text fix) in plumb-auto:44: "…else a new worktree on a new branch from the branch it will merge into (in a repository with no remote, from the branch checked out), made by step 2's command. plumb-ship's no-remote rule doesn't apply to a task: never touch the operator's checkout, uncommitted work or untracked files."
- Authority: charter, What needs a yes (the operator's uncommitted work); charter rule 9 (one home per fact) against two homes that disagree.

### 6. The CHANGELOG's check-commit entry claims all four new labels are git trailers; two aren't

- Where:
  - plumb/CHANGELOG.md:88: "it now flags Verdict, Blocking, Should fix and Waiting on too, each also read as a trailer by git."
  - The hook's reason at plumb/hooks/check-commit.sh:346: "reads as a footer to git's trailer parser".
- What fails: a trailer key has no spaces. `Should fix:` and `Waiting on:` parse as no trailer, while `Verdict:` and `Blocking:` do (V9), and `Risk and way back:` never did. The check itself is sound on plumb-ship's form, but the stated reason is wrong. It was copied from r12-writer m9.
- Root fix (text fix), CHANGELOG.md:88: "…it now flags Verdict, Blocking, Should fix and Waiting on too, since plumb-ship has each body paragraph open with a sentence (git also reads a one-word label, such as `Verdict:`, as a trailer)." Make check-commit.sh:346's comment match.
- Authority: git-interpret-trailers(1) (token: alphanumerics and hyphens).

## Minor

- m1. The overflow bound has no test for its own claim. README.md:141 says "It then reads the other refs' up to 32 MB more", and charter-gate.sh:510 does so by excluding `$first`. The mutant `logs --all "" ""` passes the whole suite (V8). With it, HEAD's commits are read again and use up the other refs' budget. Add a case: HEAD with 20 MB unpushed, a side branch with a credential past it, `git push origin main` → held. It is held on the code, and passes on the mutant.
- m2. The shallow rule's stated premise is wider than its proof. README.md:141 says a shallow commit counts as sent "since it came from a remote". A `git fetch --depth 1 <path or URL> main:imported` in an earlier command makes the boundary commit, the imported tree whole, unread, and its push passes (V7). Add it to "What it can't see": "a shallow commit fetched by path or URL in an earlier command, whose whole tree a push sends".
- m3. `--path-format=absolute` needs git 2.31. On older git, `rev-parse` echoes the unknown flag as output, so the worktree path begins with `--path-format=absolute` and a newline (inferred from rev-parse's pass-through; not run). Name the floor, or resolve the path by `cd "$(git rev-parse --git-common-dir)" && pwd`.
- m4. The carry patch's home is unnamed. Done's "`git apply -R <patch>`, run only on a yes" needs that file to survive until the yes, but nothing says where it lives. In /tmp it may be gone, and in the checkout it is a stray untracked file. Keep it beside the record and name its path under Done.
- m5. ADR 30:48 says the priority order "keeps ADR 17's order of priority". ADR 17 has none, and the order came from the base charter's opening (V10). Change it to "keeps the base charter's 'Correct first, then clear, then small'".
- m6. RATIONALE.md:117, :221 and :226 now cite ADR 30, a record about the bar, for "a choice expensive to reverse gets a record" and for records.md. It is a mechanical swap of ADR 17, which didn't decide that either. Cite "—", or the ADR that made records mandatory.
- m7. 5cf98c8 edits the body of ADR 29, whose status is accepted, against records.md "Edit an accepted record only in its status". It is unreleased, so this is harmless, but the project breaks its own rule in plain sight. Note in the record that pre-merge corrections are allowed, or keep the edits to the status.
- m8. plumb-build/SKILL.md:73 makes a worktree "as plumb-ship's step 2 says" for an unrelated single change. Step 2 makes one only for work that will commit, and step 5 makes none without a remote. Give :73 its own command, or extend step 2's condition.
- m9. Upgrade step 1's `git grep` list includes `Output` and `The format`, which match nearly every codebase. Anchor them (`## Output`, `The format\b` in Markdown files only) so the operator gets the hits that matter.

## Checked and sound

- The happy path of step 2 works as written (V4): an absolute worktree path from a subfolder, hunk-only carry by `--3way`, a new file via `--no-index` from the top, `--only` commit, and `git apply -R` that keeps the operator's own line and staged file.
- The charter's Free list (SKILL.md:20) now names "its own worktree and record, each named under Done". That agrees with plumb-auto:26 and with Needs a yes ("the operator's uncommitted work"), since removing the checkout copy waits for a yes.
- Push hold, ordinary use (V7, the suite): a shallow tag clone's clean local commit passes, and its credential holds. Stale squash-merged branches past 32 MB don't hold `git push`. A named ref, `--all` or `--mirror` past the bound holds once. Three of four mutants are caught (V8).
- ADR 30 is MADR-shaped, supersedes ADR 17 whole, and ADR 17's status alone changed. RATIONALE's table and the plugin README quote the charter's opening verbatim.
- The CHANGELOG Breaking section map matches the heading and step counts at HEAD against b63b998 for all 13 skills. The upgrade step's hook list matches `git diff --stat b63b998 HEAD -- plumb/hooks`; hooks.json's matcher change needs no Codex trust step.

## Unchecked

- Copilot CLI's handling of writes under `.git/` (README.md:47 says "work"; not run).
- Vitest, Mocha, ESLint and other crawlers under a `.git/` path. Only Jest and pytest were run.
- No eval was run, so how Haiku 5.5 and Sonnet 5.5 follow step 2 is unmeasured.
- git other than 2.43.0.
- Jest was installed from the npm registry into /tmp/pe13/js only, and run on fixtures holding no credentials.
