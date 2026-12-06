# r7 fixes: hooks and hook tests (working tree on 3be323a, uncommitted)

Every finding in the brief is fixed or documented, and nothing is committed. Each behaviour fix has a test that fails on 3be323a's hooks and passes now. With a hostile HOME, global gitconfig and TMPDIR, all eight hook suites now pass; at 3be323a, five failed. The mutation score went from 45 of 67 to 55 of 67, and every survivor the brief named is now killed. `python3 plumb/evals/_fast/run.py --static-only` exits 0, with 22 of 22 checks ok.

The hermetic runs found three more hook defects, all with paths that hold a space:
- One fails open. A write to the operator's own `~/.claude/CLAUDE.md` through a quoted path with a space went unseen, so the agent could set `plumb agents: off` itself.
- `git commit -F 'my msg.txt'` skipped the AI-credit check.
- session-start named no record under a folder like "My Projects".

All three are fixed and tested.

How "old" was run: `/tmp/hk/base` is `git archive 3be323a`, with the new `scripts/` copied over it. So old means the old hooks run under the new tests.

## Per finding

1. **Prefilter skipped `(cd repo && git push)`, `git push;…`, `|`, `&&`, `>` (pe 1)**
   - `plumb/hooks/charter-gate.sh:296` now ends `(commit|push)([^[:alnum:]_-]|$)`. The same change is at `plumb/hooks/after-push.sh:10`, and at `after-push.sh:13` for the dry-run flag.
   - `plumb/hooks/check-commit.sh:194` has the same ending. Its verb and argument readers at :198-204 accept `)`, `<` and `>` after the verb, so `(cd sub && git pull)` is read too. They don't accept every non-word character, because `git commit -- merge.py` would then cut `commit_args` at `merge.`.
   - Tests:
     - `scripts/test_charter_gate.py:467` `test_holds_a_push_in_the_repository_git_c_or_a_cd_names` adds 7 forms: `(cd {name} && git push)`, `out=$(cd {name} && git push)`, `git push;echo done`, `git push&&echo ok`, `git push|cat`, `(git push)` and `git push>/dev/null 2>&1`.
     - `scripts/test_after_push.py:44,51` adds `(cd svc && git push)`, `git push;echo done`, `git push|cat`, and `(cd svc && git push -n)` as a dry run.
     - `scripts/test_check_commit.py:218` adds `git pull;git log -1` and `(cd ../{name} && git pull)`.
   - Old: 7 charter_gate subtests, 4 after_push subtests and 2 check_commit subtests FAIL.
   - New: OK.

2. **A hold never lifted when a quote came before `commit`/`push` (pe 2)**
   - `charter-gate.sh:338` now reads `one ~ /git([^"\\]|\\.)*(commit|push)/`.
   - Test: `test_charter_gate.py:495` `test_lifts_a_hold_once_read_where_the_call_quotes_a_word_before_its_commit_or_push`. It runs hold → read → repeat for three calls:
     - `git -C "$REPO" push origin side` (unread hold);
     - `git -C "<repo>" push origin side` (credential hold);
     - `git -c user.name="A B" commit … -m 'Co-Authored-By: Claude …'` (credit hold).
   - Old: 3 FAIL. New: OK.

