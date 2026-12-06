# r6 fixes: docs and skill text (working tree /home/user/plumb, on 1ee53d7, uncommitted)

All findings below are fixed in the working tree. Nothing was committed or pushed. `plumb/skills/plumb/SKILL.md` was not touched. Every `python3 plumb/evals/_fast/run.py --static-only` run in this pass exits 0. The last one gave 22 `ok` lines.

## Per finding (file:line as it stands now)

1. **op 1, `plumb agents:` sources.**
   - plumb/skills/plumb-build/SKILL.md:64. Before: "only from the operator's user-level instruction files and from the base branch's version of the project's". After: "only where the hooks read it: the operator's user-level instruction files, `CLAUDE.local.md` unless this session wrote it, and the project's instruction files as committed on the remote's default branch, as last fetched. Never read it from the change under review."
   - README home: plumb/README.md "Choosing models" (the `CLAUDE.local.md` paragraph) is now the only list. README.md's check-reply row and its `plumb attribution` paragraph point at it.
   - CHANGELOG Upgrade step 3 now covers every `plumb agents:` line, `off` and model choices alike. The Changed entry at :23 says plumb-build reads where the hooks read.
   - RATIONALE:19 and :149 add `CLAUDE.local.md`.
2. **op 2, where a standing yes counts.**
   - RATIONALE "How overturning works" (:13-24) now has three bullets. A format or default counts as soon as it is in the file. A standing yes counts only from a user-level file or the project's default branch, production only from a user-level file, and never for a step that can't be undone. `plumb agents:` and `plumb attribution:` count only where the work can't have written them.
   - The "Needs a yes" and "A yes lapses" rows now say the same.
   - plumb/README.md "Tuning it" (:116-119) says the same.
   - CHANGELOG :26 adds the production limit.
3. **op 3, Codex agent copies and the scout's shell.**
   - CHANGELOG Upgrade step 5 is new: "On Codex, copy the agents again (`cp plumb/codex/agents/*.toml ~/.codex/agents/` …)".
   - README.md:57 before: "(the scout has none)". After: "The scout has none on Claude Code and Copilot CLI; on Codex, agents share the session's sandbox, so the scout has a shell there and is only told not to use it."
   - plumb/README.md:42 says the same.
   - plumb/agents/plumb-scout.md:11 before: "You have no shell". After: "Use no shell, even where the host gives you one". The Codex copy was regenerated.
   - The RATIONALE agent row and the CHANGELOG Security entry are scoped to hosts the same way.
4. **op 4, upgrade grep.**
   - CHANGELOG Upgrade step 1 is now a fenced command: `grep -HnE '\*\*(Read first|…|Delete):\*\*|approve with suggestions|charter rule [0-9]+|(^|[^[:alnum:]])O[0-9]+([^[:alnum:]]|$)'` over CLAUDE.md, AGENTS.md, CLAUDE.local.md, .github/copilot-instructions.md, ~/.claude/CLAUDE.md, ~/.codex/AGENTS.md and ~/.copilot/copilot-instructions.md.
   - A separate `git grep` covers scripts.
   - The command was run on a scratch repository whose CLAUDE.md holds `def Delete(x):`, `"""Goal: …"""`, `- Tests: …`, `- Steps to release…`, `- **Fix first:** x`, `charter rule 12` and `O2`. It printed 3 lines: the `Fix first`, `charter rule` and `O2` lines. It exited 2, because the files that don't exist are missing; the noise lines didn't match.
5. **op 5, check-commit's notes.**
   - README.md "What the hooks run and read" is now a short three-column table plus one bullet list per hook.
   - `check-commit.sh` (:150) lists every note the hook gives: the CC subject (history test), an AI credit, first person, a label-opening paragraph, no body (fixup/squash excepted) or a merge with no body, skipped hooks (`--no-verify`, `-n`, empty `core.hooksPath`), a tool or bot author identity, a credential or ignored file added, host-made commits and merges, and posted text.
   - These were checked by a read of plumb/hooks/check-commit.sh:63-108, :164-189 and :309-370.
6. **op 6, ADR 29.**
   - docs/adr/0029-thirteen-report-labels.md is new, in MADR 4.0 form. It holds the 13-label list, each removed label's new home, why, three options (keep 19, 13, the review's 9) and a restatement of ADR 28's numbering.
   - ADR 28's status reads `superseded by ADR 29`. It is superseded whole, not "in part": plumb-plan/records.md:14 says a change to any part of an accepted record is a new record that supersedes it whole. That is why ADR 29 restates the numbering, as ADR 28 did for 27.
   - ADR 29 is `status: proposed`, with no decision-makers, because records.md:11 lets only its owner accept it.
   - RATIONALE's ADR table and its Labels, Form, Artifacts and Numbering rows cite 29.
   - docs/ has no ADR index; RATIONALE's table is the only list.
7. **op 7 / pe 5, the README example.**
   - plumb/README.md:73-90: the two unlettered Verified bullets are folded into V2 and V3's results, and `- **Should fix:** none` and `- **Waiting on:** none` are added.
   - "Ship it" moved to Suggestions 1 with no text, so no yes is asked without the commit message. The pull request draft block is removed. The lead-in (:71) and the closing paragraph (:92) are adjusted to match.
   - :61 now defines Should fix as findings worth fixing that don't stop a merge "and, in a report of a change, each reviewer finding left unfixed".
   - :65 names Should fix and Waiting on as the lines that read `none`.
