# r8 fixes: hook mutants (finding 5)

Every non-equivalent survivor is now killed by a behaviour test. That covers the eight r8 finding 5 names, plus G13 and G16, which r7 had wrongly judged equivalent. The full run reports 71 of 73 killed. The two survivors are both listed: K14 in `EQUIVALENT`, with the argument, and R07 in `ACCEPTED`, owed in plumb/evals/owed.md. `scripts/mutate_hooks.py` now exits 1 on any survivor outside those tables, on a listed mutant that gets killed, on a STALE entry, on an unknown id, and when the control B0 fails a suite. No hook changed. Nothing is committed.

## Per mutant

"Before" is `python3 scripts/mutate_hooks.py G10 G13 G14 G16 R07 R13 R16 K08 K10 K14 K16 K18 B0` at ff8e450 plus the other agent's uncommitted edits (no hook or hook-suite edits among them) → `exit=0`, every one `survived`, "0 of 12 killed; 12 survived; control B0 survived".
"After" is `python3 scripts/mutate_hooks.py --only G10,G13,G14,G16,R07,R13,R16,K08,K10,K14,K16,K18,B0` → `exit=0`, "10 of 12 killed; 2 survived (0 not in EQUIVALENT or ACCEPTED); control B0 passed every suite". Each assertion below comes from /tmp/r8m/scr/assertions.py. That script applies the mutant in a scratch copy of plumb/ and scripts/ and runs only the named test.

