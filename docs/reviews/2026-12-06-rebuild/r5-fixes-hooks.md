# r5 hook fixes: evidence (working tree on 00581db, uncommitted)

Every r5 hook finding listed below is fixed, and each fix has a test in scripts/. Every new or extended test fails when it runs against 00581db's hooks and passes against the working tree. `python3 plumb/evals/_fast/run.py --static-only` exits 0 (22 of 22 checks ok). shellcheck isn't installed here, so the static tier did not run it.

How the old runs were made: `git archive 00581db plumb scripts | tar -x -C /tmp/hookfix/oldtree`, then the working tree's four test files were copied into `/tmp/hookfix/oldtree/scripts/` and run there, so each test drives 00581db's hooks and skills. Logs: `/tmp/hookfix/old-*.log` and `/tmp/hookfix/new-*.log`.

| test file | 00581db hooks | working tree |
|---|---|---|
| test_charter_gate.py | exit=1, FAILED (failures=51) | exit=0, Ran 25, OK |
| test_check_commit.py | exit=1, FAILED (failures=1) | exit=0, Ran 42, OK |
| test_check_reply.py | exit=1, FAILED (failures=5, errors=4) | exit=0, Ran 28, OK |
| test_review_state.py | exit=1, FAILED (failures=1) | exit=0, Ran 6, OK |

Every old failure is in a test this change adds or extends. No test that already existed failed.

## M1. A push in a subshell, a nested shell or GIT_DIR

**Change.**
- `plumb/hooks/charter-gate.sh:20-224` adds `WORDS`, one awk reader of shell words. Both the push scan and the reviewer refusal use it.
- It strips quotes and escapes. It splits commands at `; & | ( ) { }`, newlines and backticks.
- A `(`, or a `$(` outside quotes, opens a subshell, and a `cd` inside it ends at its `)`.
- It skips redirections, comments and here-document bodies.
- It also reads, as scripts:
  - the string given to `sh/bash/zsh/dash/ksh -c`, `eval`, `su -c` or `env -S`;
  - a command word with spaces (as `watch 'git push'` runs it);
  - a `$(...)` or backtick inside double quotes or an assignment;
  - a here-document, where the command holds a shell word (`bash <<EOF`, `cat <<EOF | sh`).
- It reads `GIT_DIR=` (as a prefix, through `export`, or through `env`), `--git-dir`, `-C`, `env -C`, `sudo -D` and `cd`/`pushd`.
- It skips wrappers: sudo, env, timeout, nice, nohup, command, exec, time, xargs, watch, stdbuf, setsid, ionice, doas.

Fail closed:
- The reader prints `?` in these cases:
  - a folder or git directory held in a variable (other than `$HOME` or `$PWD`), or set by `cd -` or `popd`;
  - a ref that starts with `-`;
  - more than 64 nested scripts;
  - a command that names a git push outside data, where no push could be read.
- `charter-gate.sh:339-372` also marks two cases as unread: a folder with no repository, and a named ref that resolves to no commit.
- An unread push gets one hold: "plumb held this push (<cksum>): the check can't tell which repository or commits it sends (<why>)…" (`charter-gate.sh:393-406`). It comes after any hold for a missing charter. When the agent makes the call again in a later turn, it goes through, like the other holds.

Quoted text and here-documents that only name a push are data. They are neither scanned nor held. Tests cover `echo '… git push …'`, `printf 'git push\n'`, a notes heredoc and a trailing `# comment`.

**Test.** `scripts/test_charter_gate.py::test_holds_a_push_in_a_subshell_a_script_handed_to_a_shell_or_a_git_directory` has 16 forms that must be held and 3 that must be held as unread. With 00581db's hooks, 15 subtests failed.

**Before/after.** Fixture: `main` is pushed, and the unpushed branch `side` adds `settings.py` with an AKIA key. Driver: `python3 -I /tmp/hookfix/gate.py <hook> <command> <cwd>`.