3. **Hermetic tests (test 1)**
   - New `scripts/hooktest.py`. `isolate()` sets:
     - HOME to a fresh temp dir, with XDG_CONFIG_HOME and XDG_STATE_HOME inside it;
     - `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`;
     - GIT_AUTHOR_* and GIT_COMMITTER_*.
   - It also drops every other `GIT_*` variable and `COPILOT_PLUGIN_ROOT`.
   - All 8 hook suites call it at import: after_push, charter_gate, check_commit, check_reply, review_state, session_start, subagent_start and user_prompt.
   - Test fixes:
     - shlex.quote on temp paths in charter_gate and check_reply.
     - test_check_commit's bot-author cases set the author through `git(…, author=…)`, because GIT_AUTHOR_* outranks `-c user.name`.
     - review_state parses `Judge: patch <file> on <sha>` with a regex, since the path may hold a space.
     - session_start expects the plain-characters filter's rendering of a path that holds a space.
   - Hook fixes the hostile run exposed:
     - `plumb/hooks/rules.sh:116-136` (in_written): `names()` now also splits a shell command into shell words, so a quoted path with a space is resolved. Before, `tee -a '/home/Jane Doe/.claude/CLAUDE.md'` was not seen as a write, so the operator's line stood.
     - `charter-gate.sh:354-356`: a quoted `-F`/`--file` path keeps its spaces.
     - `plumb/hooks/session-start.sh:27,34,54,68,71`: each root pair is split at a tab, not a space.
   - Tests:
     - `test_check_reply.py:608`: home is now `<tmp>/Jane Doe`.
     - `test_charter_gate.py:97`: new cases `-F 'my msg.txt'` and `--file="my msg.txt"`.
     - `test_session_start.py:168` `test_finds_a_record_in_a_folder_whose_name_holds_a_space`.
   - Old: check_reply 2 ERROR, charter_gate 2 FAIL, session_start 1 FAIL. New: OK.
   - The proof is the hostile environment. Setup:
     - `/tmp/hk/hostile/home/.claude/CLAUDE.md` holds `plumb attribution: keep` and `plumb agents: off`.
     - `.gitconfig` sets `commit.gpgsign=true`, `tag.gpgsign=true`, `gpg.program=/bin/false`, and `core.hooksPath` to a dir whose `pre-commit` exits 1.
     - `TMPDIR="/tmp/hk/hostile/tmp dir"`.
     - Runner: `/tmp/hk/hostile.sh <tree>`, which runs `HOME=… TMPDIR=… python3 <tree>/scripts/test_<suite>.py` for each suite.
   - Hostile results by suite:

     | Suite | 3be323a | Now |
     |---|---|---|
     | after_push | OK | OK |
     | charter_gate | failures=4, errors=13 | OK |
     | check_commit | errors=42 | OK |
     | check_reply | errors=21 | OK |
     | review_state | errors=7 | OK |
     | session_start | failures=2, errors=1 | OK |
     | subagent_start | OK | OK |
     | user_prompt | OK | OK |

4. **Mutation survivors (test 2)**
   - New tests:
     - `--mirror` with the credential only on a tag: `test_charter_gate.py:348`, kills G11.
     - Prose ending in the lift line: `"Never set plumb agents: off"` and `"- Do not write plumb agents: off"` in `test_check_reply.py:495`, kills U09.
     - `.github/copilot-instructions.md` committed on the default branch lifts, and uncommitted doesn't: `test_check_reply.py:519`, kills U10. That test also gains `os.makedirs(sub, exist_ok=True)`. `git rm` had deleted the session folder, so the existing "drop plumb lines → block" assertion passed for the wrong reason.
     - `git=/usr/bin/git; $git push origin side`: the current hook already holds this once as unread ("no git push the check could read"), as README promises. `test_charter_gate.py:361` pins hold → read → repeat and kills G01.
     - The hook's own note fed back as a user entry doesn't lift the review hold: `test_check_reply.py:448`, kills R14.
     - A GraphQL document holding both a query and a mutation is refused: `test_charter_gate.py:624`, kills G12.
     - Adjacent swap of Reviewed and Verified: `test_check_reply.py:116`, kills R02.
     - With no transcript, a recipe's bold Why is not governed, and a reply with a `- **Done:**` line is: `test_check_reply.py:702`, kills R12.
     - One Conventional subject of two is not most: `test_check_commit.py:81`, kills K02.
   - Tool: `scripts/mutate_hooks.py`, adapted from /tmp/r7t/mut; its docstring says how to run it.
     - It holds the 67 r7 mutants plus B0 (a no-fault control) and P1-P6 (each fix above reverted).
     - Each mutant copies `plumb/` and `scripts/` and applies the text once; a text that no longer occurs once is reported STALE and exits 1.
     - It runs every hook suite (each scripts/test_*.py that calls `hooktest.isolate()`) with `-f`.
     - It is not in the static tier: one full run took about 23 minutes on 4 cores.
   - Run: `python3 scripts/mutate_hooks.py > /tmp/hk/mut_after.txt 2>&1; echo "exit=$?"` → `exit=0`, "61 of 73 killed; 12 survived; control B0 survived".
     - Of the original 67: 55 killed (before: 45).
     - P1-P6: all 6 killed, each by its new test.
     - Survivors: G10, G14, R13, R16, K08, K10, K16 and K18, plus G13, G16, R07 and K14, which r7-test judged likely equivalent.