8. **op 8, callers no running system makes.** plumb-build:49 now says: where no running system calls the code yet, the callers a search finds stand in, with callers outside the repository under Assumed.
9. **op 9, no agent available.**
   - plumb-build:66-68 now say: review it yourself, by plumb-review's steps 1 to 6 on the state review-state.sh made, with agents off, after a refused start, or "where this session can start no agent".
   - Reviewed names the case "(off, refused, or agents unavailable)". "unavailable" is a word check-reply.sh:145 accepts. Reviewed also calls the review the author's own, not independent.
   - An agent started for part of the work sends no review; the session that started it has that work reviewed. This matches subagent-start.sh's "send no review".
10. **op 10, sentences over 40 words.**
    - README.md, CONTRIBUTING.md, plumb/README.md and RATIONALE.md now have 0 sentences over 40 words. CONTRIBUTING:19 became a nested list, the release paragraph became lists, and the "four ways" paragraph became a list.
    - `scripts/lint_skills.py` gains `long_doc_sentences()` (:312). It counts a code span as one word and each table cell apart, and has no lock.
    - The check was run, with the new lint_skills.py, on a scratch worktree of HEAD (the old docs). It found 50 errors.
11. **pe 4, the fallback line.**
    - README.md:52 now names "the newest file that opens with this conversation's request under `plumb/` in git's common directory or under `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/<repository folder>/`".
    - `record_roots()` (scripts/lint_skills.py:322) holds the line and session-start.sh's `statedir=` and `/plumb/records/` together. On HEAD's README it reports the missing state root.
12. **Minors.**
    - The round cap is unambiguous in plumb-build/review.md:45-46 and plumb-review:24: "raised in one round and still standing after the next", and round 3 is the last.
    - README.md:187 no longer says the hooks print only their own notes. It names user-prompt.sh's menu titles and session-start.sh's record lines.
    - CHANGELOG upgrade step 2 adds user-prompt.sh, menu.sh, user-prompt.md and rules.sh.
    - plumb-debug's example V4 is now `git log -L 17,17:importer/dates.py …`. Its :75 Why line cites the `git bisect run` command and the first bad commit, not `git bisect log`.
    - RATIONALE: 50 "None useful" cells read "Not advised", defined at :11 as overturned by a request or a `- plumb:` line, carrying the Prevents failure. "None;" on rule 12 and "None needed" on Plain words got real ways to overturn.
    - CONTRIBUTING:73: `false` on 2026-12-06, from `gh api repos/commvnist/plumb/branches/main --jq .protected > /tmp/r6d/prot.txt 2>&1; echo "exit=$?"` → exit=0, `false`.
    - plumb-build Verified (:81) starts with the step 1 baseline.
    - plumb-ship step 1 (:18) is now a gate on what leaves the repository, run once step 2 has made the commit.
    - plumb-ship Report (:164): its Done replaces the charter's and any other skill's when it ran.
    - plumb-reviewer.md:14: the worktree's own entry under git's directory is part of its scratch copy. plumb-review:26 removes the worktree once no round follows.
    - plumb-build:55 names `gtimeout` on macOS.
    - plumb-ship:58: a closing keyword is used only where a fixed defect may close without verification (plumb-jira).
    - record.md:11: the start time is written as `2026-12-06T10-00Z`. session-start.sh sorts records by mtime and parses no name.
    - plumb-review's example V2 is now a run that logs the token, not a grep.

## Runs
- `python3 scripts/build_codex.py` → wrote plumb-reviewer.toml and plumb-scout.toml; `--check` → exit=0.
- `python3 scripts/check_refs.py` → it first failed on two guards whose text changed. `write_cases.py` was updated: plumb-ship "Let nothing leave the local repository", and plumb-build "only with `plumb agents: off`". After `cd plumb/evals && python3 _fixtures/write_cases.py` (exit=0), it gave "references ok". `--update` was not needed.
- `python3 scripts/lint_skills.py --update` → word counts earned (plumb-build 1627 → 1733, plumb-review, plumb-ship, plumb-debug, review.md, the scout and reviewer agents). A new repeat was reworded rather than pinned. Then exit=0.
- `TITLE='refactor(plumb)!: …' python3 scripts/release.py --check-pr origin/main` → exit=0.
- `python3 plumb/evals/_fast/run.py --static-only` → exit=0, 22 ok.
- `python3 plumb/evals/_fast/run.py --dry-run` → exit=0. It selects the full suite, so the eval tier was not run. ADR 21's before/after samples were not made: none of these wording changes has a measured sample.

## Notes for the coordinator
- The other agent is editing the README hook section, which is now restructured into per-hook lists. Its new push-hold and review-skip sentences ran over 40 words, and three were split here, content unchanged. The new doc lint fails any sentence over 40 words in README.md, CONTRIBUTING.md, plumb/README.md or RATIONALE.md, so that agent needs to know.
- session-start.sh now names a skipped record folder (the other agent's change). README's session-start list doesn't say so yet.
- There is no test for the two new lint checks in scripts/test_lint_skills.py, which is the other agent's file. The HEAD-text run above is their only wrong-version evidence.
