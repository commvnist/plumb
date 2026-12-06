# r9 fixes: hooks and tooling (working tree on 573fde7, uncommitted)

Every item is done. `python3 plumb/evals/_fast/run.py --static-only` exits 0, with 24 checks ok and the pull-request check reported as not run because no title was given. `python3 scripts/mutate_hooks.py` exited 1 on its full run because G06 survived. The test added for G06 kills it, and the re-run of G06, G13 and B0 exits 0. Most of the work was already in the tree from the interrupted agent. This pass added HEAD=X for checkout/switch, `--push=true`, a guard against the hook's own ref marks, the G06 test, six mutants, README sentence splits and a changelog wording fix. Nothing was committed or pushed, and nothing was written under .git/plumb (`ls .git/plumb` → no such file).

How "fails on 573fde7" was shown: `git archive 573fde7 | tar -x -C /tmp/r9h/old`, then the working tree's `scripts/test_{charter_gate,check_commit,check_reply,check_refs,static_run}.py` and `scripts/hooktest.py` were copied over the old ones, and each suite was run on the old hooks.
- test_charter_gate: 31 failures. After this pass's tests were added, the two HEAD tests alone show 30.
- test_check_commit: 9 failures.
- test_check_reply: 5 failures.
- test_check_refs: 1 failure.
- test_static_run: 2 errors.

The same suites on the working tree exit 0.

## Per item

1. **check_refs skips docs/reviews/ and reads untracked, unignored files.** Done before.
   - Change: scripts/check_refs.py:51 (ARCHIVED), :54 (commit_files: `git ls-files --cached --others --exclude-standard`, kept only where the path still exists), :67, and the root-file check through commit_files. Docstring :24-27.
   - Test: test_check_refs.py `test_an_archived_review_is_not_read_and_an_untracked_file_is`.
   - Old vs new: on 573fde7 the test FAILs. `python3 scripts/check_refs.py` → exit=0 "references ok" now; r9-pe saw exit 1 at HEAD.
   - Residue: modified tracked files are read from the working tree. A run therefore matches CI only when everything changed gets committed. Ignored files are left out, as a commit leaves them out.
   - Not edited: CONTRIBUTING.md:36 still says check_refs "fails on a tracked file at the root". That is still true but incomplete, since it now also fails on an untracked, unignored one. The line is outside the files this brief assigns.

2. **run.py `--pr-title`.** Done before; verified now.
   - Change: plumb/evals/_fast/run.py:8-10 (docstring), :45-47, :74 (pr_check), :286-288. CONTRIBUTING.md:43, README.md:227 and AGENTS.md:3 say the same.
   - Test: scripts/test_static_run.py (new, untracked). It asserts that the command equals the workflow's job (`.github/workflows/check-refs.yml`) and that TITLE and LABELS are passed in the environment. Both tests ERROR on 573fde7.
   - Real run: calling pr_check with the title `fix(plumb): …` → FAIL "the bump (patch) and the changelog's breaking entries (present: True) disagree". With `feat(plumb)!: …` → ok. With no title → "not run: … add --pr-title". So the next pull request off this branch needs a `!` title.

3. **CREDIT pattern.** Done before; verified now.
   - Change: charter-gate.sh:392, check-commit.sh:55 and check-reply.sh:29, all equal (test_check_reply holds them equal). A co-author counts as a tool only by a tool's whole name (claude / claude code|opus|sonnet|haiku …, copilot, cursor agent, gemini, codex, chatgpt, `<tool>[bot]`) or by a tool's address (noreply@anthropic.com or noreply@openai.com, `N+copilot@users.noreply.github.com`, cursoragent@cursor.com, `N+<tool>[bot]@users.noreply.github.com`). The bare word "ai" stays only in generated-by / assisted-by / *-session lines and the "generated with" line.
   - Test: hooktest.py CREDITS gains five true lines and six near misses: the four r9 lines, `Claude Monet <cm@example.fr>` and `renovate[bot]`. All three hook suites iterate over CREDITS. On 573fde7 each near miss FAILs in all three suites.
   - Probe: `python3 /tmp/r9sec/bin/p8.py` → each of the four lines: gate through, check-commit no note. r9 saw DENY and a note.
   - README.md:161 now says `claude[bot]`, not "a `[bot]`", since a non-tool bot such as renovate[bot] passes.