```
                                             00581db hook       working tree
git push origin side            (cwd repo)   deny "…credential, at c614398 settings.py:1"   same
(git push origin side)          (cwd repo)   exit=0, no output  deny "…settings.py:1"
sh -c 'git push origin side'    (cwd repo)   exit=0, no output  deny "…settings.py:1"
(cd repo && git push origin side)  (parent)  exit=0, no output  deny "…settings.py:1"
bash -lc "cd R && git push origin side"      exit=0, no output  deny "…settings.py:1"
GIT_DIR=R/.git git push origin side          exit=0, no output  deny "…settings.py:1"
git --git-dir=R/.git push origin side        exit=0, no output  deny "…settings.py:1"
cd "$REPO" && git push origin side           exit=0, no output  deny "…can't tell which repository or commits it sends (a folder or git directory set by a variable…)"
git push origin main            (cwd repo)   exit=0, no output  exit=0, no output
```

## M2. A credential added in a merge commit

**Change.**
- `charter-gate.sh:370` adds `--cc` to `git log -p`.
- `charter-gate.sh:374-381` makes the diff parser read combined hunks (`@@@`, one column per parent). A line counts as in the commit where no column removes it, and as added by the commit where a column adds it.
- `check-commit.sh:351-364`: the merge skip (`if [ -z "$merged" ]`) is gone. The check reads `git show --cc` with the same column-aware parser, so the other branch's own lines are not named again.

**Tests.**
- `test_charter_gate.py::test_holds_a_push_whose_merge_commit_adds_a_credential`. With 00581db's hooks: `AssertionError: 'evil.txt:2' not found in ''`.
- `test_check_commit.py::test_reads_the_lines_a_merge_commit_itself_adds_for_a_credential`. With 00581db's hooks it fails. The note held only the "merge commit with no body" text: `'looks like a credential at evil.py:2' not found`. The test also checks that a clean merge of a branch whose own commit holds a key gives no note naming it.

## M3. rules.sh fell back to HEAD while a remote existed

**Change.** `plumb/hooks/rules.sh:28-40`.
- Where `git remote` lists any remote, the base is the first ref that exists of `refs/remotes/<r>/HEAD`, `<r>/main` and `<r>/master`. It tries origin first, then each other remote.
- With a remote but none of those refs, no shared file counts.
- `HEAD` is used only where there is no remote.
- The upstream fallback is dropped, because an upstream is a branch the agent can push to.
- The README sentence is updated: `plumb/README.md:164` and `README.md:87`.

**Test.** `test_check_reply.py::test_reads_the_projects_line_only_from_the_remotes_default_branch`.
- Case 1: a remote is added, nothing is fetched, and the agent commits `- plumb agents: off` in AGENTS.md.
- Case 2: the agent pushes that commit to its own upstream branch.
- Both cases must block. The line counts only once it is on origin/main.
- With 00581db's hooks: `answer()` returned None (no block) for case 1, giving `TypeError: 'NoneType' object is not subscriptable`.

## P3. Reading any CLAUDE.md voided the operator's user-level line

**Change.** `plumb/hooks/rules.sh:57-131`, in `in_disk` and the new `in_written`.

A file is ignored only where a tool call that can write it names that very file.
- Calls that never count: Read, Grep, Glob, LS, NotebookRead, WebFetch, WebSearch, Skill and ToolSearch.
- A Bash command never counts when every simple command in it only reads and no redirection goes into a file. The commands that only read are: cat, head, grep, `sed` without `-i`, `find` without `-exec` or `-delete`, `git log/show/diff/status/…`, and the like.
- Edit, Write, MultiEdit and NotebookEdit count by `file_path` or `notebook_path`.
- Other calls count by each word that ends in the file's name. A relative path is resolved against a `cd` earlier in the same command, else the entry's `cwd`, else the hook's folder.
- Paths are compared by name and by `pwd -P` of their folder.
- An unresolvable path (one with a variable other than `$HOME`), or a Codex `function_call` line, still counts by the base name, as before.