| Mutant | Hook line | Test | Before | After: failing assertion on the mutant |
|---|---|---|---|---|
| K10 | check-commit.sh:345 drops `Why` | test_check_commit `test_flags_a_body_paragraph_that_opens_with_a_label` (new subtest table, one row per label) | survived | label='Why': `'opens with a label' not found in ''` |
| K16 | check-commit.sh:235 drops the exit on `nothing to commit`/`fatal:` in not_here | `test_checks_a_commit_handed_to_another_program_by_its_text` (new rows: a handed commit whose output is git's failure line says nothing) | survived | output='nothing to commit, working tree clean': `'{"hookSpecificOutput":…' != ''`. The mutant tells the agent about a commit that was never made. |
| K18 | check-commit.sh:97 drops `transition` | `test_checks_text_a_connector_tool_posts` (new: `mcp__atlassian__transitionJiraIssue` with comment "I moved it to Done…" is flagged first person; a neutral comment passes) | survived | `'first person' not found in ''` |
| K08 | check-commit.sh:371 drops `if (p ~ /-/) next` | new `test_names_the_line_of_a_credential_that_replaces_a_placeholder` | survived | `'looks like a credential at settings.py:2.' not found in '…at settings.py:3…'`. A removed line was counted, so the note named the wrong line. |
| G10 | charter-gate.sh:45 drops `~` expansion | new `test_holds_a_push_in_a_repository_named_from_home` (`git -C ~/<repo> push origin side`, `cd ~/<repo> && git push origin side`) | survived | `'settings.py:1' not found in "plumb held this push …(a folder or git directory set by a variable, cd - or popd)…"` |
| G14 | charter-gate.sh:256 drops the `*` refspec → `--all` | `test_holds_a_push_of_a_ref_other_than_head_that_adds_a_credential` (new row `git push origin 'refs/heads/*:refs/heads/*'`) | survived | `'settings.py:1' not found in "…(a ref it names that the check cannot find)…"` |
| G13 | charter-gate.sh:235 drops `commit` from the HEAD-moving calls | `test_holds_once_a_call_that_commits_and_pushes` (new: the commit-and-push call, made again once its hold is read, is held as "HEAD moved", as charter-gate.sh:40-41 and README.md:148 say) | survived ("likely equivalent") | `'HEAD moved by an earlier git call' not found in ''`. The mutant lets the new commit go out unread. |
| G16 | charter-gate.sh:59 queue limit 64 → 3 | `test_holds_once_a_push_whose_head_moved_earlier_in_the_command` (new: `sh -c 'git push -u origin "$(git branch --show-current)"'` on a clean branch goes through) | survived ("likely equivalent") | the hold `…(more scripts inside scripts than the check reads)…` where None was expected |
| R13 | check-reply.sh:165 drops `without` from SKIP | `test_reads_agents_off_and_attribution_keep_where_the_operator_sets_them_never_from_the_works_own_edit` (new prompt row "Fix it. Without a review this time." → off) | survived | prompt='Fix it. Without a review this time.': `False != True` |
| R16 | check-reply.sh `grep -Ev '^[/~$]'` → `cat` | `test_holds_a_report_that_skipped_the_reviewer_the_host_could_start` (new no-hold row: a Write to /tmp/scratch/plan.md and `cat > ~/notes/plan.md <<'EOF'`, outside the project) | survived | `{'decision': 'block', 'reason': "plumb: this reply reports no independent review…"}` where None was expected |
| K14 | check-commit.sh:24 drops `tr -d '\000-\037'` | none: EQUIVALENT | survived | survived (EQUIVALENT). The reason is below. |
| R07 | check-reply.sh:168 `grep '"type":"assistant"'` → `cat` | none: ACCEPTED | survived | survived (ACCEPTED). Owed, see below. |
| B0 | control (blank line) | all suites | "control B0 survived" (meaning every suite passed) | "B0 control: passed every suite" |

### K14, equivalent (argued)
The tr can only matter if a character from 0x00 to 0x1f reaches `$said`. Every `say` call in check-commit.sh (lines 93, 108, 186, 189, 243, 253, 282, 380 and 385) passes fixed text, notes built from fixed text, and values piped through `plain()` (line 41): `$file` at lines 153 and 155, `$target` in `$lost`, and `$found` and `$ignored` in `$what`. `plain()` replaces any record that doesn't match `^[A-Za-z0-9._\/:~-]+$` with fixed text, and it joins records with ", " and prints no newline. `say` joins with a space. So no control character can reach the tr, and the mutant's output is byte-identical on every input. The tr stays as defence in depth for a future `say` that misses `plain()`.

### R07, accepted (unproven)
The mutant differs only on a transcript line that is not an assistant entry but holds an unescaped `"type":"tool_use"` object starting plumb-reviewer. Quoted text in a prompt or tool result is JSON-escaped, so it can't produce that line. A host's structured entry (a subagent's progress entry) might. A read of the 4 Claude Code transcripts on this machine (`grep '"type":"tool_use"' f | grep -vc '"type":"assistant"'` → 0 for each) found none, but 4 transcripts from one host can't show the line never occurs. The row added to owed.md says what would settle it.

## mutate_hooks.py
- `EQUIVALENT` and `ACCEPTED` are now dicts of id → reason. G13 and G16 left the old set because both are killed. R07 moved to `ACCEPTED`.
- Exit 1 on: a survivor outside both tables (`SURVIVED: no suite catches this fault; add a test that kills it`); a listed mutant that gets killed (`killed, but listed in …: take it off that list`); STALE; an unknown id; and B0 killed (`control: killed, so a suite fails on a change that is no fault`).
  - Run: `cd scripts && python3 -c "import sys, mutate_hooks as m; m.EQUIVALENT = {}; sys.exit(m.main(['K14']))"` → `exit=1`, "K14 SURVIVED: no suite catches this fault…; 0 of 1 killed; 1 survived (1 not in EQUIVALENT or ACCEPTED: K14)".
  - `verdict('B0','killed')` → `('control: killed, so a suite fails on a change that is no fault', True)`.
  - `python3 scripts/mutate_hooks.py ZZ9` → `exit=1`, "unknown mutant id: ZZ9".
- The B0 line now reads "B0 control: passed every suite". "Survived" for the control meant the suites passed on a change that is no fault, which is the expected outcome.
- `--only ID[,ID]` is accepted alongside the existing positional ids.
- Runtime: the docstring now says "19 min 16 s on a 4-core Linux container, 2026-12-06", measured below. The old "about 23 minutes" is gone.

## Runs
- V1: `python3 scripts/mutate_hooks.py > /tmp/r8m/mut_full.txt 2>&1` (timed with `date +%s`; `nproc` → 4) → `exit=0`, elapsed 1156 s, "71 of 73 killed; 2 survived (0 not in EQUIVALENT or ACCEPTED); control B0 passed every suite". The only lines not reading killed are R07 survived (ACCEPTED) and K14 survived (EQUIVALENT). The run used the B0 wording from before the last cosmetic edit; the final wording is shown by V2.
- V2: `python3 scripts/mutate_hooks.py --only B0,K14` → `exit=0`, "B0 control: passed every suite".
- V3: `python3 plumb/evals/_fast/run.py --static-only` → `exit=0`, every line `ok`, run on the final state. No failure appeared in files owned by others.
- V4: the suites alone: test_check_commit 45 tests OK, test_check_reply 31 OK, test_charter_gate 35 OK.

## Files
- scripts/mutate_hooks.py, scripts/test_check_commit.py, scripts/test_check_reply.py, scripts/test_charter_gate.py, plumb/evals/owed.md (one row in the second table, for R07). No hook changed.

## Notes
- The charter-gate.sh push scan has the same `if (p ~ /-/) next` line as K08, around line 371 of its own awk, and no mutant covers it. A G19 mutant, with a push of a placeholder replaced by a key asserting `settings.py:2`, would cover it.
- The installed plumb hook (the plugin version, which says "charter rule 19") flagged this session's `python3 - <<'EOF'` test-editing heredoc as "a commit handed to another program". The heredoc held `git commit` text inside a Python string. That is a false positive: only `cat` and `tee` heredocs are exempt.