4. **"HEAD moved".** Partly done before; finished now.
   - Before: the moving set was cut to `commit revert am` (charter-gate.sh:276). brings() (:193-215) adds each ref named by checkout, switch, reset, rebase, merge, cherry-pick, `pull .` and `fetch .` to every later push's scan, marked `~` so a non-commit word is passed over. checkout -b / switch -c alias the new branch to its start point. `-`, `@{-n}` and `$…` hold once.
   - Missing before: "read checkout/switch X as HEAD=X". The tree scanned the old HEAD as well as X, so `git switch main && git push` on an unpushed branch holding a token was held for that branch's token.
   - Done now:
     - The parser records `&&` (charter-gate.sh:67-68, :84, :98).
     - A checkout or switch of exactly one ref, with no `--` and no paths, sets HT[repo]=X (:215).
     - Any call after `;`, `||`, `|`, a newline or a script boundary clears HT (:219), because a failed checkout leaves HEAD where it was.
     - A push of `HEAD` or `@` (:306), and the default (:308, `--default=X`), are read as X. The scan (:461-475) uses X where it names a commit and otherwise HEAD, so `git checkout settings.py && git push` still reads HEAD.
     - The `~` and `=` marks typed as a push ref are refused as unreadable (:301).
   - Tests: test_charter_gate.py `test_reads_each_ref_an_earlier_git_call_moves_head_to_or_brings_in`.
     - Bypass p3 now held naming settings.py:1: `git rebase side && git push origin main`, plus reset, `pull .`, `main..side`, checkout -b and switch -c.
     - False holds p1/p6 now through: `git pull [--rebase] [origin main] && git push`, `git stash && git push`, `stash && pull --rebase && stash pop && push`, `git worktree add … && git push`, checkout of a path, `rebase origin/main && push --force-with-lease`, and `reset -q HEAD a.py`.
     - New HEAD=X cases (each through on main): `git switch main && git push`, `git checkout main && git push origin HEAD`, `… && git status && git push -u origin @`, `git checkout -b fix main && git push -u origin HEAD`.
     - Still read with side (held), as they should be: `git checkout main; git push`, `git checkout main || git push origin HEAD`, `git checkout settings.py && git push [origin HEAD]`, `git checkout main settings.py && git push`, `git switch main && git switch side && git push`, and `git push origin '~nope'` / `=nope` (unreadable).
     - `test_holds_once_a_call_that_commits_and_pushes` now also covers `git commit … && git push -u origin HEAD` after the one-call hold is read. Without that case the full mutation run showed G06 surviving.
   - Old vs new: on 573fde7, 30 subtests of these two tests FAIL. 573fde7 held every listed "through" case as "HEAD moved" and passed the rebase/reset bypass. Probes p1, p3 and p6 now give the outputs r9 asked for. For example, p3 `git rebase side && git push origin main` → DENY … d175fa6 conf.py:1, and p6's eight forms all pass.

5. **check-commit.sh check-ignore from the top level.** Done before.
   - Change: check-commit.sh:378-380.
   - Test: test_check_commit.py `test_names_an_ignored_file_a_commit_from_a_subfolder_adds`. It FAILs on 573fde7.
   - Probe p5: (cwd pkg/web) → "adds files the project's ignore rules exclude (pkg/web/.env)". r9 saw no note.