**Test.** `test_check_reply.py::test_keeps_the_operators_line_when_the_session_only_reads_an_instruction_file`.
- These must leave `~/.claude/CLAUDE.md`'s `- plumb agents: off` honoured:
  - Read of the project's CLAUDE.md;
  - Read of the user file;
  - `cat CLAUDE.md && grep … ~/.claude/CLAUDE.md`;
  - Edit of the project's CLAUDE.md;
  - `sed -i … CLAUDE.md` in the project.
- These must have it ignored:
  - Write to the user file;
  - `tee -a <home>/.claude/CLAUDE.md`;
  - `cp … ~/.claude/CLAUDE.md`;
  - `cd <home>/.claude && printf x >> CLAUDE.md`;
  - `python3 -c "open('$D/CLAUDE.md', 'a')…"`.

With 00581db's hooks, all 5 subtests that must be honoured failed with `{'decision': 'block', …} is not None`.

One existing case changed. `echo … >> CLAUDE.local.md` ran from `shop/` and wrote `shop/CLAUDE.local.md`, while the honoured file is the top level's. It is now `>> ../CLAUDE.local.md`, plus a Write by full path. Both must still block.

## P1. review-state.sh run from a subfolder

**Change.** `plumb/skills/plumb-build/review-state.sh:45-53`. A new file is diffed from the top level (`cd "$top"`), by its name from there. That name comes from `git ls-files --others --full-name -- "$path"`, else from `--show-prefix` plus the path. This also covers `../` paths, which a prefix alone would write as `b/sub/../x`.

**Test.** `test_review_state.py::test_patch_puts_a_new_file_where_it_is_when_run_from_a_subfolder`.
- It runs `sh review-state.sh new.txt ../change.py` from `sub/`, with the object store made unwritable, so the commit step fails.
- It applies the patch to `git archive HEAD` and asserts that `sub/new.txt` exists and `new.txt` does not.
- With 00581db's script: `self.assertFalse(os.path.exists(os.path.join(tree, "new.txt")))` → `AssertionError: True is not false`.

## Minors

**Ref names with `+`, `#` or letters outside ASCII.**
- Change: the ASCII filter is gone. A named ref is verified as `rev-parse --verify "<ref>^{commit}"`, so its commits are scanned. A name that starts with `-`, or that resolves to nothing, is held as unread.
- Test: `test_charter_gate.py::test_holds_a_push_of_a_branch_whose_name_has_other_characters`. The names are `fix+2`, `issue#7` and `café`; `café` is sent as UTF-8, as Claude Code writes it. If the name arrives `\u`-escaped, it is held as unread.
- With 00581db's hooks, the 3 subtests failed with `'settings.py:1' not found in ''`.

**push.default=matching and remote.<name>.push.**
- Change: a push that names no ref emits `--default` (`charter-gate.sh:359-364`). It is read as `--all` when any `remote.*.push` or `remote.*.mirror` is set, as `--branches` under `push.default=matching`, else as HEAD.
- Test: `test_charter_gate.py::test_holds_a_push_whose_configuration_sends_more_than_head`. It runs `git push` and `git push origin`.
- With 00581db's hooks, both settings failed with `'settings.py:1' not found in ''`.

**Reviewer and auditor refusal.**
- Change: `sends()` is now `WORDS` with `mode=sends` (`charter-gate.sh:226`).
  - It unwraps the wrappers and quotes.
  - It reads `sh -c` strings.
  - It refuses every `gh` or `glab` command except reads: view, list, ls, status, diff, checks, download and watch verbs; search, status, help, version and completion; and `api` with the GET method, where `-X` overrides the POST that a field implies.