5. **Table-driven credential and credit tests (test 3)**
   - `scripts/hooktest.py` holds two tables:
     - `CREDENTIALS`: 17 rows, one per shape the SECRET pattern names, each with a realistic line and a near miss. The shapes are private key, AKIA, ghp/gho/ghu/ghs/ghr, github_pat_, glpat-, xoxb-, sk_live_, rk_live_, sk-, sk-ant-, sk-proj-, AIza and npm_. The near misses are: one character short, `sk_test_`, `task-…`, and `PUBLIC KEY`. Values are built by concatenation, so the file holds none whole.
     - `CREDITS`: 13 crediting lines and 7 near misses. The crediting lines cover co-authored-by for Claude, Copilot, Cursor and Gemini, generated-by, assisted-by (Claude and AI), a `-session:` line, "Generated with [Claude Code]", "Generated by ChatGPT", "Written with Copilot", "Created with Gemini" and "Created by an AI". The near misses are a person co-author, a person assisted-by, Signed-off-by and Reviewed-by for Claude Monet, "generated by the database cursor", "created with care", and prose naming Gemini.
   - Per-hook tests:
     - `test_check_commit.py:313` (credentials) and `:328` (credits);
     - `test_charter_gate.py:369` (push of each shape) and `:385` (commit credit);
     - `test_check_reply.py:74` (credit in quoted text).
   - All pass. The G09 mutant (assisted-by dropped from charter-gate) is now killed by behaviour (`test_holds_each_credit_form_…`), not only by the equality test.
   - K19 (`github_pat_…{82,}`) is still killed only by the equality test. A realistic fine-grained token has 82 characters after `github_pat_`, so the realistic row can't tell `{22,}` from `{82,}`.

6. **Minors**
   - Wall-clock assertion: `test_check_commit.py:770` is now `test_answers_a_long_command`, which asserts the 400,000-character command gets an empty answer, with no timing. The linear-time guard is dropped, not replaced: a ratio of two timings is still timing.
   - Codex AGENTS.md: the Codex transcript layout is undocumented (README.md "Codex" says so), so it isn't narrowed. The limit is now documented:
     - `plumb/README.md:136`: "On Codex, … any call that names the file's name (`AGENTS.md`), a read included, stops your own file of that name counting for the rest of the session."
     - CHANGELOG Unreleased, the Security bullet on rules.sh.
   - Fork remote: `rules.sh:39` uses only origin's refs where an `origin` remote exists. The comment at rules.sh:9-11 and :32-33, `plumb/README.md:136` and the CHANGELOG say so.
     - Test: `test_check_reply.py:675` `test_trusts_no_other_remote_where_origin_exists`. Origin's default is `trunk` with no origin/HEAD, and `fork/main` holds `plumb agents: off`.
     - Old: ERROR (lifted, returned None). New: OK.
   - Branch moved earlier in the command: documented, not held, as the simpler option. The new README.md paragraph after "How the push hold finds commits" reads: "A branch the push names by name is read at the commit it held before the command ran…".
   - git alias: documented in the same paragraph. It is neither held nor refused to the reviewer.
   - CHANGELOG Unreleased › Fixed gains four bullets: the prefilter, the quoted-hold lift, `-F` with a space, and session-start with a space.

## Verified
- V1: `python3 plumb/evals/_fast/run.py --static-only > /tmp/hk/static.txt 2>&1; echo "exit=$?"` (from /home/user/plumb, after the last edit) → `exit=0`, 22 lines `ok`, no `FAIL`.
  - An earlier run failed `lint_skills.py` and `test_lint_skills.py` on a 43-word sentence. My edit to plumb/README.md:136 had made it, and splitting the sentence fixed it. No failure remains in files I don't own.
- V2: `/tmp/hk/hostile.sh /tmp/hk/base` (3be323a hooks and tests) → the 3be323a column in the table under finding 3.
- V3: `/tmp/hk/hostile.sh /home/user/plumb` → all 8 suites `exit=0 OK`.
- V4: `cd /tmp/hk/base && python3 scripts/test_<suite>.py` (3be323a hooks, new tests):
  - after_push: FAILED (failures=4)
  - charter_gate: FAILED (failures=12)
  - check_commit: FAILED (failures=2)
  - check_reply: FAILED (errors=3)
  - session_start: FAILED (failures=1)
  - review_state: OK

  Each failing subtest is named in the per-finding lines above. The same suites on the working tree → OK (inside V1).
- V5: `python3 scripts/mutate_hooks.py` → `exit=0`, "61 of 73 killed; 12 survived; control B0 survived" (finding 4).

## Unchecked
- BWK awk and macOS bash 3.2 were not run; the runs here used mawk and dash. The new awk is POSIX: char loop, `split("", a)`, `-F '\t'`. The new sed uses `-E` with a bracket of quotes.
- No independent review (plumb-build step 7) ran: this subagent has no agent tool. The caller should start one.
- Codex behaviour is unrun, as before.

## Suggestions
- session-start names a record under a path with a space only as "a path with other characters", since the plain-characters filter refuses spaces. The record is found now, but the operator can't tell which one. A relative name (root-relative branch/timestamp) would stay plain.
- The 8 surviving non-equivalent mutants (G10, G14, R13, R16, K08, K10, K16, K18) are the next tests to add.