6. **`gh repo create … --push`.** Done before; `--push=true` added now.
   - gh semantics: `gh repo create --help` (gh 2.89.0) says "Pass `--push` to push any local commits to the new repository. If the repo is bare, this will mirror all refs." The source at v2.89.0 (https://raw.githubusercontent.com/cli/cli/v2.89.0/pkg/cmd/repo/create/create.go) shows: :682 `GitClient.Push(ctx, baseRemote, "HEAD")` for a working repository, :693 `push baseRemote --mirror` for a bare one, and :154-155 "the `--push` option can only be used with `--source`".
   - Change: charter-gate.sh:257-266 (`--gh` target), the prefilter at :338 (`gh … --push`), state() :380 (a hold on gh --push lifts once read), and the scan's `--gh` branch.
   - Test: `test_holds_gh_repo_create_push_whose_commits_add_a_credential`. It covers `--source=.`, `--source .`, `-s <dir>` from the parent, `--push=true` (new) and a bare clone. A clean HEAD and a create without --push go through. On 573fde7 it FAILs.
   - README.md:134 and :145 describe it. README.md:153 names what is not read: a git alias, `git subtree push` (new; r9's p2 showed it passes), a script, a make target, a release tool, and a connector's file-push tool (`push_files`, no PreToolUse matcher).

7. **SECRET `(AKIA|ASIA)`.** Done before.
   - Change: charter-gate.sh:435 and check-commit.sh:368. A row in hooktest.py CREDENTIALS (`AWS temporary access key`, with a near miss).
   - Test: on 573fde7 the ASIA row FAILs in both suites.
   - README.md:155 lists the shapes and what they miss (AWS secret keys, passwords, connection strings, webhook URLs, `.env` values), calls the hold a backstop, and points to gitleaks and GitHub push protection.
   - README.md:41 and :97 now say "a known credential shape". :41 changed now from "what looks like a credential".

8. **Minor items.** Done before.
   - First person: check-commit.sh:60, `firstperson()` blanks code spans and replaces `I` after Phase, Part, Stage and similar words. It is used at each of the four FIRST sites. Test: test_flags_first_person_wording, with the cases `` `us` `` and "Phase I" (flagged on 573fde7, now pass) and "`us` … so I kept it" (still flagged). Probe p4 shows no note on either.
   - remote.origin.push: the scan reads `--branches --tags` (charter-gate.sh:470), so refs/stash is left out. A mirror still reads `--all`. Test: `test_reads_a_push_refspec_as_every_branch_and_tag_never_the_stash`, which FAILs on 573fde7. Probe p9 → through.
   - Connector file-push tools: README.md:153.

9. **mutate_hooks.py.**
   - Before: G09, G13, K04 and P1 were re-targeted at moved text, and G19-G30 and K22-K25 were added.
   - Now: G31-G36 cover the HT set, the HT clear, `&&` detection, the paths guard, the `^[-=~]` guard and the `=X` fallback.
   - Full run, `python3 scripts/mutate_hooks.py > /tmp/r9h/mut.out 2>&1` → exit=1: "92 of 95 killed; 3 survived (1 not in EQUIVALENT or ACCEPTED: G06); B0 control: passed every suite", 28 min 39 s. Another job may have shared the 4 cores.
   - After the G06 test, `python3 scripts/mutate_hooks.py G06 G13 B0` → exit=0, "2 of 2 killed … B0 control: passed every suite".
   - The docstring's timing (scripts/mutate_hooks.py:4) is updated to this run.

## Also changed

- plumb/CHANGELOG.md Unreleased: the `checkout`/`switch` line says HEAD is read as X, and also the old branch after `;` or `||`. The gh line names `git subtree push`.
- README.md:145 describes HEAD=X and the `;`/`||` fallback. :153 and :161 were split, because lint_skills fails a sentence over 40 words (it failed the static tier once mid-way).

## Verified

- `python3 plumb/evals/_fast/run.py --static-only > /tmp/r9h/static.out 2>&1; echo "exit=$?"` → exit=0. 24 lines say ok, plus "not run: python3 scripts/release.py --check-pr origin/main …".
- `python3 -B scripts/test_charter_gate.py` (37 tests), `test_check_commit.py` (46), `test_check_reply.py` (31), `test_check_refs.py` (8) and `test_static_run.py` (2) → each exit=0, OK. These ran before this pass's edits; charter_gate was re-run after them, and the static tier above runs all of them again.
- Probes `python3 /tmp/r9sec/bin/p{1,2,3,4,5,6,8,9}.py` → each exit=0, with outputs as quoted above. p1's holds are on a tag or ref that doesn't exist locally (`git push origin v1.0`, a first push from an empty repository), the same as r9 saw.

## Unchecked

- BWK awk and macOS bash 3.2: only mawk 1.3.4 and dash are installed here. The new awk uses `(expr) in ARR`, `delete` inside for-in, and a one-argument function called with none, all POSIX. The new sh code uses `${x#=}` and `${x%%=*}`, with no case inside `$()`.
- A checkout inside a script handed to `sh -c` before a push in the outer command (`sh -c 'git checkout X' && git push`): scripts are read after the outer command, so its ref is not added. The same was true at 573fde7.
- `gh repo create` with interactive prompts (no arguments, on a TTY). gh asks there whether to push, and the hook doesn't read that. An agent's non-TTY call can't reach it.
- Codex and Copilot input shapes: only Claude Code-shaped input was run.
- No independent review of this diff was run.