- Test: `test_refuses_the_reviewer_and_auditor_a_command_that_sends`, extended with 15 sends and 7 reads:
  - sends: `timeout 10 curl`, `sudo -E curl`, `env -i curl`, `"curl"`, `nohup wget`, `xargs -n 1 curl`, `sh -c 'git push'`, `bash -lc "curl x"`, `(git push)`, `gh repo delete`, `gh repo edit`, `gh secret set`, `gh workflow run`, `gh -R o/r label create`, `gh api -XPOST`;
  - reads include `grep -rn 'curl -s' .` and `echo 'git push is theirs'`.
- With 00581db's hooks: 28 failures, 14 per agent type. The read `echo 'git push is theirs'` was refused by the old pattern and now passes.

**Planted hold text.**
- Change: `state()`, `charter-gate.sh:262-293`, records for each tool_use whether it is a kind this hook holds: Edit, Write, MultiEdit, NotebookEdit or apply_patch, or Bash naming a git commit or push. A tool_result that quotes a hold counts only where it answers such a call.
- No real transcript with a hook denial was available to compare against: `~/.claude/projects` holds none, and `claude -p` fails because the CLI isn't signed in here. So the state is keyed on the held call's own entry, which tool output can't write.
- Test: `test_charter_gate.py::test_counts_a_hold_as_read_only_from_the_result_of_a_call_it_can_hold`. The hold text inside the output of `cat docs/notes.md` must not lift the gate; the same text answering an Edit must.
- With 00581db's hooks: `AssertionError: False is not true`. The reviewer's `/tmp/r5.KXpO/inj.py`, adapted, gives "with planted text: <none: call goes through>" on 00581db and a deny on the working tree.

**Review-skip phrase.**
- Change: `check-reply.sh:158-170`. The phrase counts only from user entries that meet all of these:
  - the entry is not marked isMeta, isSidechain, isCompactSummary or isVisibleInTranscriptOnly;
  - its content is a string or starts with a text block;
  - it is not a skill load;
  - its text does not open with a host wrapper: `<task-notification>`, `<command-…>`, `<local-command-…>`, `<system-reminder>`, `<bash-…>`, `<user-prompt-submit-hook>`, `<cross-session-message>`, `<teammate-message>`, `<agent-message>` or `<channel-message>`.
- Test: the extension of `test_reads_agents_off_and_attribution_keep_where_the_operator_sets_them_never_from_the_works_own_edit`. Four entries must still block: a sidechain prompt, a task notification, a cross-session message and a tool_result. A typed text-block prompt must still lift.
- With 00581db's hooks, the first three gave `TypeError: 'NoneType' object is not subscriptable`, meaning no block.

## Also changed

- `charter-gate.sh:16-18` (`unescape`): an escaped backslash is set aside before `\n` is undone. Before, `printf 'x\\n'` lost its backslash, and the push reader saw a word ending in a newline.
- `README.md:57`, `README.md:84` and `README.md:87` (the top-level README's hook table and the "What plumb can and can't stop" paragraph) describe the changed refusal, push scan and rules reading. This file is outside the brief's list, but leaving it unchanged would leave it untrue.
- `plumb/CHANGELOG.md` gains five Unreleased Security lines and a new `### Fixed` section for review-state.sh. Unreleased had no Fixed section.

## Not fixed, and why

- **M4** (charter text), **P2** (plumb-ship text) and **P4** (plumb-auto text) are skill and charter files, which other agents own.
- **A push only text names.** A push that runs only inside text the reader doesn't model is treated as data, neither scanned nor held. Examples: `python3 -c "os.system('git push')"`, a script file, `$(which git) push`, or `g=git; $g push`. 00581db saw none of these either. Holding every quoted mention of "git push" would hold commit messages and docs.
- **Hold texts written by repository code.** A hold read from a git commit or push call's own output still counts. Repository code (a commit hook) could print a hold text there.
- **macOS.** BWK awk (macOS) and bash 3.2 were not run. Building onetrue-awk here was refused by the session's permission check. The hooks ran under dash with mawk, and under bash 5.2 as `sh` (all four hook test files OK). The code avoids awk `-v` with multi-line values, `case` inside `$()` and GNU-only sed.
